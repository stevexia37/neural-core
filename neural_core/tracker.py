"""CommitmentTracker — time-bound commitment tracking for AI agents."""
import sqlite3
import uuid
from datetime import datetime
from .config import NEURAL_CORE_DB_PATH


class CommitmentTracker:
    """Track time-bound commitments via SQLite.

    Solves the "time blindness" problem in AI agents — every commitment
    with a deadline must be recorded and periodically checked.

    Usage:
        tracker = CommitmentTracker()
        cid = tracker.pledge("agent-1", "user-1", "Deploy v1.0", deadline_ts)
        due = tracker.check_due_tasks("agent-1")  # Cron calls this every 30m
        tracker.fulfill(cid)  # Mark as done
    """

    def __init__(self, db_path=NEURAL_CORE_DB_PATH):
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._init_db()

    def _init_db(self):
        c = self.conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS commitments (
                id TEXT PRIMARY KEY,
                agent_id TEXT NOT NULL,
                user_id TEXT NOT NULL,
                description TEXT NOT NULL,
                deadline_ts REAL NOT NULL,
                status TEXT DEFAULT 'pending',
                created_at REAL NOT NULL,
                metadata TEXT DEFAULT '{}'
            )
        """)
        c.execute("""
            CREATE INDEX IF NOT EXISTS idx_deadline
            ON commitments (deadline_ts, status)
        """)
        self.conn.commit()

    def pledge(self, agent_id: str, user_id: str, description: str,
               deadline_ts: float, c_id: str = None) -> str:
        """Create a new commitment."""
        c_id = c_id or str(uuid.uuid4())
        c = self.conn.cursor()
        c.execute(
            """INSERT OR REPLACE INTO commitments
               (id, agent_id, user_id, description, deadline_ts, status, created_at)
               VALUES (?, ?, ?, ?, ?, 'pending', ?)""",
            (c_id, agent_id, user_id, description, deadline_ts,
             datetime.now().timestamp())
        )
        self.conn.commit()
        return c_id

    def fulfill(self, c_id: str):
        """Mark a commitment as completed."""
        c = self.conn.cursor()
        c.execute("UPDATE commitments SET status = 'completed' WHERE id = ?",
                  (c_id,))
        self.conn.commit()

    def check_due_tasks(self, agent_id: str, now_ts: float = None) -> list:
        """Find tasks that are due or overdue.

        Called by Cron every 30 minutes to detect overdue commitments.
        Includes a 15-minute warning buffer before deadline.
        """
        if now_ts is None:
            now_ts = datetime.now().timestamp()
        c = self.conn.cursor()
        cutoff_ts = now_ts - 900  # 15-min buffer
        c.execute("""
            SELECT id, description, deadline_ts, status
            FROM commitments
            WHERE agent_id = ? AND status = 'pending' AND deadline_ts <= ?
            ORDER BY deadline_ts ASC
        """, (agent_id, cutoff_ts))
        return [dict(r) for r in c.fetchall()]

    def get_summary(self, agent_id: str) -> dict:
        """Get commitment counts by status."""
        c = self.conn.cursor()
        c.execute(
            """SELECT status, COUNT(*) FROM commitments
               WHERE agent_id = ? GROUP BY status"""
        )
        return dict(c.fetchall())
