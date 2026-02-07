from app.vector_db.qdrant_db import get_qdrant_store
from app.config.constant import SIMILARITY_THRESHOLD


def retrieve_context_from_qdrant(query: str, collection: str, k: int = 4) -> tuple[str, float]:
    """
    Performs similarity search with scores using LangChain.
    Returns:
      - combined context text
      - average similarity score
    """
    
    vector_store = get_qdrant_store(collection)
    docs = vector_store.similarity_search_with_score(
        query, 
        k = k,
        # score_threshold = SIMILARITY_THRESHOLD, 
    )
    if not docs:
        return "", 0.0
    
    texts = []
    scores = []

    for doc, score in docs:
        texts.append(doc.page_content)
        scores.append(score)

    context = "\n\n".join(texts)
    avg_score = sum(scores) / len(scores)

    return context, avg_score
