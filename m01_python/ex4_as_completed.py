import asyncio

from m01_python.ex1_gather import prompts_generator
from roadmap.fake_llm import FakeLLM


async def results_in_finish_order(llm, prompts: list[str]) -> list[tuple[float, str]]:

    tasks = [asyncio.create_task(llm.complete(prompt)) for prompt in prompts]

    results = []

    for future in asyncio.as_completed(tasks):
        result = await future
        results.append((result.latency_ms, result.text))

    return results


if __name__ == "__main__":
    prompts = prompts_generator(10)
    llm = FakeLLM(seed=1)
    results = asyncio.run(results_in_finish_order(llm, prompts))
    print(results)
