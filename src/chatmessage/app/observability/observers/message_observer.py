from chatmessage.app.observability.contracts.message_event import MessageEvent
from opentelemetry import trace
from chatmessage.app.observability.tracing import tracer

class MessageObserver:

    def observe(self, event: MessageEvent) -> None:
        with tracer.start_as_current_span(event.event_type) as span:
            span.set_attribute(
                "trace_id",
                event.trace_id
            )

            span.set_attribute(
                "event_type",
                event.event_type
            )

            span.set_attribute(
                "request.message_content",
                event.message_content
            )

            print(event.model_dump_json(indent=2))
