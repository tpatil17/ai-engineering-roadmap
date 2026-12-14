import asyncio

import pytest
from fake_clock import FakeClock

from roadmap.rate_limit import TokenBucket


async def test_starts_full():
    fc = FakeClock()
    bucket = TokenBucket(60, 5, clock=fc, sleep=fc.sleep)
    for _ in range(5):
        await bucket.acquire()
    assert fc.now == 0
    assert bucket.acquired == 5


async def test_waits_when_empty():

    fc = FakeClock()
    bucket = TokenBucket(60, 5, clock=fc, sleep=fc.sleep)

    tasks = [asyncio.create_task(bucket.acquire()) for _ in range(6)]
    await asyncio.gather(*tasks)
    assert fc.now == pytest.approx(1.0, abs=0.01)


async def test_long_run_rate():

    fc = FakeClock()
    bucket = TokenBucket(50, 10, clock=fc, sleep=fc.sleep)
    tasks = [asyncio.create_task(bucket.acquire()) for _ in range(2000)]
    await asyncio.gather(*tasks)

    assert 2380 <= fc.now <= 2400


async def test_burst_limited_with_margin():

    fc = FakeClock()
    bucket = TokenBucket(48, 1, clock=fc, sleep=fc.sleep)

    time_track = []

    async def acquire_and_track():
        await bucket.acquire()
        time_track.append(fc.now)

    tasks = [asyncio.create_task(acquire_and_track()) for _ in range(500)]

    await asyncio.gather(*tasks)

    def max_in_window(times, window):
        max_count = 0
        for i in range(len(times)):
            count = sum(1 for t in times if t >= times[i] and t < times[i] + window)
            max_count = max(max_count, count)
        return max_count

    assert max_in_window(time_track, 60) <= 50


async def test_concurrent_acquires():

    fc = FakeClock()
    bucket = TokenBucket(60, 5, clock=fc, sleep=fc.sleep)

    tasks = [asyncio.create_task(bucket.acquire()) for _ in range(20)]
    await asyncio.gather(*tasks)

    assert bucket.acquired == 20
    assert fc.now == pytest.approx(15.0, abs=0.1)
