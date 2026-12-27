
import logging

from fastapi import APIRouter, Depends, HTTPException, status
from bson import ObjectId

from app.core.dependencies import get_workspace_context
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_service import ChatService


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/workspaces/{workspace_id}/chat",
    tags=["RAG Chat"],
)


@router.post(
    "",
    response_model=ChatResponse,
    status_code=status.HTTP_200_OK,
)
async def chat_with_documents(
    workspace_id: str,
    request: ChatRequest,
    context: dict = Depends(get_workspace_context),
):

    # The dependency has already validated workspace membership.
    try:

        service = ChatService()

        result = await service.chat(
            question=request.question,
            organization_id=context["organization_id"],
            workspace_id=context["workspace_id"],
            user_id=str(context["user"]["_id"]),
            document_ids=request.document_ids,
            conversation_id=request.conversation_id,
        )

        return ChatResponse(**result)

    except ValueError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

    except Exception:

        logger.exception(
            "RAG chat request failed for workspace %s",
            workspace_id,
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to generate an answer. Please try again.",
        )

    except RuntimeError as exc:
        logger.error("AI generation unavailable: %s", exc)
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        )
