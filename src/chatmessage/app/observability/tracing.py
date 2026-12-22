from opentelemetry import trace

from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from chatmessage.app.config import settings

from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import (
    OTLPSpanExporter,
)

resource = Resource.create({
    "service.name": settings.otel_service_name,
    "service.version": settings.otel_version,
})


provider = TracerProvider(resource=resource)

otlp_exporter = OTLPSpanExporter(
    endpoint=settings.otel_endpoint,
    insecure=True,
)

span_processor = BatchSpanProcessor(
    otlp_exporter
)

provider.add_span_processor(
    span_processor
)

trace.set_tracer_provider(provider)

tracer = trace.get_tracer(__name__)