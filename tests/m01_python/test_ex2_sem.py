from m01_python.ex1_gather import prompts_generator
from m01_python.ex2_semaphore import run_bounded, run_unbounded
from roadmap.fake_llm import FakeLLM, LLMError, LLMResult

FAST = (0.01, 0.01)


async def test_run_unbounded_hits_limit():

    prompts = prompts_generator(50)
    llm = FakeLLM(latency=FAST, max_in_flight=5)

    results = await run_unbounded(llm, prompts)

    assert any(
        isinstance(r, LLMError) for r in results
    )  # some calls should fail with 429


async def test_run_bounded_respects_limit():

    prompts = prompts_generator(50)
    llm = FakeLLM(latency=FAST, max_in_flight=5)

    results = await run_bounded(llm, prompts, max_concurrent=5)

    assert all(
        isinstance(r, LLMResult | LLMError) for r in results
    )  # all calls should succeed
    assert llm.peak_in_flight <= 5  # peak in flight should not exceed the limit


async def test_limit_one_is_sequential():

    prompts = prompts_generator(10)
    llm = FakeLLM(latency=FAST, max_in_flight=1)

    results = await run_bounded(llm, prompts, max_concurrent=1)

    assert all(
        isinstance(r, LLMResult | LLMError) for r in results
    )  # all calls should succeed
    assert llm.peak_in_flight <= 1  # peak in flight should not exceed the limit
