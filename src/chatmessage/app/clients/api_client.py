import asyncio
from fastapi import responses
import httpx, json

from pydantic import BaseModel
from uuid import UUID

from chatmessage.models import ChatRequest
from chatmessage.app.config import settings

class UUIDResponse(BaseModel):
    uuid: UUID

class GetResponse(BaseModel):
    args: dict[str, list[str]]
    headers: dict[str, list[str]]
    url: str

class HeadersResponse(BaseModel):
    headers: dict[str, list[str]]

class BearerResponse(BaseModel):
    authenticated: bool
    token: str

class FetchEndpointsResponse(BaseModel):
    get: GetResponse
    uuid: UUIDResponse
    headers: HeadersResponse
    bearer: BearerResponse
    no_auth_status: int

async def fetch_endpoints(
    client: httpx.AsyncClient,
    request: ChatRequest,
    correlation_id: str
) -> FetchEndpointsResponse:

    params = {
        "max_tokens": request.max_tokens,
        "message_count": len(request.message)
    }

    headers = {
        "X-Application": "chatmessage",
        "X-Correlation-ID": correlation_id
    }

    get, uuid, headers_result, bearer, no_auth = await asyncio.gather(
        fetch_get(client, params, headers),
        fetch_uuid(client),
        fetch_headers(client, headers),
        fetch_with_authentication(client),
        fetch_without_authentication(client)
    )

    return FetchEndpointsResponse(
        get=get,
        uuid=uuid,
        headers=headers_result,
        bearer=bearer,
        no_auth_status=no_auth
    )

async def fetch_get(
    client: httpx.AsyncClient,
    params: httpx.QueryParams | dict[str, int],
    headers: dict[str, str] 

) -> GetResponse:

    response = await client.get("/get", params=params, headers=headers)

    response.raise_for_status()

    return GetResponse.model_validate_json(response.text)

async def fetch_headers(
    client: httpx.AsyncClient,
    headers: dict[str, str]
) -> HeadersResponse:

    response = await client.get("/headers", headers=headers)

    response.raise_for_status()

    return HeadersResponse.model_validate_json(response.text)

async def fetch_without_authentication(
    client: httpx.AsyncClient
) -> int:

    response = await client.get("/bearer")

    return response.status_code


async def fetch_with_authentication(
    client: httpx.AsyncClient
) -> BearerResponse:

    response = await client.get(
        "/bearer",
        headers={
            "Authorization": (
                f"Bearer {settings.test_token.get_secret_value()}"
            )
        }
    )

    response.raise_for_status()

    return BearerResponse.model_validate_json(response.text)


async def fetch_uuid(
    client: httpx.AsyncClient
) -> UUIDResponse:

    response = await client.get("/uuid")
    print(f"uuid response: {response.text}")

    return UUIDResponse.model_validate_json(response.text)