from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.vector_db.qdrant_db import get_qdrant_store
from app.config.constant import QDRANT_COLLECTION

def ingest_pdf(pdf_path: str):
    """
    Loads a PDF, splits it into chunks and embeds them
    """

    # load pdf 
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()

    # chunking
    splitter = RecursiveCharacterTextSplitter(
        chunk_size = 500,
        chunk_overlap = 100
    )

    chunks = splitter.split_documents(documents)
    return chunks

def store_in_vector_db(chunks, collection_name):
    # Store in Qdrant DB
    vector_store = get_qdrant_store(collection_name)
    vector_store.add_documents(chunks)