"""
test_orchestrator.py — Unit tests for the orchestrator logic (orchestrator.py).
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pytest
from memory import Memory
from orchestrator import get_plan, execute_plan, StepStatus


@pytest.fixture
def memory():
    """Create a Memory instance with an in-memory database for each test."""
    mem = Memory(db_path=":memory:")
    yield mem
    mem.close()


def test_get_plan_returns_correct_plan_for_known_goal(memory):
    """Verify that get_plan returns the correct plan for a goal known in PLANS."""
    steps = get_plan("organize downloads", memory)

    assert steps is not None
    assert steps == [
        "move images to Images",
        "delete .torrent files",
        "remove duplicates",
    ]


def test_get_plan_is_case_insensitive_and_trims_whitespace(memory):
    """Verify that get_plan normalizes case and extra whitespace."""
    steps = get_plan("  Organize Downloads  ", memory)
    assert steps == [
        "move images to Images",
        "delete .torrent files",
        "remove duplicates",
    ]


def test_get_plan_returns_none_for_unknown_goal(memory):
    """Verify that get_plan returns None for an unknown goal."""
    steps = get_plan("completely unknown goal", memory)
    assert steps is None


def test_get_plan_finds_custom_plan_in_db(memory):
    """Verify that get_plan finds a custom plan saved in the database."""
    memory.save_plan("my custom task", ["step a", "step b"])
    steps = get_plan("my custom task", memory)
    assert steps == ["step a", "step b"]


def test_execute_plan_runs_all_steps_without_errors(memory):
    """Verify that execute_plan runs all steps and does not throw exceptions."""
    steps = ["step one", "step two", "step three"]

    summary = execute_plan("test goal", steps, memory)

    assert summary["completed"] == 3
    assert summary["failed"] == 0
    assert len(summary["steps"]) == 3
    for item in summary["steps"]:
        assert item["status"] == StepStatus.COMPLETED.value


def test_execute_plan_persists_tasks_and_decision(memory):
    """Verify that execute_plan records tasks and the decision in the database."""
    steps = ["step one", "step two"]

    execute_plan("goal with persistence", steps, memory)

    tasks = memory.get_tasks_by_goal("goal with persistence")
    decisions = memory.get_decisions_by_goal("goal with persistence")

    assert len(tasks) == 2
    assert len(decisions) == 1


def test_execute_plan_with_empty_steps_list(memory):
    """Verify that execute_plan correctly handles an empty steps list."""
    summary = execute_plan("empty goal", [], memory)

    assert summary["completed"] == 0
    assert summary["failed"] == 0
    assert summary["steps"] == []
