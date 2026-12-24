import json
from collections.abc import AsyncGenerator
from typing import Any

import httpx
import pytest
from llmkit import LLMClient, Settings

from app.core.orders import order_status
from app.main import app, get_llm_client

BODY = {"model": "m", "messages": [{"role": "user", "content": "Where is order A100?"}]}
USAGE = {"prompt_tokens": 10, "completion_tokens": 5}
TOOL_CALL = {
    "id": "call_1",
    "type": "function",
    "function": {"name": "look_up_order", "arguments": '{"order_id": "A100"}'},
}


def _reply(message: dict[str, Any], finish_reason: str) -> httpx.Response:
    choice = {"message": message, "finish_reason": finish_reason}
    return httpx.Response(200, json={"model": "m", "choices": [choice], "usage": USAGE})


@pytest.fixture
async def model() -> AsyncGenerator[tuple[list[httpx.Response], list[Any]]]:
    """The model's next replies, and the requests it received."""
    replies: list[httpx.Response] = []
    requests: list[Any] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(json.loads(request.content))
        return replies.pop(0)

    settings = Settings(provider_api_key="k", base_url="http://model", max_retries=0)
    async with LLMClient(settings, transport=httpx.MockTransport(answer)) as llm:
        app.dependency_overrides[get_llm_client] = lambda: llm
        yield replies, requests
        app.dependency_overrides.clear()


async def test_agent_uses_the_tool_then_answers(
    client: httpx.AsyncClient, model: tuple[list[httpx.Response], list[Any]]
) -> None:
    replies, requests = model
    replies += [
        _reply({"content": None, "tool_calls": [TOOL_CALL]}, "tool_calls"),
        _reply({"content": "It arrives Friday."}, "stop"),
    ]

    response = await client.post("/v1/agent", json=BODY)

    assert response.status_code == 200
    assert response.json() == {
        "text": "It arrives Friday.",
        "finish_reason": "stop",
        "usage": {"input_tokens": 20, "output_tokens": 10},
        "steps": 2,
    }
    assert requests[1]["messages"][-1]["content"] == "shipped, arriving Friday"


async def test_agent_maps_provider_errors(
    client: httpx.AsyncClient, model: tuple[list[httpx.Response], list[Any]]
) -> None:
    model[0].append(httpx.Response(429))
    response = await client.post("/v1/agent", json=BODY)
    assert response.status_code == 429
    assert response.json()["error"]["code"] == "rate_limited"


@pytest.mark.parametrize(
    ("order_id", "expected"),
    [(" a100 ", "shipped, arriving Friday"), ("Z9", "There is no order Z9.")],
)
def test_order_status(order_id: str, expected: str) -> None:
    assert order_status(order_id) == expected
