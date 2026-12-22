from fastapi import FastAPI
from chatmessage.app.config import settings
import uvicorn
from typing import Any
from chatmessage.app.core.cors import setup_cors
from chatmessage.app.routes.message import router as message_router
from chatmessage.app.core.lifespan import lifespan

app = FastAPI(lifespan=lifespan)
setup_cors(app)

@app.get("/health")
def health() -> Any:
    return {"status": "ok"}

app.include_router(message_router)

def main() -> None:
    uvicorn.run(
        app,
        host=settings.host,
        port=settings.port
    )