import asyncio
from collections.abc import Awaitable, Callable

from m01_python.ex5_run_batch import BatchResult
from roadmap.fake_llm import LLMError, LLMResult
from roadmap.rate_limit import TokenBucket
from roadmap.retry import call_with_retry


async def run_rate_limited_batch(
    llm,
    prompts: list[str],
    *,
    concurrency: int,
    bucket: TokenBucket,
    per_call_timeout: float,
    attempts: int,
    sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
) -> BatchResult:
    semaphore = asyncio.Semaphore(concurrency)
    successes: dict[int, LLMResult] = {}
    failures: dict[int, str] = {}

    async def limited_call(prompt: str) -> LLMResult:

        await bucket.acquire()
        return await asyncio.wait_for(llm.complete(prompt), timeout=per_call_timeout)

    async def one(index: int, prompt: str) -> None:
        async with semaphore:
            try:
                successes[index] = await call_with_retry(
                    lambda: limited_call(prompt),
                    attempts=attempts,
                    attempt_timeout=None,
                    sleep=sleep,
                )
            except TimeoutError:
                failures[index] = "timeout"
            except LLMError as e:
                failures[index] = f"http_{e.status_code}"

    await asyncio.gather(*(one(i, p) for i, p in enumerate(prompts)))
    return BatchResult(successes=successes, failures=failures)
