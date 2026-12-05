from m01_python.ex1_gather import prompts_generator
from m01_python.ex5_run_batch import run_batch
from roadmap.fake_llm import FakeLLM, LLMResult

FAST = (0.01, 0.01)


async def test_run_batch():

    prompts = prompts_generator(100)

    llm = FakeLLM(latency=FAST, rate_429=0.1, rate_500=0.05, hang_rate=0.05, seed=42)

    max_concurrency = 10

    timeout = 0.1

    results = await run_batch(
        llm, prompts, concurrency=max_concurrency, per_call_timeout=timeout
    )

    successes, failures = results.successes, results.failures
    allowed_errors = {"timeout", "http_429", "http_500"}
    assert len(successes) + len(failures) == 100
    assert all(isinstance(r, LLMResult) for r in successes.values())
    assert all(r in allowed_errors for r in failures.values())
    assert llm.peak_in_flight <= max_concurrency
    assert llm.in_flight == 0
