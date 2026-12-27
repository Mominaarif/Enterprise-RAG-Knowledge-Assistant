
# from pydantic_settings import BaseSettings, SettingsConfigDict


# class Settings(BaseSettings):

#     APP_NAME: str = "Enterprise RAG Knowledge Assistant"
#     DEBUG: bool = True

#     MONGODB_URL: str
#     MONGODB_DATABASE: str = "enterprise_rag_db"

#     GOOGLE_API_KEY: str

#     CHROMA_PERSIST_DIRECTORY: str = "./chroma_db"

#     UPLOAD_DIRECTORY: str = "./uploads"
#     MAX_UPLOAD_SIZE: int = 20 * 1024 * 1024

#     SECRET_KEY: str
#     ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

#     model_config = SettingsConfigDict(
#         env_file=".env",
#         extra="ignore"
#     )


# settings = Settings()

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    APP_NAME: str = "Enterprise RAG Knowledge Assistant"
    DEBUG: bool = False

    MONGODB_URL: str
    MONGODB_DATABASE: str = "enterprise_rag_db"

    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 20

    UPLOAD_DIRECTORY: str = "./uploads"
    MAX_UPLOAD_SIZE: int = 20 * 1024 * 1024

    FRONTEND_URL: str = "http://localhost:3000"

    GOOGLE_API_KEY: str
    GEMINI_EMBEDDING_MODEL: str = "gemini-embedding-001"
    GEMINI_EMBEDDING_DIMENSIONS: int = 3072
    GEMINI_CHAT_MODEL: str = "gemini-3.8-flash"
    GEMINI_CHAT_FALLBACK_MODEL: str = "gemini-3.5-flash-lite"

    CHROMA_PERSIST_DIRECTORY: str = "./storage/chroma"
    CHROMA_COLLECTION_NAME: str = "enterprise_rag_chunks"

    CHUNK_SIZE: int = 1200
    CHUNK_OVERLAP: int = 150
    EMBEDDING_BATCH_SIZE: int = 20
    INGESTION_MAX_RETRIES: int = 3

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    ) 
   

settings = Settings()  # type: ignore[call-arg]
