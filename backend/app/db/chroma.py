import chromadb

from app.core.config import settings


chroma_client = chromadb.PersistentClient(
    path=settings.CHROMA_PERSIST_DIRECTORY
)

chunk_collection = chroma_client.get_or_create_collection(
    name=settings.CHROMA_COLLECTION_NAME,
    metadata={
        "hnsw:space": "cosine",
        "embedding_model": settings.GEMINI_EMBEDDING_MODEL,
        "embedding_dimensions": settings.GEMINI_EMBEDDING_DIMENSIONS,
    }
)