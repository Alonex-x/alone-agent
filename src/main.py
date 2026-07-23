"""
main.py — Entry point for alone-agent.

Runs an interactive loop in the terminal where the user enters goals
in natural language. The orchestrator finds a plan, executes it step by
step, and displays a summary upon completion.

Usage:
    python src/main.py
"""

import logging
import sys

from config import DB_PATH, LOG_FILE, LOG_LEVEL, LOG_FORMAT
from memory import Memory
from orchestrator import get_plan, execute_plan, print_summary, show_history


def setup_logging() -> None:
    """Configure logging to write both to the console and to a file."""
    logging.basicConfig(
        level=LOG_LEVEL,
        format=LOG_FORMAT,
        handlers=[
            logging.FileHandler(LOG_FILE, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )


def main() -> None:
    setup_logging()
    logger = logging.getLogger("alone_agent")
    logger.info("Starting alone-agent...")

    memory = Memory(DB_PATH)

    print("alone-agent — minimal educational orchestrator")
    print("Enter a goal (e.g. 'organize downloads') or 'exit' to quit.\n")

    try:
        while True:
            try:
                goal = input("> ").strip()
            except EOFError:
                break

            if not goal:
                continue

            if goal.lower() in ("exit", "quit", "salir"):
                print("Exiting alone-agent. Goodbye!")
                break

            show_history(goal, memory)

            steps = get_plan(goal, memory)

            if steps is None:
                logger.info("Unrecognized goal: '%s'", goal)
                print(
                    f"[Unrecognized] The goal '{goal}' is not in the plan list.\n"
                    f"You can add a custom plan by editing PLANS in src/config.py."
                )
                continue

            summary = execute_plan(goal, steps, memory)
            print_summary(summary)

    except KeyboardInterrupt:
        print("\nInterrupted by user. Exiting alone-agent.")
    finally:
        memory.close()
        logger.info("alone-agent finished.")


if __name__ == "__main__":
    main()
