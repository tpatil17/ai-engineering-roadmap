import asyncio

from roadmap.fake_llm import FakeLLM, LLMResult


async def call_with_timeout(
    llm: FakeLLM, prompt: str, per_call_timeout: float
) -> LLMResult | Exception:
    """Call llm.complete with a timeout."""
    try:
        return await asyncio.wait_for(llm.complete(prompt), per_call_timeout)
    except TimeoutError as e:
        return e


async def run_with_timeouts(
    llm: FakeLLM, prompts: list[str], per_call_timeout: float
) -> tuple[list[LLMResult | Exception], int]:
    """Run calls with a timeout for each call."""
    result = await asyncio.gather(
        *(call_with_timeout(llm, prompt, per_call_timeout) for prompt in prompts),
        return_exceptions=True,
    )

    # Count the number of timeouts
    timeout_count = sum(1 for r in result if isinstance(r, asyncio.TimeoutError))

    return (result, timeout_count)
