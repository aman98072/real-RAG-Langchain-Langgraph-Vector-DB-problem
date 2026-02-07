from app.config.env import QDRANT_URL
from qdrant_client import QdrantClient
from langchain_qdrant import QdrantVectorStore
from app.embeddings.embedding_model import get_embedding_model

def get_qdrant_store(collection_name: str):
    """
    Returns a LangChain Qdrant vector store.
    """

    if not QDRANT_URL:
        raise RuntimeError("QDRANT_URL is not set in environment variables")

    client = QdrantClient(
        url = QDRANT_URL
    )

    embedding = get_embedding_model()
    return QdrantVectorStore(
        client = client,
        collection_name = collection_name,
        embedding = embedding,
    )
