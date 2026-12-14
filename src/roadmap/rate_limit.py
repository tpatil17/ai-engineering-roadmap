import asyncio
import time
from collections.abc import Awaitable, Callable


class TokenBucket:
    def __init__(
        self,
        rate_per_minute: float,
        capacity: int,
        *,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ) -> None:
        if rate_per_minute <= 0 or capacity < 1:
            raise ValueError("rate_per_minute must be > 0 and capacity >= 1")
        self.rate_per_s = rate_per_minute / 60
        self.capacity = capacity
        self.tokens = float(capacity)
        self.clock = clock
        self.sleep = sleep
        self.last = clock()
        self.lock = asyncio.Lock()
        self.acquired = 0

    def _refill(self) -> None:

        current_time = self.clock
        elapsed = current_time() - self.last
        add_tokens = elapsed * self.rate_per_s

        if self.tokens < self.capacity:
            self.tokens = min(self.capacity, self.tokens + add_tokens)
            self.last = current_time()
        else:
            self.last = current_time()

    async def acquire(self) -> None:

        await self.lock.acquire()
        try:
            self._refill()
            if self.tokens < 1:
                await self.sleep((1 - self.tokens) / self.rate_per_s)
                self._refill()

            self.tokens -= 1
            self.acquired += 1
        finally:
            self.lock.release()
