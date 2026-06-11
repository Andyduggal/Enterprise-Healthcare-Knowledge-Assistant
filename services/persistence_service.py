"""SQLite persistence for assistant runs, feedback, review queue, and metrics."""

import json
import sqlite3
from typing import Dict, List, Optional


class PersistenceService:
    """Persist assistant activity for audit, feedback, and supervisor views."""

    def __init__(self, db_path: str = "csr_assistant.db"):
        self.db_path = db_path
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        """Initialize SQLite database schema."""
        with self._connect() as conn:
            cursor = conn.cursor()

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS assistant_runs (
                    run_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    member_id TEXT,
                    question TEXT,
                    intent TEXT,
                    response_json TEXT,
                    human_review_needed BOOLEAN,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS feedback (
                    feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id INTEGER,
                    was_helpful BOOLEAN,
                    feedback_text TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(run_id) REFERENCES assistant_runs(run_id)
                )
                """
            )

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS human_review_queue (
                    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id INTEGER,
                    member_id TEXT,
                    question TEXT,
                    intent TEXT,
                    reason TEXT,
                    status TEXT DEFAULT 'pending',
                    reviewed_by TEXT,
                    review_notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    reviewed_at TIMESTAMP,
                    FOREIGN KEY(run_id) REFERENCES assistant_runs(run_id)
                )
                """
            )

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS observability_metrics (
                    metric_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    metric_name TEXT,
                    metric_value REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

    def save_assistant_run(
        self,
        member_id: Optional[str],
        question: str,
        intent: str,
        response: Dict,
        human_review_needed: bool = False,
    ) -> int:
        """Save an assistant run and return its run id."""
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO assistant_runs
                    (member_id, question, intent, response_json, human_review_needed)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    member_id,
                    question,
                    intent,
                    json.dumps(response),
                    int(human_review_needed),
                ),
            )
            return int(cursor.lastrowid)

    def save_feedback(
        self, run_id: int, was_helpful: bool, feedback_text: str = ""
    ) -> None:
        """Save CSR feedback on a response."""
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO feedback (run_id, was_helpful, feedback_text)
                VALUES (?, ?, ?)
                """,
                (run_id, int(was_helpful), feedback_text.strip()),
            )

    def add_to_human_review_queue(
        self,
        run_id: int,
        member_id: Optional[str],
        question: str,
        intent: str,
        reason: str,
    ) -> None:
        """Add a case to the supervisor human review queue."""
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO human_review_queue
                    (run_id, member_id, question, intent, reason)
                VALUES (?, ?, ?, ?, ?)
                """,
                (run_id, member_id, question, intent, reason),
            )

    def get_human_review_queue(self, status: str = "pending") -> List[Dict]:
        """Get human review cases as dictionaries."""
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT
                    review_id,
                    run_id,
                    member_id,
                    question,
                    intent,
                    reason,
                    status,
                    reviewed_by,
                    review_notes,
                    created_at,
                    reviewed_at
                FROM human_review_queue
                WHERE status = ?
                ORDER BY created_at DESC
                """,
                (status,),
            ).fetchall()

        return [dict(row) for row in rows]

    def resolve_review_case(
        self,
        review_id: int,
        reviewed_by: str = "Supervisor",
        review_notes: str = "",
    ) -> None:
        """Mark a human review case as resolved."""
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE human_review_queue
                SET status = 'resolved',
                    reviewed_by = ?,
                    review_notes = ?,
                    reviewed_at = CURRENT_TIMESTAMP
                WHERE review_id = ?
                """,
                (reviewed_by.strip() or "Supervisor", review_notes.strip(), review_id),
            )

    def get_recent_runs(
        self, member_id: Optional[str] = None, limit: int = 20
    ) -> List[Dict]:
        """Return recent assistant runs, optionally filtered by member."""
        params: List[object] = []
        where = ""
        if member_id:
            where = "WHERE member_id = ?"
            params.append(member_id)

        params.append(limit)
        with self._connect() as conn:
            rows = conn.execute(
                f"""
                SELECT
                    run_id,
                    member_id,
                    question,
                    intent,
                    response_json,
                    human_review_needed,
                    created_at
                FROM assistant_runs
                {where}
                ORDER BY created_at DESC
                LIMIT ?
                """,
                params,
            ).fetchall()

        runs = []
        for row in rows:
            item = dict(row)
            try:
                item["response"] = json.loads(item.pop("response_json") or "{}")
            except json.JSONDecodeError:
                item["response"] = {}
            item["human_review_needed"] = bool(item["human_review_needed"])
            runs.append(item)
        return runs

    def get_observability_summary(self) -> Dict:
        """Return metrics for supervisor dashboard."""
        with self._connect() as conn:
            total_runs = conn.execute(
                "SELECT COUNT(*) FROM assistant_runs"
            ).fetchone()[0]
            review_count = conn.execute(
                """
                SELECT COUNT(*)
                FROM assistant_runs
                WHERE human_review_needed = 1
                """
            ).fetchone()[0]
            open_reviews = conn.execute(
                """
                SELECT COUNT(*)
                FROM human_review_queue
                WHERE status = 'pending'
                """
            ).fetchone()[0]
            feedback_total = conn.execute(
                "SELECT COUNT(*) FROM feedback"
            ).fetchone()[0]
            helpful_total = conn.execute(
                """
                SELECT COUNT(*)
                FROM feedback
                WHERE was_helpful = 1
                """
            ).fetchone()[0]
            by_intent_rows = conn.execute(
                """
                SELECT intent, COUNT(*) AS count
                FROM assistant_runs
                GROUP BY intent
                ORDER BY count DESC
                """
            ).fetchall()
            recent_failures = conn.execute(
                """
                SELECT run_id, member_id, question, intent, created_at
                FROM assistant_runs
                WHERE human_review_needed = 1
                ORDER BY created_at DESC
                LIMIT 5
                """
            ).fetchall()

        review_rate = (review_count / total_runs) if total_runs else 0.0
        helpful_rate = (helpful_total / feedback_total) if feedback_total else 0.0

        return {
            "total_runs": total_runs,
            "human_review_count": review_count,
            "human_review_rate": review_rate,
            "open_reviews": open_reviews,
            "feedback_total": feedback_total,
            "helpful_rate": helpful_rate,
            "runs_by_intent": [dict(row) for row in by_intent_rows],
            "recent_review_runs": [dict(row) for row in recent_failures],
        }

    def record_metric(self, metric_name: str, metric_value: float) -> None:
        """Record an observability metric."""
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO observability_metrics (metric_name, metric_value)
                VALUES (?, ?)
                """,
                (metric_name, metric_value),
            )
