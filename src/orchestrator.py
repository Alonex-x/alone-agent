"""
orchestrator.py — Core logic of alone-agent.

Handles:
    - Finding a plan (list of steps) for a given goal.
    - Executing each step of the plan (currently with a placeholder).
    - Recording each step and each decision in the persistence layer (Memory).
    - Displaying a summary after executing a goal.
"""

import logging
import time
from enum import Enum
from typing import List, Optional, Dict, Any

from config import PLANS
from memory import Memory

logger = logging.getLogger("alone_agent")


class StepStatus(str, Enum):
    """Possible statuses for step execution."""

    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


def get_plan(goal: str, memory: Optional[Memory] = None) -> Optional[List[str]]:
    """
    Return the list of steps associated with a goal.

    First checks the PLANS dictionary (config.py). If not found and a Memory
    instance is provided, also checks the 'plans' table in the database
    (custom plans saved by the user). Returns None if the goal is not
    registered anywhere.
    """
    normalized_goal = goal.strip().lower()

    if normalized_goal in PLANS:
        return list(PLANS[normalized_goal])

    if memory is not None:
        steps_db = memory.get_plan_from_db(normalized_goal)
        if steps_db is not None:
            return steps_db

    return None


def _execute_step(step_name: str) -> StepStatus:
    """
    Execute a single step.

    Currently a placeholder: prints the step name and waits 1 second,
    simulating real work. In the future this function will invoke external
    scripts or real API calls. If an exception occurs, the step is marked
    as FAILED; otherwise, as COMPLETED.
    """
    try:
        print(f"[Executing] {step_name}")
        time.sleep(1)
        return StepStatus.COMPLETED
    except Exception as exc:  # pragma: no cover - placeholder does not normally throw
        logger.error("Error executing step '%s': %s", step_name, exc)
        return StepStatus.FAILED


def execute_plan(goal: str, steps: List[str], memory: Memory) -> Dict[str, Any]:
    """
    Execute all steps of a plan for a given goal.

    Records each step in the 'tasks' table and the chosen plan decision
    in the 'decisions' table. If a step fails, it is recorded as FAILED
    and execution continues with the next step (the whole process is not
    stopped). Returns a summary with the count of completed and failed
    steps, along with the detail of each step.
    """
    normalized_goal = goal.strip().lower()

    # Record the decision: which plan was chosen for this goal.
    memory.save_decision(normalized_goal, ", ".join(steps))
    logger.info("Plan chosen for '%s': %s", normalized_goal, steps)

    results = []
    completed = 0
    failed = 0

    for step in steps:
        try:
            status = _execute_step(step)
        except Exception as exc:
            logger.error("Unexpected exception executing '%s': %s", step, exc)
            status = StepStatus.FAILED
            print(f"[Error] Step '{step}' failed: {exc}")

        memory.save_task(normalized_goal, step, status.value)
        results.append({"step": step, "status": status.value})

        if status == StepStatus.COMPLETED:
            completed += 1
        else:
            failed += 1
            print(f"[Error] Step '{step}' was marked as FAILED")

    summary = {
        "goal": normalized_goal,
        "steps": results,
        "completed": completed,
        "failed": failed,
    }
    return summary


def print_summary(summary: Dict[str, Any]) -> None:
    """Print the execution summary for a goal to the console."""
    print(f"\n[Summary] Goal: {summary['goal']}")
    for item in summary["steps"]:
        mark = "OK" if item["status"] == StepStatus.COMPLETED.value else "FAIL"
        print(f"  [{mark}] {item['step']}")
    print(f"Total: {summary['completed']} completed, {summary['failed']} failed\n")


def show_history(goal: str, memory: Memory) -> None:
    """Display a historical summary of previous decisions for a goal, if any."""
    normalized_goal = goal.strip().lower()
    decisions = memory.get_decisions_by_goal(normalized_goal)
    if decisions:
        print(f"[History] This goal was already executed {len(decisions)} time(s) before:")
        for d in decisions:
            print(f"  - {d['timestamp']}: {d['decision']}")
