import asyncio
import random
import time
from dataclasses import dataclass


class LLMError(Exception):
    """An error from the (fake) LLM provider, carrying its HTTP status code."""

    def __init__(self, status_code: int, message: str = ""):
        super().__init__(f"{status_code}: {message}" if message else str(status_code))
        self.status_code = status_code


@dataclass
class LLMResult:
    text: str
    input_tokens: int
    output_tokens: int
    latency_ms: int


class FakeLLM:
    """A fake LLM with controllable latency, failures and a concurrency cap."""

    def __init__(
        self,
        model_name: str = "Temp-LLM",
        latency: tuple[float, float] = (0.2, 1.5),
        rate_429: float = 0.0,
        rate_500: float = 0.0,
        hang_rate: float = 0.0,
        max_in_flight: int | None = None,
        seed: int | None = None,
    ):
        self.model_name = model_name
        self.latency = latency
        self.rate_429 = rate_429
        self.rate_500 = rate_500
        self.hang_rate = hang_rate
        self.max_in_flight = max_in_flight
        self.seed = seed
        self.rng = random.Random(seed)

        # counters
        self.calls = 0
        self.in_flight = 0
        self.peak_in_flight = 0

    async def _maybe_hang(self, probability: float, duration: float = 3600) -> None:
        """With the given probability, sleep long enough to look like a hung call."""
        if self.rng.random() < probability:
            await asyncio.sleep(duration)

    async def complete(self, prompt: str) -> LLMResult:
        start = time.perf_counter()
        self.calls += 1
        self.in_flight += 1
        self.peak_in_flight = max(self.peak_in_flight, self.in_flight)

        try:
            if self.max_in_flight is not None and self.in_flight > self.max_in_flight:
                raise LLMError(
                    429,
                    f"too many in-flight requests: "
                    f"{self.in_flight} > {self.max_in_flight}",
                )

            await self._maybe_hang(self.hang_rate)

            # Simulate latency
            await asyncio.sleep(self.rng.uniform(*self.latency))

            r = self.rng.random()
            if r < self.rate_429:
                raise LLMError(429, "simulated rate limit")
            if r < self.rate_429 + self.rate_500:
                raise LLMError(500, "simulated server error")

            words = prompt.split()
            text = " ".join(words[:20])
            return LLMResult(
                text=text,
                input_tokens=len(words),
                output_tokens=len(text.split()),
                latency_ms=int((time.perf_counter() - start) * 1000),
            )
        finally:
            self.in_flight -= 1
