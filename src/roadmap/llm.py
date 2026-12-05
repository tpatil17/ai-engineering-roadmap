import time
from functools import lru_cache
from typing import Protocol

import openai
from openai import AsyncOpenAI

from roadmap.config import Settings
from roadmap.fake_llm import LLMError, LLMResult


class LLMClient(Protocol):
    async def complete(self, prompt: str) -> LLMResult: ...


class RealLLM:
    def __init__(self, model: str):
        self.model_name = model
        key = Settings().openai_api_key
        if key is None:
            raise ValueError("OPENAI_API_KEY is not set.")
        self.client = AsyncOpenAI(max_retries=0, api_key=key.get_secret_value())

    async def complete(self, prompt: str) -> LLMResult:
        start = time.perf_counter()
        try:
            response = await self.client.responses.create(
                model=self.model_name, input=prompt
            )
        except openai.APIStatusError as e:
            # Covers rate limits (429), auth errors (401) and server errors (5xx).
            raise LLMError(e.status_code, "provider returned an error") from e
        except openai.APIConnectionError as e:
            # Network failures and timeouts: temporary, so retryable as a 503.
            raise LLMError(503, "could not reach provider") from e

        usage = response.usage
        return LLMResult(
            text=response.output_text,
            input_tokens=usage.input_tokens if usage else 0,
            output_tokens=usage.output_tokens if usage else 0,
            latency_ms=int((time.perf_counter() - start) * 1000),
        )


@lru_cache
def get_llm() -> LLMClient:
    return RealLLM(Settings().llm_model)
