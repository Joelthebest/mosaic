from pydantic import BaseModel


class ChatResponse(BaseModel):
    module: str
    answer: str


def answer_query(module: str, query: str) -> ChatResponse:
    return ChatResponse(
        module=module,
        answer=f"Module={module}. Received query: {query}. Next step is to connect live data sources.",
    )

