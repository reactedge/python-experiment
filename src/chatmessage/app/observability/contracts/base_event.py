from datetime import datetime, timezone
from pydantic import BaseModel


class BaseEvent(BaseModel):
    event_type: str
    event_version: str
    timestamp: str
    correlation_id: str
    trace_id: str
    source: dict[str, object]


def build_base_event(
    event_type: str,
    trace_id: str,
    correlation_id: str,
    source: dict[str, object]
) -> BaseEvent:
    return BaseEvent(
        event_type=event_type,
        event_version="1.0",
        timestamp=datetime.now(timezone.utc).isoformat(),
        correlation_id=correlation_id,
        trace_id=trace_id,
        source=source
    )