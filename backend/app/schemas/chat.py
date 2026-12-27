
from pydantic import BaseModel, Field, ConfigDict


class ChatRequest(BaseModel):

    question: str = Field(
        min_length=2,
        max_length=4000
    )

    document_ids: list[str] | None = Field(
        default=None,
        max_length=20
    )

    conversation_id: str | None = None


class CitationResponse(BaseModel):

    document_id: str
    chunk_id: str
    filename: str
    page_number: int
    relevant_text: str


class ChatResponse(BaseModel):

    conversation_id: str
    answer: str
    citations: list[CitationResponse]
    retrieved_chunks: int
