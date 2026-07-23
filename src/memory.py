"""
memory.py — SQLite persistence layer for alone-agent.

Manages three tables:
    - tasks: record of each executed step (with status).
    - decisions: record of which plan was chosen for each goal.
    - plans: custom plans saved by the user (optional, complements config.PLANS).
"""

import sqlite3
import json
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any


class Memory:
    """Encapsulates SQLite database access for the orchestrator."""

    def __init__(self, db_path: str = "alone_agent.db"):
        self.db_path = db_path
        self._conn = sqlite3.connect(self.db_path)
        self._conn.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self) -> None:
        """Create the necessary tables if they don't exist yet."""
        cursor = self._conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                goal TEXT NOT NULL,
                step TEXT NOT NULL,
                status TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS decisions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                goal TEXT NOT NULL,
                decision TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS plans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                goal TEXT UNIQUE NOT NULL,
                steps TEXT NOT NULL
            )
            """
        )
        self._conn.commit()

    @staticmethod
    def _now() -> str:
        """Return the current timestamp in ISO 8601 format (UTC)."""
        return datetime.now(timezone.utc).isoformat()

    # ------------------------------------------------------------------
    # Tasks
    # ------------------------------------------------------------------
    def save_task(self, goal: str, step: str, status: str) -> int:
        """Save the result of executing a step. Returns the inserted id."""
        cursor = self._conn.cursor()
        cursor.execute(
            "INSERT INTO tasks (goal, step, status, timestamp) VALUES (?, ?, ?, ?)",
            (goal, step, status, self._now()),
        )
        self._conn.commit()
        return cursor.lastrowid

    def get_tasks_by_goal(self, goal: str) -> List[Dict[str, Any]]:
        """Return all tasks recorded for a given goal."""
        cursor = self._conn.cursor()
        cursor.execute(
            "SELECT id, goal, step, status, timestamp FROM tasks WHERE goal = ? ORDER BY id",
            (goal,),
        )
        return [dict(row) for row in cursor.fetchall()]

    # ------------------------------------------------------------------
    # Decisions
    # ------------------------------------------------------------------
    def save_decision(self, goal: str, decision: str) -> int:
        """Save the chosen plan for a goal. Returns the inserted id."""
        cursor = self._conn.cursor()
        cursor.execute(
            "INSERT INTO decisions (goal, decision, timestamp) VALUES (?, ?, ?)",
            (goal, decision, self._now()),
        )
        self._conn.commit()
        return cursor.lastrowid

    def get_decisions_by_goal(self, goal: str) -> List[Dict[str, Any]]:
        """Return the history of decisions for a given goal."""
        cursor = self._conn.cursor()
        cursor.execute(
            "SELECT id, goal, decision, timestamp FROM decisions WHERE goal = ? ORDER BY id",
            (goal,),
        )
        return [dict(row) for row in cursor.fetchall()]

    # ------------------------------------------------------------------
    # Plans (custom plans saved in the database)
    # ------------------------------------------------------------------
    def save_plan(self, goal: str, steps: List[str]) -> None:
        """Save or update a custom plan for a goal."""
        cursor = self._conn.cursor()
        cursor.execute(
            """
            INSERT INTO plans (goal, steps) VALUES (?, ?)
            ON CONFLICT(goal) DO UPDATE SET steps = excluded.steps
            """,
            (goal, json.dumps(steps, ensure_ascii=False)),
        )
        self._conn.commit()

    def get_plan_from_db(self, goal: str) -> Optional[List[str]]:
        """Return the plan saved in the database for a goal, if it exists."""
        cursor = self._conn.cursor()
        cursor.execute("SELECT steps FROM plans WHERE goal = ?", (goal,))
        row = cursor.fetchone()
        if row is None:
            return None
        return json.loads(row["steps"])

    def close(self) -> None:
        """Close the database connection."""
        self._conn.close()
