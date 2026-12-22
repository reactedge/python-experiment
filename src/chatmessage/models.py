from pydantic import BaseModel, Field
from typing import Literal

class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1, max_length=1000)


class ChatRequest(BaseModel):
    message: list[ChatMessage]
    user_id: str | None = None
    max_tokens: int = Field(default=500, ge=1, le=4096)

class ChatResponse(BaseModel):
    answer: str = Field(min_length=10, max_length=300)
    sources: str = Field(min_length=3, max_length=20)
    token_usage: int

class FinalChatResponse(ChatResponse):
    correlation_id: str = Field(min_length=10, max_length=100)