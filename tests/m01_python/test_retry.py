import asyncio
import random
from itertools import pairwise

from m01_python.ex1_gather import prompts_generator
from m01_python.ex5_run_batch import run_batch
from roadmap.fake_llm import FakeLLM, LLMError
from roadmap.retry import call_with_retry


class Flakey:
    def __init__(self, outcomes: list[object]):

        self.calls = 0  # counter for number of calls
        self.outcomes = outcomes

    async def __call__(self):
        outcome = self.outcomes[self.calls]
        self.calls += 1
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


async def record_sleep(delay: float, sleep_times: list[float]):
    sleep_times.append(delay)
    await asyncio.sleep(delay)
    return sleep_times


async def test_succeeds_after_two_failures():

    outcomes = [LLMError(500), LLMError(429), "ok"]
    flakey = Flakey(outcomes)
    sleep_times: list[float] = []

    result = await call_with_retry(
        flakey,
        attempts=3,
        attempt_timeout=1.0,
        base=0.1,
        max_delay=0.5,
        sleep=lambda delay: record_sleep(delay, sleep_times),
        rng=random.Random(42),
    )

    assert result == "ok"
    assert flakey.calls == 3
    assert len(sleep_times) == 2
    assert all(0.1 <= delay <= 0.5 for delay in sleep_times)


async def test_non_retryable_raises_immediately():

    outcomes = [LLMError(400), "ok"]
    flakey = Flakey(outcomes)
    sleep_times: list[float] = []

    try:
        await call_with_retry(
            flakey,
            attempts=3,
            attempt_timeout=1.0,
            base=0.1,
            max_delay=0.5,
            sleep=lambda delay: record_sleep(delay, sleep_times),
            rng=random.Random(42),
        )
    except LLMError as e:
        assert e.status_code == 400
    else:
        raise AssertionError("Expected LLMError to be raised")

    assert flakey.calls == 1
    assert len(sleep_times) == 0


async def test_timeout_is_retried():

    async def timeout_fn():

        timeout_fn.ctr += 1
        if timeout_fn.ctr == 1:
            await asyncio.sleep(
                10
            )  # Simulate a long-running operation that will timeout
        else:
            return "ok"

    timeout_fn.ctr = 0
    result = await call_with_retry(
        lambda: timeout_fn(),
        attempt_timeout=0.05,
    )

    assert result == "ok"
    assert timeout_fn.ctr == 2


async def test_gives_up():

    outcomes = [
        LLMError(503),
        LLMError(503),
        LLMError(503),
        LLMError(503),
        LLMError(503),
    ]
    flakey = Flakey(outcomes)
    sleep_times: list[float] = []

    try:
        await call_with_retry(
            flakey,
            attempts=4,
            attempt_timeout=1.0,
            base=0.1,
            max_delay=0.5,
            sleep=lambda delay: record_sleep(delay, sleep_times),
            rng=random.Random(42),
        )
    except LLMError as e:
        assert e.status_code == 503
    else:
        raise AssertionError("Expected LLMError to be raised")

    assert flakey.calls == 4
    assert len(sleep_times) == 3


async def test_delays_grow_and_are_capped():

    outcomes = [LLMError(503)] * 10
    flakey = Flakey(outcomes)
    sleep_times: list[float] = []

    try:
        await call_with_retry(
            flakey,
            attempts=6,
            base=0.5,
            max_delay=2,
            sleep=lambda delay: record_sleep(delay, sleep_times),
            rng=random.Random(42),
        )
    except LLMError as e:
        assert e.status_code == 503
    else:
        raise AssertionError("Expected LLMError to be raised")

    assert all(earlier <= later for earlier, later in pairwise(sleep_times[:3]))
    for i, delay in enumerate(sleep_times):
        backoff = min(2, 0.5 * 2**i)
        assert backoff <= delay <= backoff + 0.5, f"delay {i} = {delay:.3f}"


async def test_jitter_varies():

    outcomes = [LLMError(503)] * 10
    flakey_1 = Flakey(outcomes)
    flakey_2 = Flakey(outcomes)
    sleep_times_1: list[float] = []
    sleep_times_2: list[float] = []

    try:
        await call_with_retry(
            flakey_1,
            attempts=6,
            base=0.5,
            max_delay=2,
            sleep=lambda delay: record_sleep(delay, sleep_times_1),
            rng=random.Random(1),
        )
    except LLMError as e:
        assert e.status_code == 503

    try:
        await call_with_retry(
            flakey_2,
            attempts=6,
            base=0.5,
            max_delay=2,
            sleep=lambda delay: record_sleep(delay, sleep_times_2),
            rng=random.Random(2),
        )
    except LLMError as e:
        assert e.status_code == 503

    assert sleep_times_1 != sleep_times_2


async def test_retries_reduce_failures():

    llm = FakeLLM(latency=(0.1, 0.2), rate_429=0.2, seed=1)
    prompts = prompts_generator(200)

    # Run without retries
    result_no_retry = await run_batch(
        llm, concurrency=5, per_call_timeout=10, prompts=prompts, attempts=1
    )
    failures_no_retry = len(result_no_retry.failures)

    # Reset the LLM for a fair comparison
    llm = FakeLLM(latency=(0.1, 0.2), rate_429=0.2, seed=1)

    # Run with retries
    result_with_retry = await run_batch(
        llm, concurrency=5, per_call_timeout=10, prompts=prompts, attempts=3
    )
    failures_with_retry = len(result_with_retry.failures)

    assert failures_with_retry < failures_no_retry
