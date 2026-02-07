from langchain_openai import OpenAIEmbeddings
from app.config.constant import EMBEDDING_MODEL_NAME

def get_embedding_model():
    """
    Centralized embedding model.
    Used for both ingestion and search.
    """

    return OpenAIEmbeddings(
        model = EMBEDDING_MODEL_NAME # Best OpenAI RAG embedding
    )
