import asyncio
import time

from src.roadmap.fake_llm import FakeLLM


async def sequential_calls(llm: str, prompts: list[str]):
    start = time.perf_counter()
    results = []
    for prompt in prompts:
        result = await llm.complete(prompt)
        results.append(result)
    end = time.perf_counter()
    return [results, end - start]


async def concurrent_calls(llm: str, prompts: list[str]):
    start = time.perf_counter()
    tasks = [asyncio.create_task(llm.complete(prompt)) for prompt in prompts]
    results = await asyncio.gather(*tasks)
    end = time.perf_counter()
    return [results, end - start]


def prompts_generator(n: int) -> list[str]:
    return [f"Prompt {i}" for i in range(n)]


if __name__ == "__main__":
    llm = FakeLLM(model_name="Test-LLM", seed=1)
    prompts = prompts_generator(20)

    print("Sequential calls:")
    sequential_results = asyncio.run(sequential_calls(llm, prompts))
    print(f"time taken by sequential calls: {sequential_results[1]:.2f} seconds")

    print("\nConcurrent calls:")
    concurrent_results = asyncio.run(concurrent_calls(llm, prompts))
    print(f"time taken by concurrent calls: {concurrent_results[1]:.2f} seconds")
