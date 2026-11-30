import pydantic
import pytest

from roadmap.config import Settings


def test_default():
    settings = Settings()
    assert settings.llm_model == "Temp-LLM"
    assert settings.llm_timeout_s == 10
    assert settings.max_concurrency == 10


def test_override(monkeypatch):

    monkeypatch.setenv("ROADMAP_MAX_CONCURRENCY", "5")
    settings = Settings()

    assert settings.max_concurrency == 5


def test_invalid_value_rejected(monkeypatch):

    monkeypatch.setenv("ROADMAP_MAX_CONCURRENCY", "0")  # Invalid value
    with pytest.raises(pydantic.ValidationError):
        Settings()


def test_type_conversion(monkeypatch):

    monkeypatch.setenv("ROADMAP_LLM_TIMEOUT_S", "2.5")

    settings = Settings()  # the env var string becomes a float

    assert settings.llm_timeout_s == 2.5
