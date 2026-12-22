from chatmessage.models import ChatRequest, ChatResponse
from chatmessage.app.observability.context import RequestContext
from chatmessage.app.observability.contracts.message_event import build_message_event, build_message_generated_event
from chatmessage.app.observability.observers.message_observer import MessageObserver
from chatmessage.app.observability.context import RequestContext

class ObserverHandler:

    def __init__(self) -> None:
        self._context = RequestContext.create()
        self._message_observer = MessageObserver()

    def observe_message(self, request: ChatRequest) -> None:
        event = build_message_event(
            context=self._context,
            request=request
        )

        self._message_observer.observe(event)

    def observe_message_generated(self, response: ChatResponse) -> None:
        event = build_message_generated_event(
            context=self._context,
            response=response
        )

        self._message_observer.observe(event)

    def getContextCorrelationId(self) -> str:
        return self._context.correlation_id