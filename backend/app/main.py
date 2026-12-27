
# from contextlib import asynccontextmanager

# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware

# from app.db.mongodb import (
#     connect_to_mongodb,
#     close_mongodb_connection
# )

# from app.db.indexes import create_indexes

# from app.api.v1.documents import router as documents_router


# @asynccontextmanager
# async def lifespan(app: FastAPI):

#     await connect_to_mongodb()
#     await create_indexes()

#     yield

#     await close_mongodb_connection()


# app = FastAPI(
#     title="Enterprise RAG Knowledge Assistant",
#     version="1.0.0",
#     lifespan=lifespan
# )

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:3000"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"]
# )

# app.include_router(
#     documents_router,
#     prefix="/api/v1"
# )


# @app.get("/")
# async def root():

#     return {
#         "message": "Enterprise RAG Knowledge Assistant",
#         "status": "running"
#     }


# @app.get("/health")
# async def health():

#     return {"status": "healthy"}


from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings

from app.db.mongodb import (
    connect_to_mongodb,
    close_mongodb_connection
)

from app.db.indexes import initialize_database

from app.api.v1.auth import router as auth_router
from app.api.v1.workspaces import router as workspace_router
from app.api.v1.documents import router as document_router
from app.api.v1.chat import router as chat_router

@asynccontextmanager
async def lifespan(app: FastAPI):

    await connect_to_mongodb()

    await initialize_database()

    yield

    await close_mongodb_connection()


app = FastAPI(
    title=settings.APP_NAME,
    description="Enterprise RAG Knowledge Assistant API",
    version="1.0.0",
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(
    chat_router,
    prefix="/api/v1"
)

app.include_router(
    auth_router,
    prefix="/api/v1"
)

app.include_router(
    workspace_router,
    prefix="/api/v1"
)

app.include_router(
    document_router,
    prefix="/api/v1"
)


@app.get("/health")
async def health_check():

    return {
        "status": "healthy",
        "application": settings.APP_NAME
    }