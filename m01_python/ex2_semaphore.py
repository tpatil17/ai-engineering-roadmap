import asyncio

from roadmap.fake_llm import FakeLLM, LLMResult

FAST = (0.01, 0.01)


async def run_unbounded(
    llm: FakeLLM, prompts: list[str]
) -> list[LLMResult | Exception]:
    """Run all calls at once; results come back in input order."""
    return await asyncio.gather(
        *(llm.complete(prompt) for prompt in prompts), return_exceptions=True
    )


async def run_bounded(
    llm: FakeLLM, prompts: list[str], max_concurrent: int
) -> list[LLMResult | Exception]:
    """Run calls with a limit on the number of concurrent calls."""
    semaphore = asyncio.Semaphore(max_concurrent)

    async def bounded_complete(prompt: str) -> LLMResult | Exception:
        async with semaphore:
            return await llm.complete(prompt)

    return await asyncio.gather(
        *(bounded_complete(prompt) for prompt in prompts), return_exceptions=True
    )
