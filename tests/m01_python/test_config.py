import pydantic
import pytest

from src.roadmap.config import Settings


def test_default():
    settings = Settings()
    assert settings.llm_model == "Temp-LLM"
    assert settings.llm_timeout_s == 10
    assert settings.max_concurrency == 10


def test_override(monkeypatch):

    monkeypatch.setenv("ROADMAP_MAX_CONCURRENCY", "5")
    settings = Settings()

    assert settings.max_concurrency == 5


def test_invalid_value_rejected():

    with pytest.raises(pydantic.ValidationError):
        Settings(max_concurrency=0)  # Invalid value, should raise ValueError


def test_type_conversion():

    settings = Settings(llm_timeout_s="2.5")  # Should convert string to int
    assert type(settings.llm_timeout_s) == float
