import asyncio
from dataclasses import dataclass

from roadmap.fake_llm import LLMError, LLMResult


@dataclass
class BatchResult:
    successes: dict[int, LLMResult]  # key = index of the prompt
    failures: dict[int, str]  # reason: "timeout", "http_429" or "http_500"


async def run_batch(
    llm, prompts: list[str], concurrency: int, timeout: float
) -> BatchResult:
    """Run a batch of prompts and return the results in input order."""

    semaphore = asyncio.Semaphore(concurrency)
    successes: dict[int, LLMResult] = {}
    failures: dict[int, str] = {}

    async def bounded_complete(index: int, prompt: str):

        async with semaphore:
            try:
                result = await asyncio.wait_for(llm.complete(prompt), timeout)
                successes[index] = result
            except TimeoutError:
                failures[index] = "timeout"
            except LLMError as e:
                if e.status_code == 429:
                    failures[index] = "http_429"
                elif e.status_code == 500:
                    failures[index] = "http_500"
                else:
                    failures[index] = f"unknown_error_{e.status_code}"

    await asyncio.gather(
        *(bounded_complete(i, prompt) for i, prompt in enumerate(prompts))
    )

    return BatchResult(successes=successes, failures=failures)
