from fake_clock import FakeClock

from m01_python.ex6_rate_limited_batch import run_rate_limited_batch
from roadmap.fake_llm import FakeLLM
from roadmap.rate_limit import TokenBucket


async def test_job_takes_forty_minutes():

    llm = FakeLLM(latency=(0.01, 0.01))
    fc = FakeClock()
    bucket = TokenBucket(50, 10, clock=fc, sleep=fc.sleep)

    prompts = [f"Prompt {i}" for i in range(2000)]

    results = await run_rate_limited_batch(
        llm,
        prompts,
        concurrency=10,
        bucket=bucket,
        per_call_timeout=1.0,
        attempts=1,
    )

    assert len(results.successes) == 2000
    assert llm.peak_in_flight <= 10
    assert fc.now >= 2380 and fc.now <= 2400


async def test_retries_spend_tokens():

    llm = FakeLLM(latency=(0.001, 0.001), rate_429=0.1, seed=4)
    fc = FakeClock()
    bucket = TokenBucket(50, 10, clock=fc, sleep=fc.sleep)
    prompts = [f"Prompt {i}" for i in range(300)]

    await run_rate_limited_batch(
        llm,
        prompts,
        concurrency=10,
        bucket=bucket,
        per_call_timeout=1.0,
        attempts=3,
    )

    assert bucket.acquired == llm.calls
    assert llm.calls > 300
