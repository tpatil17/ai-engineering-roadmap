import asyncio
import random
from collections.abc import Awaitable, Callable
from typing import TypeVar

from roadmap.fake_llm import LLMError

T = TypeVar("T")

RETRYABLE_STATUS = {429, 500, 502, 503, 504}


async def call_with_retry(
    fn: Callable[[], Awaitable[T]],
    *,
    attempts: int = 4,
    timeout: float = 10.0,
    base: float = 0.5,
    max_delay: float = 8.0,
    sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    rng: random.Random | None = None,
) -> T:
    
    if rng is None:
        rng = random.Random()
    
    for att in range(attempts):

        try:

            return await asyncio.wait_for(fn(), timeout=timeout)
        
        except asyncio.TimeoutError:
            if att == attempts-1:
                raise
        except LLMError as e:
            if e.status_code not in RETRYABLE_STATUS or att == attempts-1:
                raise
        
        delay =min( max_delay, base * 2**att) + rng.uniform(0, base)
        await sleep(delay)
    