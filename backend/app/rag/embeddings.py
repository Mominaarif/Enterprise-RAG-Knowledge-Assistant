
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from app.core.config import settings


embeddings = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-001",
    google_api_key=settings.GOOGLE_API_KEY,
    task_type="RETRIEVAL_DOCUMENT"
)


async def generate_document_embeddings(texts):

    vectors = await embeddings.aembed_documents(
        texts
    )

    return vectors


async def generate_query_embedding(query):

    vector = await embeddings.aembed_query(
        query
    )

    return vector
