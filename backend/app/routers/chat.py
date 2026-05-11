from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..ai_service import generate_ai_answer
from ..crud import build_chat_context
from ..database import get_db
from ..schemas import ChatRequest, ChatResponse


router = APIRouter(tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    intent, related_data, suggested_action, fallback = build_chat_context(db, request.message)
    answer = generate_ai_answer(request.message, intent, related_data, fallback)
    return {
        "answer": answer,
        "intent": intent,
        "related_data": related_data,
        "suggested_action": suggested_action,
    }
