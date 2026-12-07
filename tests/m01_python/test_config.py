import pydantic
import pytest

from roadmap.config import Settings


def test_default():

    settings = Settings(_env_file=None)
    assert settings.llm_model == "gpt-4o-mini"
    assert settings.llm_timeout_s == 10
    assert settings.max_concurrency == 10


def test_override(monkeypatch):

    monkeypatch.setenv("ROADMAP_MAX_CONCURRENCY", "5")
    settings = Settings(_env_file=None)

    assert settings.max_concurrency == 5


def test_invalid_value_rejected(monkeypatch):

    monkeypatch.setenv("ROADMAP_MAX_CONCURRENCY", "0")  # Invalid value
    with pytest.raises(pydantic.ValidationError):
        Settings(_env_file=None)


def test_type_conversion(monkeypatch):

    monkeypatch.setenv("ROADMAP_LLM_TIMEOUT_S", "2.5")

    settings = Settings(_env_file=None)  # the env var string becomes a float

    assert settings.llm_timeout_s == 2.5
