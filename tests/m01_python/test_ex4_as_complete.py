from itertools import pairwise

from m01_python.ex1_gather import prompts_generator
from m01_python.ex4_as_completed import results_in_finish_order
from roadmap.fake_llm import FakeLLM


async def test_finish_order():

    prompts = prompts_generator(10)
    llm = FakeLLM(latency=(0.01, 0.2), seed=5)

    results = await results_in_finish_order(llm, prompts)

    assert len(results) == 10  # all prompts should have results
    assert all(
        prev[0] <= cur[0] for prev, cur in pairwise(results)
    )  # results should be in finish order
