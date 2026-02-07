import os
from app.prompts.tech_support_prompt import tech_support_prompt
from app.llm.model import get_llm
from app.ingest.pdf_ingest import ingest_pdf, store_in_vector_db
from app.services.retrieval import retrieve_context_from_qdrant
from app.services.query_interpreter import interpret_query
from app.config.constant import NO_DATA_FOUND
from langchain.schema import Document
from app.helpers.utils import clean_text

def chat_query(query: str):
    """
    Get Data by using RAG
    """

    try:
        # User Query
        user_query = query


        # Query Interpretation layer : remove noise from user query and get intent, domain and others
        interpretation = interpret_query(user_query)
        intent = interpretation.get("intent", "")
        keywords = interpretation.get("keywords", [])
        domain = interpretation.get("domain", "")

        # If intent or domain not found
        if not intent or not domain:
            return NO_DATA_FOUND


        # Query Routing
        # Purpose: Decide which collection / domain to search
        # We DO NOT search using raw user query
        # We search using normalized intent + keywords
        search_query = " ".join([intent] + keywords)


        # Context Retrieval : Fetch relevant chunks from Qdrant
        context_chunks = retrieve_context_from_qdrant(search_query, domain)
        print('context_chunks: ', context_chunks)

        
        # Context validation & ranking : Ensure usable, non-empty context
        if not context_chunks:
            return NO_DATA_FOUND


        # Get result from LLM
        llm = get_llm()
        final_prompt = f"""
            {tech_support_prompt}

            Context:
            {context_chunks}

            User Query:
            {user_query}
        """        
        response = llm.invoke(final_prompt)
        final_answer = response.content.strip()


        # Logging
        print({
            "query": user_query,
            "intent": intent,
            "domain": domain,
            "keywords": keywords,
            "answer_length": len(final_answer)
        })

        return {
            "answer": final_answer
        }

    except Exception as e:
        # hard failure Handling
        print("Error in chat_query:", str(e))
        return {
            "answer": "An internal error occurred while processing the query."
        }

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