from chatmessage.app.observability.context import RequestContext
from chatmessage.app.observability.contracts.base_event import build_base_event, BaseEvent
from chatmessage.models import ChatMessage, ChatRequest, ChatResponse
from pydantic import BaseModel
from typing import Optional

class MessageEvent(BaseEvent):
    message_content: str
    max_tokens: int
    user_id: Optional[str] = None

def build_message_event(
    context: RequestContext,
    request: ChatRequest,
) -> MessageEvent:
    base_event = build_base_event(
        event_type="message_received",
        trace_id=context.request_trace_id,
        correlation_id=context.correlation_id,
        source={
            "service": "chat-message",
            "component": "message-observer"
        }
    )

    return MessageEvent(
        **base_event.model_dump(),
        message_content=request.message[0].content,
        max_tokens=request.max_tokens,
        user_id=request.user_id
    )

def build_message_generated_event(
    context: RequestContext,
    response: ChatResponse,
) -> MessageEvent:
    base_event = build_base_event(
        event_type="message_generated",
        trace_id=context.request_trace_id,
        correlation_id=context.correlation_id,
        source={
            "service": "chat-message",
            "component": "message-observer"
        }
    )

    return MessageEvent(
        **base_event.model_dump(),
        message_content=response.answer,
        max_tokens=response.token_usage,      
    )