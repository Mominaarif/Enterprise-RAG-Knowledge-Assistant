from typing import Any, Sequence, cast

from collections.abc import Mapping
from unittest import result

from app.db.chroma import chunk_collection
from chromadb.api.types import Metadata
from app.rag import embeddings


class VectorStoreService:

    def upsert_chunks(
        self,
        chunks: list[dict],
        # embeddings: list[list[float]],
        embeddings=cast(list[Sequence[float]], embeddings),
    ) -> None:

        if len(chunks) != len(embeddings):
            raise ValueError(
                "Chunks and embeddings count do not match."
            )

        if not chunks:
            return

        ids = []
        documents = []
        metadatas: list[Metadata] = []

        for chunk in chunks:

            ids.append(chunk["chunk_id"])
            documents.append(chunk["content"])

            # Chroma metadata values must be scalar values.
            metadatas.append({
                "document_id": chunk["document_id"],
                "organization_id": chunk["organization_id"],
                "workspace_id": chunk["workspace_id"],
                "filename": chunk["filename"],
                "chunk_index": chunk["chunk_index"],
                "page_number": chunk["page_number"],
                "char_start": chunk["char_start"],
                "char_end": chunk["char_end"],
            })

        chunk_collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas
        )

    def delete_document_vectors(self, document_id: str) -> None:

        chunk_collection.delete(
            where={"document_id": document_id}
        )

    def count_document_vectors(self, document_id: str) -> int:

        result = chunk_collection.get(
            where={"document_id": document_id},
            include=[]
        )

        return len(result["ids"])

    def remove_stale_document_vectors(
        self,
        document_id: str,
        valid_ids: list[str]
    ) -> None:

        valid_id_set = set(valid_ids)

        existing = chunk_collection.get(
            where={"document_id": document_id},
            include=[]
        )

        stale_ids = [
            vector_id
            for vector_id in existing["ids"]
            if vector_id not in valid_id_set
        ]

        if stale_ids:
            chunk_collection.delete(ids=stale_ids)


    def query_chunks(
        self,
        query_embedding: list[float],
        organization_id: str,
        workspace_id: str,
        document_ids: list[str] | None = None,
        top_k: int = 5,
    ) -> list[dict]:
        
        embeddings: list[Sequence[float] | Sequence[int]] = [query_embedding]

        if not organization_id or not workspace_id:
            raise ValueError(
                "Organization and workspace IDs are required."
            )

        if not query_embedding:
            raise ValueError("Query embedding cannot be empty.")

        if top_k < 1:
            raise ValueError("top_k must be greater than zero.")

        total_vectors = chunk_collection.count()

        if total_vectors == 0:
            return []

        conditions: list[dict[str, Any]] = [
            {"organization_id": {"$eq": organization_id}},
            {"workspace_id": {"$eq": workspace_id}},
        ]

        if document_ids:
            conditions.append({
                "document_id": {"$in": document_ids}
        })


        # Earlier string-only conditions now coexist safely with nested MongoDB operators
        # conditions.append({"organization_id": organization_id})

        # if document_ids:
        #     conditions.append({"document_id": {"$in": document_ids}})


        # Handle 0, 1, or multiple conditions safely for ChromaDB
        where_filter: dict[str, Any] | None = None
        if len(conditions) == 1:
            where_filter = conditions[0]
        elif len(conditions) > 1:
            where_filter = {"$and": conditions}

        result = chunk_collection.query(
            query_embeddings=embeddings,
            n_results=min(top_k, total_vectors),
            where=where_filter,
            include=[
                "documents",
                "metadatas",
                "distances",
            ],
    )
        retrieved_chunks = []

        ids_list = result["ids"]
        docs_list = result["documents"] or []
        metas_list = result["metadatas"] or []
        dists_list = result["distances"] or []

        # Safely get the first query's results
        ids = ids_list[0] if ids_list else []
        documents = docs_list[0] if docs_list else []
        metadatas = metas_list[0] if metas_list else []
        distances = dists_list[0] if dists_list else []

        # ids = result["ids"][0]
        # documents = result["documents"][0]
        # metadatas = result["metadatas"][0]
        # distances = result["distances"][0]

        for vector_id, content, metadata, distance in zip(
            ids,
            documents,
            metadatas,
            distances,
        ):
            if not content or not metadata:
                continue

            # ChromaDB uses cosine distance in this collection.
            similarity = 1.0 - float(distance)

            retrieved_chunks.append({
                "vector_id": vector_id,
                "content": content,
                "metadata": metadata,
                "distance": float(distance),
                "similarity": similarity,
            })

        return retrieved_chunks
