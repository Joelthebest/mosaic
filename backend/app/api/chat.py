from fastapi import APIRouter
from pydantic import BaseModel

from app.services.chat_service import ChatResponse, answer_query

router = APIRouter()


class ChatRequest(BaseModel):
    module: str
    query: str


@router.post("/query", response_model=ChatResponse)
def query_chat(payload: ChatRequest) -> ChatResponse:
    return answer_query(payload.module, payload.query)

