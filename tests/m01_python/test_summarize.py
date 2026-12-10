import pytest
from fastapi.testclient import TestClient
from httpx import ASGITransport, AsyncClient

from roadmap.fake_llm import FakeLLM
from roadmap.llm import get_llm
from roadmap.main import app, build_prompt
from roadmap.models import SummarizeRequest, SummarizeResponse


@pytest.fixture
def fake():
    llm = FakeLLM(latency=(0.01, 0.01))
    app.dependency_overrides[get_llm] = lambda: llm
    yield llm
    app.dependency_overrides.clear()


@pytest.fixture
def empty_llm():
    class EmptyReplyLLM(FakeLLM):
        async def complete(self, prompt: str):
            # FIXED: Await the coroutine before trying to call ._replace()
            response_obj = await super().complete(prompt)
            response_obj.text = ""
            return response_obj

    llm = EmptyReplyLLM(latency=(0.01, 0.01))
    app.dependency_overrides[get_llm] = lambda: llm
    yield llm
    app.dependency_overrides.clear()


client = TestClient(app)

TEXT = (
    "D-Day, on June 6, 1944, was the Allied invasion of Normandy. "
    "It required years of planning and turned the tide of the war in Europe."
)


def test_happy_path(fake):

    response = client.post(
        "/summarize", json={"text": TEXT, "max_words": 50, "style": "paragraph"}
    )

    assert response.status_code == 200
    SummarizeResponse.model_json_schema(response.json())


def test_text_too_short(fake):

    response = client.post(
        "/summarize", json={"text": "Too short", "max_words": 50, "style": "paragraph"}
    )

    assert response.status_code == 422


def test_max_words_out_of_range(fake):

    response_1 = client.post(
        "/summarize", json={"text": TEXT, "max_words": 5, "style": "paragraph"}
    )
    response_2 = client.post(
        "/summarize", json={"text": TEXT, "max_words": 500, "style": "paragraph"}
    )

    assert response_1.status_code == 422
    assert response_2.status_code == 422


def test_bad_style(fake):

    response = client.post(
        "/summarize", json={"text": TEXT, "max_words": 50, "style": "poem"}
    )

    assert response.status_code == 422


def test_invalid_input_costs_nothing(fake):

    response = client.post(
        "/summarize", json={"text": "Too short", "max_words": 5, "style": "poem"}
    )

    assert response.status_code == 422
    assert fake.calls == 0


async def test_empty_reply_is_502(empty_llm):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.post(
            "/summarize", json={"text": TEXT, "max_words": 50, "style": "paragraph"}
        )

    assert response.status_code == 502


def test_build_prompt_style():

    req_paragraph = {"text": TEXT, "max_words": 50, "style": "paragraph"}
    req_bullets = {"text": TEXT, "max_words": 50, "style": "bullets"}

    prompt_paragraph = build_prompt(SummarizeRequest(**req_paragraph))
    prompt_bullets = build_prompt(SummarizeRequest(**req_bullets))

    assert "as one paragraph" in prompt_paragraph
    assert "as bullet points" in prompt_bullets
