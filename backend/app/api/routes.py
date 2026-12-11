from fastapi import APIRouter, Depends, HTTPException, status
from app.config.settings import get_settings
from app.models.schemas import ChatRequest, ChatResponse, HealthResponse
from app.security.auth import verify_api_token
from app.security.rate_limit import check_rate_limit
from app.services.database_service import check_database_health
from app.services.gemini_service import (
    create_conversation,
    get_conversation_history,
    handle_chat,
)
from app.validators.sql_validator import ALLOWED_SCHEMA, ALLOWED_TABLES

router = APIRouter(prefix="/api", tags=["analytics"])


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(
        status="ok",
        environment=settings.ENVIRONMENT,
        database_connected=check_database_health(),
    )


@router.get(
    "/metadata",
    dependencies=[Depends(verify_api_token), Depends(check_rate_limit)],
)
def get_metadata() -> dict:
    return {
        "schema": ALLOWED_SCHEMA,
        "tables": {k: sorted(v) for k, v in ALLOWED_TABLES.items()},
        "currency": "INR",
        "date_column": "created_at",
    }


@router.post(
    "/conversations",
    dependencies=[Depends(verify_api_token), Depends(check_rate_limit)],
)
def new_conversation() -> dict:
    return {"conversation_id": create_conversation()}


@router.get(
    "/conversations/{conversation_id}",
    dependencies=[Depends(verify_api_token), Depends(check_rate_limit)],
)
def read_conversation(conversation_id: str) -> dict:
    return {
        "conversation_id": conversation_id,
        "messages": get_conversation_history(conversation_id),
    }


@router.post(
    "/chat",
    response_model=ChatResponse,
    dependencies=[Depends(verify_api_token), Depends(check_rate_limit)],
)
def chat(request: ChatRequest) -> ChatResponse:
    try:
        return handle_chat(request.question, request.conversation_id)
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while processing your analytics request.",
        ) from exc
