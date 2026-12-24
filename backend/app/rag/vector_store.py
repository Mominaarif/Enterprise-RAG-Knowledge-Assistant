
import chromadb

from app.core.config import settings


chroma_client = chromadb.PersistentClient(
    path=settings.CHROMA_PERSIST_DIRECTORY
)


collection = chroma_client.get_or_create_collection(
    name="enterprise_documents",
    metadata={
        "hnsw:space": "cosine"
    }
)


def store_vectors(
    chunk_ids,
    texts,
    vectors,
    metadatas
):

    collection.add(
        ids=chunk_ids,
        documents=texts,
        embeddings=vectors,
        metadatas=metadatas
    )

    return len(chunk_ids)
