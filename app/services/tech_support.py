import os, json
from app.prompts.tech_support_prompt import tech_support_prompt
from app.llm.model import get_llm
from app.ingest.pdf_ingest import ingest_pdf, store_in_vector_db
from app.services.retrieval import retrieve_context_from_qdrant
from app.services.query_interpreter import interpret_query
from app.config.constant import NO_DATA_FOUND
from langchain.schema import Document
from app.helpers.utils import clean_text
from app.cache.redis_cache import redis_get, redis_set

def chat_query_stream(query: str):
    """
    Streaming response with progressive output
    """
    try:
        # Step 1: Quick interpretation
        yield f"data: {json.dumps({'status': 'processing', 'step': 'interpreting'})}\n\n"

        # User Query
        user_query = query


        # Query Interpretation layer : remove noise from user query and get intent, domain and others
        interpretation = interpret_query(user_query)
        intent = interpretation.get("intent", "")
        keywords = interpretation.get("keywords", [])
        domain = interpretation.get("domain", "")

        # If intent or domain not found
        if not intent or not domain:
            yield f"data: {json.dumps({'answer': NO_DATA_FOUND})}\n\n"
            return

        # Build Redis key
        intent_for_redis = intent.lower().replace(" ", "_")
        redis_key = f"rag:{domain}:{intent_for_redis}"

        # Fetch from Redis
        redis_data = redis_get(redis_key)
        if redis_data is not None:
            yield f"data: {json.dumps({'answer': redis_data['answer'], 'cache': 'HIT'})}\n\n"
            return
            

        # Step 2: Retrieve context
        yield f"data: {json.dumps({'status': 'searching', 'step': 'retrieval'})}\n\n"

        # Query Routing
        # Purpose: Decide which collection / domain to search
        # We DO NOT search using raw user query
        # We search using normalized intent + keywords
        search_query = " ".join([intent] + keywords)


        # Context Retrieval : Fetch relevant chunks from Qdrant
        context_chunks, avg_score = retrieve_context_from_qdrant(search_query, domain)

        
        # Context validation & ranking : Ensure usable, non-empty context
        if not context_chunks:
            yield f"data: {json.dumps({'answer': NO_DATA_FOUND})}\n\n"
            return

        # Step 3: Stream LLM response
        yield f"data: {json.dumps({'status': 'generating', 'step': 'answer'})}\n\n"

        # Get result from LLM
        llm = get_llm()
        final_prompt = f"""
            {tech_support_prompt}

            Context:
            {context_chunks}

            User Query:
            {user_query}
        """   

        # Stream the response
        full_response = ""
        for chunk in llm.stream(final_prompt):
            content = chunk.content
            full_response += content
            yield f"data: {json.dumps({'chunk': content})}\n\n"

        # Final complete response
        yield f"data: {json.dumps({'answer': full_response, 'done': True})}\n\n"

        # final set redis key
        redis_data = redis_set(redis_key, {'answer': full_response}, 24 * 60 * 60)

        # Logging
        print({
            "query": user_query,
            "intent": intent,
            "domain": domain,
            "keywords": keywords,
        })

    except Exception as e:
        yield f"data: {json.dumps({'error': str(e)})}\n\n"


def enrich_documents(documents, collection_name):
    """
    Adds metadata to LangChain Documents
    """
    enriched_docs = []

    for doc in documents:
        clean_doc = clean_text(doc.page_content) # clean text
        enriched_metadata = {
            # original metadata
            "source": doc.metadata.get("source"),
            "page": doc.metadata.get("page"),
            "domain": collection_name,
        }

        enriched_docs.append(
            Document(
                page_content = clean_doc,
                metadata = enriched_metadata
            )
        )

    return enriched_docs

def save_doc_to_db(pdf_path: str, collection_name: str):
    """
    Ingests a PDF and stores it in Qdrant.
    """

    absolute_path = os.path.join(os.getcwd(), pdf_path)
    chunks = ingest_pdf(absolute_path)
    modified_chunk = enrich_documents(chunks, collection_name)
    store_in_vector_db(modified_chunk, collection_name)

    return {"status": "ingested", "file": absolute_path}