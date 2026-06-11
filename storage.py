"""
storage.py — SQLite persistence for meditation sessions.

Creates a local database file (sessions.db) in the project directory.
Handles saving SessionResults and querying historical data for trend charts.
"""

import json
import sqlite3
from datetime import datetime
from pathlib import Path

from analyzer import MetricScore, SessionResult
from scores import METRIC_KEYS

DB_PATH = Path(__file__).parent / "sessions.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create tables if they don't exist yet."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp   TEXT    NOT NULL,
                journal     TEXT    NOT NULL,
                duration    INTEGER,
                summary     TEXT,
                avg_score   REAL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS scores (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id  INTEGER NOT NULL REFERENCES sessions(id),
                metric_key  TEXT    NOT NULL,
                score       INTEGER NOT NULL,
                rationale   TEXT,
                observation TEXT
            )
        """)
        conn.commit()


def save_session(result: SessionResult) -> int:
    """
    Persist a SessionResult to the database.

    Returns the assigned session ID.
    """
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO sessions (timestamp, journal, duration, summary, avg_score)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                result.timestamp.isoformat(),
                result.journal_text,
                result.duration_minutes,
                result.overall_summary,
                round(result.average_score(), 2),
            ),
        )
        session_id = cursor.lastrowid

        for key, metric in result.scores.items():
            conn.execute(
                """
                INSERT INTO scores (session_id, metric_key, score, rationale, observation)
                VALUES (?, ?, ?, ?, ?)
                """,
                (session_id, key, metric.score, metric.rationale, metric.observation),
            )

        conn.commit()

    return session_id


def load_session(session_id: int) -> SessionResult | None:
    """Load a single session by ID."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM sessions WHERE id = ?", (session_id,)
        ).fetchone()

        if not row:
            return None

        score_rows = conn.execute(
            "SELECT * FROM scores WHERE session_id = ?", (session_id,)
        ).fetchall()

    return _build_result(row, score_rows)


def load_all_sessions() -> list[SessionResult]:
    """Load all sessions ordered by timestamp ascending."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM sessions ORDER BY timestamp ASC"
        ).fetchall()

        results = []
        for row in rows:
            score_rows = conn.execute(
                "SELECT * FROM scores WHERE session_id = ?", (row["id"],)
            ).fetchall()
            results.append(_build_result(row, score_rows))

    return results


def load_trend_data() -> dict:
    """
    Return per-metric score trends across all sessions — used for charting.

    Returns a dict structured as:
    {
        "timestamps": [...],
        "dmn_suppression": [...],
        "attentional_stability": [...],
        "interoceptive_awareness": [...],
        "equanimity": [...],
        "average": [...],
    }
    """
    with get_connection() as conn:
        sessions = conn.execute(
            "SELECT * FROM sessions ORDER BY timestamp ASC"
        ).fetchall()

        trend: dict[str, list] = {key: [] for key in METRIC_KEYS}
        trend["timestamps"] = []
        trend["average"] = []

        for s in sessions:
            trend["timestamps"].append(s["timestamp"][:10])  # YYYY-MM-DD
            trend["average"].append(s["avg_score"])

            score_rows = conn.execute(
                "SELECT metric_key, score FROM scores WHERE session_id = ?", (s["id"],)
            ).fetchall()

            scores_map = {r["metric_key"]: r["score"] for r in score_rows}
            for key in METRIC_KEYS:
                trend[key].append(scores_map.get(key, 0))

    return trend


def session_count() -> int:
    with get_connection() as conn:
        return conn.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]


def _build_result(row: sqlite3.Row, score_rows: list[sqlite3.Row]) -> SessionResult:
    scores = {
        r["metric_key"]: MetricScore(
            key=r["metric_key"],
            score=r["score"],
            rationale=r["rationale"],
            observation=r["observation"],
        )
        for r in score_rows
    }
    return SessionResult(
        session_id=str(row["id"]),
        timestamp=datetime.fromisoformat(row["timestamp"]),
        journal_text=row["journal"],
        scores=scores,
        overall_summary=row["summary"] or "",
        duration_minutes=row["duration"],
    )


# Initialize DB on import
init_db()