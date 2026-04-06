"""
Database setup and initialization for SOC 2 Copilot.

Uses SQLite via the built-in sqlite3 module. Creates three tables:
  - controls   : pre-seeded SOC 2 Trust Service Criteria controls
  - evidence   : evidence items linked to controls
  - tasks      : task assignments linking controls to team members

The database file path is read from the DATABASE_URL environment variable
(expected format: sqlite:///./path/to/file.db).  If not set, defaults to
./soc2_copilot.db in the current working directory.
"""

import os
import sqlite3
from typing import Optional

from dotenv import load_dotenv

from controls_seed import SOC2_CONTROLS

load_dotenv()

_RAW_URL: str = os.getenv("DATABASE_URL", "sqlite:///./soc2_copilot.db")


def _db_path() -> str:
    """Extract the filesystem path from a sqlite:/// URL."""
    if _RAW_URL.startswith("sqlite:///"):
        path = _RAW_URL[len("sqlite:///"):]
        # Normalise "./foo" -> "foo" so os.path.abspath works correctly
        return os.path.abspath(path.lstrip("./") if path.startswith("./") else path)
    return os.path.abspath(_RAW_URL)


DB_PATH: str = _db_path()

# ---------------------------------------------------------------------------
# Connection helpers
# ---------------------------------------------------------------------------

def get_connection() -> sqlite3.Connection:
    """Return a new SQLite connection with row_factory set for dict-like access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


# ---------------------------------------------------------------------------
# Schema creation
# ---------------------------------------------------------------------------

_DDL = """
CREATE TABLE IF NOT EXISTS controls (
    id              TEXT PRIMARY KEY,
    name            TEXT NOT NULL,
    description     TEXT NOT NULL,
    category        TEXT NOT NULL,
    requirement     TEXT NOT NULL,
    status          TEXT NOT NULL DEFAULT 'not_started',
    created_at      TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at      TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS evidence (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    control_id      TEXT NOT NULL REFERENCES controls(id) ON DELETE CASCADE,
    evidence_type   TEXT NOT NULL,
    description     TEXT NOT NULL,
    url             TEXT,
    collected_by    TEXT NOT NULL,
    collected_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS tasks (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    control_id      TEXT NOT NULL REFERENCES controls(id) ON DELETE CASCADE,
    assigned_to     TEXT NOT NULL,
    due_date        TEXT NOT NULL,
    notes           TEXT,
    status          TEXT NOT NULL DEFAULT 'open',
    created_at      TEXT NOT NULL DEFAULT (datetime('now'))
);
"""

# Trigger to keep updated_at current on controls
_TRIGGER_DDL = """
CREATE TRIGGER IF NOT EXISTS controls_updated_at
AFTER UPDATE ON controls
FOR EACH ROW
BEGIN
    UPDATE controls SET updated_at = datetime('now') WHERE id = OLD.id;
END;
"""


def create_tables() -> None:
    """Create all tables and triggers if they do not already exist."""
    with get_connection() as conn:
        conn.executescript(_DDL)
        conn.executescript(_TRIGGER_DDL)


# ---------------------------------------------------------------------------
# Seeding
# ---------------------------------------------------------------------------

def seed_controls() -> int:
    """
    Insert the pre-defined SOC 2 controls if they are not already present.
    Returns the number of controls inserted.
    """
    inserted = 0
    with get_connection() as conn:
        for ctrl in SOC2_CONTROLS:
            cursor = conn.execute(
                "SELECT id FROM controls WHERE id = ?", (ctrl["id"],)
            )
            if cursor.fetchone() is None:
                conn.execute(
                    """
                    INSERT INTO controls (id, name, description, category, requirement)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        ctrl["id"],
                        ctrl["name"],
                        ctrl["description"],
                        ctrl["category"],
                        ctrl["requirement"],
                    ),
                )
                inserted += 1
        conn.commit()
    return inserted


# ---------------------------------------------------------------------------
# Query helpers used by main.py and report_generator.py
# ---------------------------------------------------------------------------

