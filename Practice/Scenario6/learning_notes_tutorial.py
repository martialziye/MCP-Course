"""Tutorial entry point for Scenario 6: querying a local SQLite database.

Run `MainCode/Scenario6/init_database.py` once before starting this server.
The MCP tools open the resulting database in read-only mode and use bound SQL
parameters for every user-controlled value.
"""

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from MainCode.Scenario6.learning_notes_mcp import mcp  # noqa: E402


if __name__ == "__main__":
    mcp.run()
