from fastapi import APIRouter
from chatmessage.models import ChatRequest
from chatmessage.app.observability.observer_handler import ObserverHandler
from chatmessage.app.services.message import MessageService
from chatmessage.models import FinalChatResponse
from typing import Any
from chatmessage.app.config import settings
from fastapi import Body
import httpx
from fastapi import Request
from pydantic import ValidationError

router = APIRouter()

@router.post("/v1/message/add")
def addMessage(
    req: Any = Body(...)
) -> FinalChatResponse:
    observer_handler = ObserverHandler()
    message_service = MessageService()

    try:
        validated_request = message_service.validate_request(req)
    except ValidationError as e:
        return FinalChatResponse(
            answer=str(e),
            sources=settings.source,
            token_usage=0,
            correlation_id=observer_handler.getContextCorrelationId()
        )

    result = message_service.add_message(validated_request)

    observer_handler.observe_message(validated_request)

    return FinalChatResponse(
        **result.model_dump(),
        correlation_id=observer_handler.getContextCorrelationId()
    )

@router.post("/v1/message/generate")
async def generateMessage(
    req: ChatRequest,
    request: Request
) -> FinalChatResponse:
    observer_handler = ObserverHandler()
    client: httpx.AsyncClient = request.app.state.http_client

    messageService = MessageService()

    result = await messageService.generate_message(req, client, observer_handler)

    observer_handler.observe_message_generated(result)

    return FinalChatResponse(
        **result.model_dump(),
        correlation_id=observer_handler.getContextCorrelationId()
    )