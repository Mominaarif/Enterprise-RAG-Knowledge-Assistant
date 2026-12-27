from app.services.embedding_service import EmbeddingService
from app.services.vector_store_service import VectorStoreService


class RetrievalService:

    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.vector_store_service = VectorStoreService()

    async def retrieve(
        self,
        question: str,
        organization_id: str,
        workspace_id: str,
        document_ids: list[str] | None = None,
        top_k: int = 5,
    ) -> list[dict]:

        question = question.strip()

        if not question:
            raise ValueError("Question cannot be empty.")

        # 1. Convert question into a Gemini query embedding.
        query_embedding = (
            await self.embedding_service.embed_query(question)
        )

        # 2. Retrieve matching vectors from ChromaDB.
        chunks = self.vector_store_service.query_chunks(
            query_embedding=query_embedding,
            organization_id=organization_id,
            workspace_id=workspace_id,
            document_ids=document_ids,
            top_k=top_k,
        )

        return chunks
