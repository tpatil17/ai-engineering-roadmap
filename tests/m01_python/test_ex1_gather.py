import time

from m01_python.ex1_gather import prompts_generator, run_concurrent, run_sequential
from roadmap.fake_llm import FakeLLM

LATENCY = (0.05, 0.05)


async def test_order_is_preserved():
    prompts = prompts_generator(10)

    results = await run_concurrent(FakeLLM(latency=(0.01, 0.2), seed=3), prompts)

    assert [r.text for r in results] == prompts


async def test_concurrent_is_faster():
    prompts = prompts_generator(10)

    start = time.perf_counter()
    await run_sequential(FakeLLM(latency=LATENCY), prompts)
    sequential_s = time.perf_counter() - start

    start = time.perf_counter()
    await run_concurrent(FakeLLM(latency=LATENCY), prompts)
    concurrent_s = time.perf_counter() - start

    assert sequential_s >= 0.45
    assert concurrent_s < 0.2


async def test_peak_in_flight():
    prompts = prompts_generator(10)
    llm_seq = FakeLLM(latency=LATENCY)
    llm_conc = FakeLLM(latency=LATENCY)

    await run_sequential(llm_seq, prompts)
    await run_concurrent(llm_conc, prompts)

    assert llm_seq.peak_in_flight == 1
    assert llm_conc.peak_in_flight == 10
