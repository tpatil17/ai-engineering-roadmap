import asyncio

from m01_python.ex1_gather import prompts_generator
from m01_python.ex3_timeouts import call_with_timeout, run_with_timeouts
from roadmap.fake_llm import FakeLLM

FAST = (0.01, 0.01)


async def test_hung_call_times_out():

    llm = FakeLLM(latency=FAST, hang_rate=1.0)
    prompt = "test prompt"
    timeout = 0.1

    result = await call_with_timeout(llm, prompt, timeout)

    assert isinstance(result, asyncio.TimeoutError)
    assert llm.in_flight == 0


async def test_mixed_batch():

    llm = FakeLLM(latency=FAST, hang_rate=0.3, seed=3)

    timeout = 0.1

    prompts = prompts_generator(30)

    results, timeout_count = await run_with_timeouts(llm, prompts, timeout)

    assert len(results) == 30
    assert timeout_count > 0
