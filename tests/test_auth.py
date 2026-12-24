import httpx
import pytest
from llmkit import LLMClient
from pydantic import ValidationError

from app.main import app
from app.provider import FakeProvider

BODY = {"model": "fake-1", "messages": [{"role": "user", "content": "Hi"}]}


@pytest.fixture
def env(monkeypatch: pytest.MonkeyPatch) -> pytest.MonkeyPatch:
    monkeypatch.setenv("LLMKIT_PROVIDER_API_KEY", "test-key")
    monkeypatch.setenv("LLMKIT_BASE_URL", "http://test")
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "")
    return monkeypatch


@pytest.mark.parametrize("path", ["/v1/completions", "/v1/completions/stream", "/v1/agent"])
@pytest.mark.parametrize("header", ["", "Bearer wrong", "Bearer é", "Basic test-key"])
async def test_rejects_a_missing_or_wrong_key(
    client: httpx.AsyncClient, fake: FakeProvider, path: str, header: str
) -> None:
    response = await client.post(path, json=BODY, headers={b"Authorization": header.encode()})
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthorized"
    assert fake.calls == 0


async def test_health_check_needs_no_key(client: httpx.AsyncClient) -> None:
    del client.headers["Authorization"]
    assert (await client.get("/healthz")).status_code == 200


async def test_startup_opens_the_client_and_reads_the_key(env: pytest.MonkeyPatch) -> None:
    env.setenv("APP_API_KEY", "from-env")
    async with app.router.lifespan_context(app):
        assert isinstance(app.state.provider, LLMClient)
        assert app.state.api_key == "from-env"


async def test_does_not_start_without_a_key(env: pytest.MonkeyPatch) -> None:
    env.setenv("APP_API_KEY", "")
    with pytest.raises(ValidationError, match="api_key"):
        async with app.router.lifespan_context(app):
            pass
