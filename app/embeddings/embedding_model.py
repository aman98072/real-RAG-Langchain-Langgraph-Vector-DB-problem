from langchain_openai import OpenAIEmbeddings
from app.config.constant import EMBEDDING_MODEL_NAME

# Singleton instance
_embedding_model = None

def get_embedding_model():
    """
    Reuse same embedding model instance
    """
    global _embedding_model
    
    if _embedding_model is None:
        _embedding_model = OpenAIEmbeddings(
            model = EMBEDDING_MODEL_NAME, # Best OpenAI RAG embedding
            chunk_size = 500 # Batch requests for efficiency
        )
    
    return _embedding_model