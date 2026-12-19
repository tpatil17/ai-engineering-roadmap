import asyncio

from roadmap.fake_llm import LLMError, LLMResult
from roadmap.rate_limit import TokenBucket
from roadmap.retry import call_with_retry
from roadmap.store import ResultStore


async def run_resumable_job(
    llm,
    rows: list[tuple[int, str]],
    store: ResultStore,
    *,
    concurrency: int,
    timeout: float,
    attempts: int,
    bucket: TokenBucket | None = None,
) -> dict[str, int]:

    set_done_ids = store.done_ids()
    todo = [(i, prompt) for i, prompt in rows if i not in set_done_ids]
    counts = {"skipped": len(rows) - len(todo), "success": 0, "failed": 0}
    semaphore = asyncio.Semaphore(concurrency)

    async def limited_call(prompt: str) -> LLMResult:
        if bucket is not None:
            await bucket.acquire()
        return await asyncio.wait_for(llm.complete(prompt), timeout=timeout)

    async def one(row_id, prompt: str) -> None:
        async with semaphore:
            try:
                result = await call_with_retry(
                    lambda: limited_call(prompt),
                    attempts=attempts,
                    attempt_timeout=None,
                )
                store.save_success(row_id=row_id, output=result.text)
                if "success" not in counts:
                    counts["success"] = 1
                else:
                    counts["success"] += 1
            except TimeoutError:
                store.save_failed(row_id=row_id, error="timeout")
                if "failed" not in counts:
                    counts["failed"] = 0
                counts["failed"] += 1
            except LLMError as e:
                store.save_failed(row_id=row_id, error=f"http_{e.status_code}")
                if "failed" not in counts:
                    counts["failed"] = 0
                counts["failed"] += 1

            finally:
                finished = counts["success"] + counts["failed"]
                if finished % 100 == 0:
                    print(f"{finished} rows finished this run")

    async with asyncio.TaskGroup() as tg:
        for row_id, prompt in todo:
            tg.create_task(one(row_id, prompt))

    return counts


if __name__ == "__main__":
    from roadmap.fake_llm import FakeLLM

    rows = [(i, f"prompt {i}") for i in range(2000)]
    store = ResultStore("results.db")
    llm = FakeLLM(latency=(0.2, 1.5))

    counts = asyncio.run(
        run_resumable_job(llm, rows, store, concurrency=50, timeout=5.0, attempts=3)
    )
    print("this run:", counts)
    print("store totals:", store.counts())
