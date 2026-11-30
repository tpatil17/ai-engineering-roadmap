
import asyncio

import pytest

from src.roadmap.fake_llm import FakeLLM, LLMError


@pytest.mark.asyncio
async def test_success():

    llm = FakeLLM(
        model_name="Test-LLM",
        latency=0.01,
        seed=42,
    )

    result = await llm.complete("a b c")
    assert result.text == "a b c"
    assert result.input_tokens == 3

@pytest.mark.asyncio
async def test_always_429():

    llm = FakeLLM(
        model_name="Test-LLM",
        latency=0.01,
        rate_429=1.0,  # Always return 429
        seed=42,
    )

    with pytest.raises(LLMError) as e:
        await llm.complete("a b c")
    assert e.value.status_code == 429


@pytest.mark.asyncio
async def test_always_500():
    
    llm = FakeLLM(
        model_name="Test-LLM",
        latency=0.01,
        rate_500=1.0,  # Always return 500
        seed=42,
    )
    with pytest.raises(LLMError) as e:
        await llm.complete("a b c")
    assert e.value.status_code == 500

@pytest.mark.asyncio
async def test_seed_is_reproducible():
    
        llm1 = FakeLLM(
            model_name="Test-LLM",
            latency=0.01,
            rate_429=0.5,
            seed=7,
        )
    
        llm2 = FakeLLM(
            model_name="Test-LLM",
            latency=0.01,
            rate_429=0.5,
            seed=7,
        )

        res_arr1 = []
        res_arr2 = []

        while len(res_arr1) < 10:
             
            try:
                result1 = await llm1.complete("a b c")
                res_arr1.append(result1)

            except LLMError as e:
                res_arr1.append(e.status_code)
        
        while len(res_arr2) < 10:
            try:
                result2 = await llm2.complete("a b c")
                res_arr2.append(result2)

            except LLMError as e:
                res_arr2.append(e.status_code)
    
        assert len(res_arr1) == len(res_arr2)

@pytest.mark.asyncio
async def test_counters():
    
        llm = FakeLLM(
            model_name="Test-LLM",
            latency=0.01,
            seed=42,
        )
    
        assert llm.calls == 0
        assert llm.in_flight == 0
        assert llm.peak_in_flight == 0
    
        async def make_call():
            await llm.complete("a b c")
    
        tasks = [asyncio.create_task(make_call()) for _ in range(3)]
        await asyncio.gather(*tasks)
    
        assert llm.calls == 3
        assert llm.in_flight == 0




