import pytest

from m01_python.ex7_resumable_job import run_resumable_job
from roadmap.fake_llm import FakeLLM
from roadmap.store import ResultStore


@pytest.fixture
def store(tmp_path):
    return ResultStore(tmp_path / "results.db")


class CrashingLLM:
    def __init__(self, inner, crash_on_call: int):
        self.inner = inner
        self.crash_on_call = crash_on_call
        self.calls = 0

    async def complete(self, prompt: str):
        self.calls += 1
        if self.calls == self.crash_on_call:
            raise RuntimeError("simulated crash")
        return await self.inner.complete(prompt)


async def test_store_roundtrip(store):

    store.save_success(row_id=1, output="result1")
    store.save_failed(row_id=2, error="error2")
    store.save_success(row_id=3, output="result3")
    store.save_success(row_id=4, output="result4")

    assert len(store.done_ids()) == 3
    assert store.counts()["ok"] == 3
    assert store.counts()["failed"] == 1


async def test_store_survives_reopen(tmp_path):

    store_dup = ResultStore(tmp_path / "results.db")

    store_dup.save_success(row_id=1, output="result1")
    store_dup.save_failed(row_id=2, error="error2")
    store_dup.save_success(row_id=3, output="result3")
    store_dup.save_success(row_id=4, output="result4")

    reopend_store = ResultStore(tmp_path / "results.db")

    assert len(reopend_store.done_ids()) == len(store_dup.done_ids())


async def test_save_is_idempotent(store):

    store.save_success(row_id=1, output="result1")
    store.save_success(row_id=1, output="result1")
    store.save_failed(row_id=2, error="error2")
    store.save_failed(row_id=2, error="error2")

    assert len(store.done_ids()) == 1
    assert store.counts()["ok"] == 1
    assert store.counts()["failed"] == 1


async def test_failure_attempts_counted(store):

    store.save_failed(row_id=1, error="error1")
    store.save_failed(row_id=1, error="error2")
    store.save_failed(row_id=1, error="error3")

    attempts = store.cur.execute(
        "SELECT attempts FROM results WHERE row_id = 1"
    ).fetchone()[0]

    assert attempts == 3


async def test_crash_and_resume(tmp_path):
    db = tmp_path / "results.db"
    rows = [(i, f"prompt {i}") for i in range(2000)]

    crashing = CrashingLLM(FakeLLM(latency=(0.001, 0.001)), crash_on_call=1200)
    with pytest.raises(ExceptionGroup) as exc_info:
        await run_resumable_job(
            crashing,
            rows,
            ResultStore(db),
            concurrency=10,
            timeout=1,
            attempts=1,
        )
    assert exc_info.group_contains(RuntimeError, match="simulated crash")

    done_after_crash = len(ResultStore(db).done_ids())
    assert done_after_crash >= 1150

    healthy = FakeLLM(latency=(0.001, 0.001))
    counts = await run_resumable_job(
        healthy,
        rows,
        ResultStore(db),
        concurrency=10,
        timeout=1,
        attempts=1,
    )
    assert counts["skipped"] == done_after_crash
    assert healthy.calls == 2000 - done_after_crash
    assert ResultStore(db).counts() == {"ok": 2000}


async def test_failed_rows_retried(store):

    rows = [(i, f"prompt {i}") for i in range(50)]

    llm = FakeLLM(latency=(0.001, 0.001), rate_500=1.0)
    counts = await run_resumable_job(
        llm,
        rows,
        store,
        concurrency=10,
        timeout=1,
        attempts=1,
    )

    llm2 = FakeLLM(latency=(0.001, 0.001))
    counts2 = await run_resumable_job(
        llm2,
        rows,
        store,
        concurrency=10,
        timeout=1,
        attempts=1,
    )

    assert counts["failed"] == 50
    assert counts2["success"] == 50
