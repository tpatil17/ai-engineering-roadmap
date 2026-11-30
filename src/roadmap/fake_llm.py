import random
import time
from dataclasses import dataclass


class LLMError(Exception):
    """Custom exception for LLM errors."""

    def __init__(self, message: str, status_code: int):

        super().__init__(message)
        self.status_code = status_code


@dataclass
class LLMResult:
    text: str
    input_tokens: int
    output_tokens: int
    latency_ms: float


class FakeLLM:
    def __init__(
        self,
        model_name: str = "Temp-LLM",
        latency: float = random.uniform(0.2, 1.5),
        rate_429: float = 0.0,
        rate_500: float = 0.0,
        hang_rate: float = 0.0,
        max_inflight: int | None = None,
        seed: int | None = None,    
    ):

        self.model_name = model_name if model_name else "Temp-LLM"
        self.rate_429 = rate_429 if rate_429 else 0
        self.latency = latency if latency else 0
        self.rate_500 = rate_500 if rate_500 else 0
        self.hang_rate = hang_rate if hang_rate else 0
        self.max_inflight = max_inflight if max_inflight else None
        self.seed = seed if seed else None

        # counters
        self.calls = 0
        self.in_flight = 0
        self.peak_in_flight = 0

    def precise_maybe_sleep(self, probability: float, duration: float) -> None:
        """Pause with sub-millisecond precision using perf_counter."""
        if random.random() < probability:
            target = time.perf_counter() + duration
            while time.perf_counter() < target:
                pass

    async def complete(self, prompt: str) -> LLMResult:

        start = time.perf_counter()
        self.calls += 1
        self.in_flight += 1
        self.peak_in_flight = max(self.peak_in_flight, self.in_flight)

        try:
            if self.max_inflight is not None and self.in_flight > self.max_inflight:
                raise LLMError(
                    f"Too many in-flight requests: {self.in_flight} > {self.max_inflight}",
                    status_code=429,
                )

            self.precise_maybe_sleep(self.hang_rate, 3600)

            # Simulate latency
            sleep_time = random.uniform(0, self.latency)
            duration = time.perf_counter() + sleep_time
            while time.perf_counter() < duration:
                pass

            r = random.random()

            if r < self.rate_429:
                raise LLMError("Simulated 429 error", status_code=429)
            elif r < self.rate_429 + self.rate_500:
                raise LLMError("Simulated 500 error", status_code=500)

            elapsed = time.perf_counter() - start

            return LLMResult(
                text=prompt[:20],
                input_tokens=len(prompt.split()),
                output_tokens=len(prompt[:20].split()),
                latency_ms=elapsed,
            )
        finally:
            self.in_flight -= 1
