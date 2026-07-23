"""
config.py — Central configuration for alone-agent.

Contains file paths, logging level, and the predefined PLANS dictionary
that maps high-level goals to concrete step lists.
"""

import logging

# Path to the local SQLite database file.
DB_PATH = "alone_agent.db"

# Path to the log file.
LOG_FILE = "alone_agent.log"

# Default logging level.
LOG_LEVEL = logging.INFO

# Log format: [timestamp] LEVEL - message
LOG_FORMAT = "[%(asctime)s] %(levelname)s - %(message)s"

# Dictionary of plans: goal -> list of concrete steps.
# To add a custom plan, simply add a new entry with the goal
# in lowercase as the key and a list of steps as the value.
PLANS = {
    "organize downloads": [
        "move images to Images",
        "delete .torrent files",
        "remove duplicates",
    ],
    "clean temporaries": [
        "empty /tmp",
        "clear browser cache",
    ],
    "backup documents": [
        "copy Documents to backup/",
        "compress backup/",
    ],
}
