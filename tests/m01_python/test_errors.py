import pytest
from fastapi.testclient import TestClient

from roadmap.fake_llm import FakeLLM, LLMError
from roadmap.llm import get_llm
from roadmap.main import app

FAST = (0.01, 0.01)

TEXT = (
    "D-Day, on June 6, 1944, was the Allied invasion of Normandy. "
    "It required years of planning and turned the tide of the war in Europe."
)

client = TestClient(app)


@pytest.fixture(autouse=True)
def fast_retries(monkeypatch):
    monkeypatch.setenv("ROADMAP_RETRY_BASE_S", "0.001")
    yield
    app.dependency_overrides.clear()


class RaisingLLM:
    def __init__(self, error: Exception):
        self.error = error

    async def complete(self, prompt: str):
        raise self.error


def test_upstream_timeout(monkeypatch):
    monkeypatch.setenv("ROADMAP_LLM_TIMEOUT_S", "0.05")
    monkeypatch.setenv("ROADMAP_RETRY_ATTEMPTS", "1")
    app.dependency_overrides[get_llm] = lambda: FakeLLM(hang_rate=1.0)

    response = client.post("/summarize", json={"text": TEXT})

    assert response.status_code == 504
    assert response.json()["code"] == "upstream_timeout"


def test_upstream_rate_limited():
    app.dependency_overrides[get_llm] = lambda: FakeLLM(latency=FAST, rate_429=1.0)

    response = client.post("/summarize", json={"text": TEXT})

    assert response.status_code == 503
    assert response.json()["code"] == "upstream_rate_limited"
    assert response.headers["Retry-After"] == "5"


def test_upstream_server_error():
    app.dependency_overrides[get_llm] = lambda: FakeLLM(latency=FAST, rate_500=1.0)

    response = client.post("/summarize", json={"text": TEXT})

    assert response.status_code == 502
    assert response.json()["code"] == "upstream_error"


def test_upstream_auth_error():
    app.dependency_overrides[get_llm] = lambda: RaisingLLM(LLMError(401, "auth"))

    response = client.post("/summarize", json={"text": TEXT})

    assert response.status_code == 500
    assert response.json()["code"] == "internal_error"
    assert "401" not in response.text


def test_validation_error_shape():
    app.dependency_overrides[get_llm] = lambda: FakeLLM(latency=FAST)

    response = client.post("/summarize", json={"text": "a" * 10})

    assert response.status_code == 422
    assert response.json()["code"] == "invalid_request"
    assert "text" in response.json()["fields"]


def test_unexpected_error_hides_details():
    app.dependency_overrides[get_llm] = lambda: RaisingLLM(ValueError("secret detail"))
    safe_client = TestClient(app, raise_server_exceptions=False)

    response = safe_client.post("/summarize", json={"text": TEXT})

    assert response.status_code == 500
    assert response.json()["code"] == "internal_error"
    assert "ValueError" not in response.text
    assert "secret detail" not in response.text


def test_request_id():
    app.dependency_overrides[get_llm] = lambda: FakeLLM(latency=FAST, rate_500=1.0)

    response = client.post("/summarize", json={"text": TEXT})

    assert response.headers["X-Request-ID"]
    assert response.json()["request_id"] == response.headers["X-Request-ID"]
