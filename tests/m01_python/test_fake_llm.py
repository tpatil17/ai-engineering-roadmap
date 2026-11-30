import asyncio

import pytest

from roadmap.fake_llm import FakeLLM, LLMError

FAST = (0.01, 0.01)


async def test_success():
    llm = FakeLLM(latency=FAST, seed=42)

    result = await llm.complete("a b c")

    assert result.text == "a b c"
    assert result.input_tokens == 3


async def test_text_is_first_20_words():
    llm = FakeLLM(latency=FAST)
    prompt = " ".join(f"word{i}" for i in range(30))

    result = await llm.complete(prompt)

    assert result.text.split() == prompt.split()[:20]
    assert result.output_tokens == 20


async def test_always_429():
    llm = FakeLLM(latency=FAST, rate_429=1.0, seed=42)

    with pytest.raises(LLMError) as e:
        await llm.complete("a b c")

    assert e.value.status_code == 429


async def test_always_500():
    llm = FakeLLM(latency=FAST, rate_500=1.0, seed=42)

    with pytest.raises(LLMError) as e:
        await llm.complete("a b c")

    assert e.value.status_code == 500


async def _outcomes(llm: FakeLLM, n: int) -> list[str]:
    outcomes = []
    for _ in range(n):
        try:
            await llm.complete("a b c")
            outcomes.append("ok")
        except LLMError as e:
            outcomes.append(str(e.status_code))
    return outcomes


async def test_seed_is_reproducible():
    run_a = await _outcomes(FakeLLM(latency=FAST, rate_429=0.5, seed=7), 10)
    run_b = await _outcomes(FakeLLM(latency=FAST, rate_429=0.5, seed=7), 10)

    assert run_a == run_b
    assert "ok" in run_a and "429" in run_a  # the seed really mixes outcomes


async def test_counters():
    llm = FakeLLM(latency=FAST, seed=42)
    assert (llm.calls, llm.in_flight, llm.peak_in_flight) == (0, 0, 0)

    await asyncio.gather(*(llm.complete("a b c") for _ in range(3)))

    assert llm.calls == 3
    assert llm.in_flight == 0


async def test_max_in_flight():
    llm = FakeLLM(latency=FAST, max_in_flight=2)

    results = await asyncio.gather(
        *(llm.complete("a b c") for _ in range(5)), return_exceptions=True
    )

    errors = [r for r in results if isinstance(r, LLMError)]
    assert len(errors) == 3
    assert all(e.status_code == 429 for e in errors)
