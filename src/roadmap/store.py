import sqlite3
import time


class ResultStore:
    def __init__(self, file_path: str):
        self.conn = sqlite3.connect(file_path)
        self.cur = self.conn.cursor()
        self.table = self.cur.execute("""
            CREATE TABLE IF NOT EXISTS results (
            row_id INTEGER PRIMARY KEY,
            status TEXT NOT NULL CHECK (status IN ('ok', 'failed')),
            output TEXT,
            error TEXT,
            attempts INTEGER NOT NULL DEFAULT 1,
            updated_at REAL NOT NULL
            ); """)

    def done_ids(self) -> set[int]:
        self.cur.execute("SELECT row_id FROM results WHERE status = 'ok'")
        return set([row[0] for row in self.cur.fetchall()])

    def save_success(self, row_id: int, output: str) -> None:
        now = time.time()
        self.conn.execute(
            """INSERT INTO results (row_id, status, output, updated_at)
            VALUES (?, 'ok', ?, ?)
            ON CONFLICT(row_id) DO UPDATE SET
                status = 'ok', output = excluded.output,
                  updated_at = excluded.updated_at""",
            (row_id, output, now),
        )
        self.conn.commit()
        return

    def save_failed(self, row_id: int, error: str) -> None:
        self.cur.execute(
            """INSERT INTO results (row_id, status, error, updated_at) 
            VALUES (?, 'failed',? , ?) 
            ON CONFLICT(row_id) DO UPDATE SET status='failed', error=error, 
            attempts=attempts+1, updated_at=excluded.updated_at""",
            (row_id, error, time.time()),
        )
        self.conn.commit()
        return

    def counts(self) -> dict[str, int]:

        self.cur.execute("""SELECT status, COUNT(*)
                          FROM results GROUP BY status""")
        counts = {row[0]: row[1] for row in self.cur.fetchall()}

        return counts
