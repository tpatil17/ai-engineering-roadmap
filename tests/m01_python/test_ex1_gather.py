import pytest

from m01_python.ex1_gather import concurrent_calls, prompts_generator, sequential_calls
from src.roadmap.fake_llm import FakeLLM


@pytest.mark.asyncio
async def test_order_is_preserved():
    latency = 0.05
    prompts = prompts_generator(10)

    res = await concurrent_calls(llm=FakeLLM(latency=latency), prompts=prompts)
    results = res[0]

    for i in range(len(prompts)):
        assert results[i].text == prompts[i]


@pytest.mark.asyncio
async def test_concurrent_is_faster():
    latency = 0.05
    prompts = prompts_generator(10)

    res_sequential = await sequential_calls(
        llm=FakeLLM(latency=latency), prompts=prompts
    )
    res_concurrent = await concurrent_calls(
        llm=FakeLLM(latency=latency), prompts=prompts
    )
    assert res_concurrent[1] < res_sequential[1]


@pytest.mark.asyncio
async def test_peak_in_flight():
    latency = 0.05
    llm_seq = FakeLLM(latency=latency)
    llm_conc = FakeLLM(latency=latency)

    prompts = prompts_generator(10)

    await sequential_calls(llm=llm_seq, prompts=prompts)
    assert llm_seq.peak_in_flight == 1

    await concurrent_calls(llm=llm_conc, prompts=prompts)

    assert llm_conc.peak_in_flight == 10
