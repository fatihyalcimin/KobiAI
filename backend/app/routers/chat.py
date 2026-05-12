from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..ai_service import LLMServiceError, generate_ai_answer
from ..crud import NO_DATA_MESSAGE, build_chat_context
from ..database import get_db
from ..schemas import ChatRequest, ChatResponse


router = APIRouter(tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    intent, related_data, suggested_action, answer_focus, resolved_query = build_chat_context(
        db,
        request.message,
        [item.model_dump() for item in request.history],
    )
    try:
        answer, model = generate_ai_answer(
            request.message,
            intent,
            related_data,
            answer_focus,
            resolved_query=resolved_query,
            history=[item.model_dump() for item in request.history],
        )
        answer_source = "openai"
        if related_data.get("computed_answer") and answer.strip() == NO_DATA_MESSAGE:
            answer = related_data["computed_answer"]
            model = "deterministic-context"
            answer_source = "local"
    except LLMServiceError as exc:
        if related_data.get("computed_answer"):
            return {
                "answer": related_data["computed_answer"],
                "intent": intent,
                "related_data": related_data,
                "suggested_action": suggested_action,
                "answer_source": "local",
                "model": "deterministic-context",
            }
        raise HTTPException(
            status_code=503,
            detail={
                "message": str(exc),
                "code": exc.code,
            },
        ) from exc

    return {
        "answer": answer,
        "intent": intent,
        "related_data": related_data,
        "suggested_action": suggested_action,
        "answer_source": answer_source,
        "model": model,
    }
