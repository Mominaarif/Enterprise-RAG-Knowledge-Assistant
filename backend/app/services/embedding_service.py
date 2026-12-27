import asyncio

from google import genai
from google.genai import types

from app.core.config import settings


class EmbeddingService:

    def __init__(self):
        self.client = genai.Client(
            api_key=settings.GOOGLE_API_KEY
        )

    async def embed_documents(
        self,
        texts: list[str],
        title: str | None = None
    ) -> list[list[float]]:

        if not texts:
            return []

        all_embeddings = []
        batch_size = settings.EMBEDDING_BATCH_SIZE

        for start in range(0, len(texts), batch_size):

            batch = texts[start:start + batch_size]

            response = await asyncio.to_thread(
                self.client.models.embed_content,
                model=settings.GEMINI_EMBEDDING_MODEL,
                contents=batch,
                config=types.EmbedContentConfig(
                    task_type="RETRIEVAL_DOCUMENT",
                    title=title,
                    output_dimensionality=(
                        settings.GEMINI_EMBEDDING_DIMENSIONS
                    ),
                )
            )

            if not response.embeddings:
                raise RuntimeError(
                    "Gemini returned no embeddings."
                )

            if len(response.embeddings) != len(batch):
                raise RuntimeError(
                    "Gemini returned an unexpected embedding count."
                )

            for item in response.embeddings:

                vector = item.values

                if not vector:
                    raise RuntimeError(
                        "Gemini returned an empty embedding."
                    )

                if len(vector) != settings.GEMINI_EMBEDDING_DIMENSIONS:
                    raise RuntimeError(
                        "Embedding dimensions do not match configuration."
                    )

                all_embeddings.append(vector)

        return all_embeddings


    async def embed_query(self, text: str) -> list[float]:
        """
        Generate an embedding for a user's search question.
        """

        text = text.strip()

        if not text:
            raise ValueError("Search query cannot be empty.")

        response = await asyncio.to_thread(
            self.client.models.embed_content,
            model=settings.GEMINI_EMBEDDING_MODEL,
            contents=text,
            config=types.EmbedContentConfig(
                task_type="RETRIEVAL_QUERY",
                output_dimensionality=(
                    settings.GEMINI_EMBEDDING_DIMENSIONS
                ),
            ),
        )

        if not response.embeddings:
            raise RuntimeError(
                "Gemini returned no query embedding."
            )

        vector = response.embeddings[0].values

        if not vector:
            raise RuntimeError(
                "Gemini returned an empty query embedding."
            )

        if len(vector) != settings.GEMINI_EMBEDDING_DIMENSIONS:
            raise RuntimeError(
                "Query embedding dimensions do not match configuration."
            )

        return vector
