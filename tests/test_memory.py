"""
test_memory.py — Unit tests for the persistence layer (memory.py).

Uses an in-memory SQLite database (:memory:) for each test, so no files
are created on disk and each test starts from a clean state.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pytest
from memory import Memory


@pytest.fixture
def memory():
    """Create a Memory instance with an in-memory database for each test."""
    mem = Memory(db_path=":memory:")
    yield mem
    mem.close()


def test_tables_are_created(memory):
    """Verify that all three tables (tasks, decisions, plans) exist after initialization."""
    cursor = memory._conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = {row["name"] for row in cursor.fetchall()}
    assert "tasks" in tables
    assert "decisions" in tables
    assert "plans" in tables


def test_save_task_and_get_tasks_by_goal(memory):
    """Verify that save_task persists correctly and get_tasks_by_goal retrieves them."""
    memory.save_task("organize downloads", "move images to Images", "COMPLETED")
    memory.save_task("organize downloads", "delete .torrent files", "COMPLETED")
    memory.save_task("clean temporaries", "empty /tmp", "FAILED")

    tasks = memory.get_tasks_by_goal("organize downloads")

    assert len(tasks) == 2
    assert tasks[0]["step"] == "move images to Images"
    assert tasks[0]["status"] == "COMPLETED"
    assert tasks[1]["step"] == "delete .torrent files"

    cleanup_tasks = memory.get_tasks_by_goal("clean temporaries")
    assert len(cleanup_tasks) == 1
    assert cleanup_tasks[0]["status"] == "FAILED"


def test_save_task_returns_id(memory):
    """Verify that save_task returns a valid row id."""
    task_id = memory.save_task("backup documents", "copy Documents to backup/", "COMPLETED")
    assert isinstance(task_id, int)
    assert task_id > 0


def test_save_decision_persists_correctly(memory):
    """Verify that save_decision saves the decision and it can be retrieved."""
    memory.save_decision("organize downloads", "move images, delete torrents")

    decisions = memory.get_decisions_by_goal("organize downloads")

    assert len(decisions) == 1
    assert decisions[0]["goal"] == "organize downloads"
    assert decisions[0]["decision"] == "move images, delete torrents"
    assert "timestamp" in decisions[0]


def test_get_tasks_by_goal_empty(memory):
    """Verify that an empty list is returned if there are no tasks for the goal."""
    tasks = memory.get_tasks_by_goal("nonexistent goal")
    assert tasks == []


def test_save_and_get_plan_from_db(memory):
    """Verify that a custom plan is saved and retrieved correctly."""
    steps = ["step one", "step two"]
    memory.save_plan("my custom goal", steps)

    retrieved_steps = memory.get_plan_from_db("my custom goal")

    assert retrieved_steps == steps


def test_save_plan_updates_existing(memory):
    """Verify that saving a plan with the same goal updates the steps (UNIQUE)."""
    memory.save_plan("my goal", ["old step"])
    memory.save_plan("my goal", ["new step 1", "new step 2"])

    steps = memory.get_plan_from_db("my goal")

    assert steps == ["new step 1", "new step 2"]


def test_get_plan_from_db_none_if_not_found(memory):
    """Verify that None is returned if the goal has no plan saved in the DB."""
    assert memory.get_plan_from_db("goal that does not exist") is None