def get_all_controls() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM controls ORDER BY category, id"
        ).fetchall()
    return [dict(r) for r in rows]


def get_control(control_id: str) -> Optional[dict]:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM controls WHERE id = ?", (control_id,)
        ).fetchone()
    return dict(row) if row else None


def update_control_status(control_id: str, status: str) -> Optional[dict]:
    valid_statuses = {"not_started", "in_progress", "complete", "needs_review"}
    if status not in valid_statuses:
        raise ValueError(f"Invalid status '{status}'. Must be one of {valid_statuses}")
    with get_connection() as conn:
        conn.execute(
            "UPDATE controls SET status = ? WHERE id = ?", (status, control_id)
        )
        conn.commit()
    return get_control(control_id)


def insert_evidence(
    control_id: str,
    evidence_type: str,
    description: str,
    url: str,
    collected_by: str,
) -> dict:
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO evidence (control_id, evidence_type, description, url, collected_by)
            VALUES (?, ?, ?, ?, ?)
            """,
            (control_id, evidence_type, description, url, collected_by),
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM evidence WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
    return dict(row)


def get_evidence_for_control(control_id: str) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM evidence WHERE control_id = ? ORDER BY collected_at DESC",
            (control_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def insert_task(
    control_id: str, assigned_to: str, due_date: str, notes: str = ""
) -> dict:
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO tasks (control_id, assigned_to, due_date, notes)
            VALUES (?, ?, ?, ?)
            """,
            (control_id, assigned_to, due_date, notes),
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM tasks WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
    return dict(row)


def get_all_tasks() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT t.*, c.name AS control_name, c.category AS control_category
            FROM tasks t
            JOIN controls c ON t.control_id = c.id
            ORDER BY t.due_date ASC
            """
        ).fetchall()
    return [dict(r) for r in rows]


def get_readiness_stats() -> dict:
    """
    Returns overall readiness percentages and per-category breakdowns.
    """
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) AS n FROM controls").fetchone()["n"]
        complete = conn.execute(
            "SELECT COUNT(*) AS n FROM controls WHERE status = 'complete'"
        ).fetchone()["n"]
        in_progress = conn.execute(
            "SELECT COUNT(*) AS n FROM controls WHERE status = 'in_progress'"
        ).fetchone()["n"]
        needs_review = conn.execute(
            "SELECT COUNT(*) AS n FROM controls WHERE status = 'needs_review'"
        ).fetchone()["n"]
        not_started = conn.execute(
            "SELECT COUNT(*) AS n FROM controls WHERE status = 'not_started'"
        ).fetchone()["n"]

        category_rows = conn.execute(
            """
            SELECT
                category,
                COUNT(*) AS total,
                SUM(CASE WHEN status = 'complete' THEN 1 ELSE 0 END) AS complete,
                SUM(CASE WHEN status = 'in_progress' THEN 1 ELSE 0 END) AS in_progress,
                SUM(CASE WHEN status = 'needs_review' THEN 1 ELSE 0 END) AS needs_review,
                SUM(CASE WHEN status = 'not_started' THEN 1 ELSE 0 END) AS not_started
            FROM controls
            GROUP BY category
            ORDER BY category
            """
        ).fetchall()

    overall_score = round((complete / total * 100), 1) if total else 0.0

    breakdown = []
    for row in category_rows:
        d = dict(row)
        d["readiness_pct"] = (
            round(d["complete"] / d["total"] * 100, 1) if d["total"] else 0.0
        )
        breakdown.append(d)

    return {
        "total_controls": total,
        "complete": complete,
        "in_progress": in_progress,
        "needs_review": needs_review,
        "not_started": not_started,
        "overall_readiness_pct": overall_score,
        "category_breakdown": breakdown,
    }


# ---------------------------------------------------------------------------
# Initialiser — call this once at application startup
# ---------------------------------------------------------------------------

def init_db() -> None:
    """Create tables and seed controls.  Safe to call multiple times."""
    create_tables()
    seed_controls()
