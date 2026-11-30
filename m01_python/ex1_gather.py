import asyncio
import time

from roadmap.fake_llm import FakeLLM, LLMResult


async def run_sequential(llm: FakeLLM, prompts: list[str]) -> list[LLMResult]:
    """Await each call one after another."""
    results = []
    for prompt in prompts:
        results.append(await llm.complete(prompt))
    return results


async def run_concurrent(llm: FakeLLM, prompts: list[str]) -> list[LLMResult]:
    """Run all calls at once; results come back in input order."""
    return await asyncio.gather(*(llm.complete(prompt) for prompt in prompts))


def prompts_generator(n: int) -> list[str]:
    return [f"prompt {i}" for i in range(n)]


async def main() -> None:
    prompts = prompts_generator(20)

    start = time.perf_counter()
    await run_sequential(FakeLLM(seed=1), prompts)
    sequential_s = time.perf_counter() - start

    start = time.perf_counter()
    await run_concurrent(FakeLLM(seed=1), prompts)
    concurrent_s = time.perf_counter() - start

    print(f"sequential: {sequential_s:.2f} s")
    print(f"concurrent: {concurrent_s:.2f} s")
    print(f"speedup:    {sequential_s / concurrent_s:.1f}x")


if __name__ == "__main__":
    asyncio.run(main())
