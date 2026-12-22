from ...models import ChatRequest, ChatResponse
from chatmessage.app.config import settings
import json
from chatmessage.app.clients.api_client import fetch_endpoints
import httpx
from chatmessage.app.observability.observer_handler import ObserverHandler

class MessageService:
    def validate_request(self, req: ChatRequest) -> ChatRequest:        
        validated_request = ChatRequest.model_validate(req)
        with open("request.json", "w") as f:
            f.write(json.dumps(validated_request.model_dump(), indent=4))

        return validated_request            

    @staticmethod
    def add_message(req: ChatRequest) -> ChatResponse:
        print(f"adding message", req)
        message_summary = (
            f"There are {len(req.message)} messages "
            f"and the first one is {req.message[0].content}"
        )

        response = ChatResponse(
            answer=message_summary,
            sources=settings.source,
            token_usage=10
        )

        return response

    @staticmethod
    async def generate_message(
        req: ChatRequest,
        client: httpx.AsyncClient,
        observerHandler: ObserverHandler
    ) -> ChatResponse:
        responses = await fetch_endpoints(client, req, observerHandler.getContextCorrelationId())

        return ChatResponse(
            answer=f"Fetched {len(type(responses).model_fields)} endpoints",
            sources=settings.source,
            token_usage=0
        )