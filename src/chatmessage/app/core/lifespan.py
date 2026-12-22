from chatmessage.app.config import output_config
import httpx
from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator
from fastapi import FastAPI

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    output_config()
    async with httpx.AsyncClient(
        base_url="https://httpbingo.org",
        timeout=10.0
    ) as client:

        app.state.http_client = client

        print("  + [BOOT] HTTP client initialized")

        yield

    print("  + [SHUTDOWN] HTTP client closed")