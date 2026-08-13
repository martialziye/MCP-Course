"""Tutorial entry point for Scenario 4: stateless MCP tools.

Read `MainCode/Scenario4/developer_toolkit_mcp.py` to see how ordinary,
deterministic Python functions are registered as MCP tools. This entry point
reuses that implementation so the tutorial and reference code stay identical.
"""

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from MainCode.Scenario4.developer_toolkit_mcp import mcp  # noqa: E402


if __name__ == "__main__":
    mcp.run()
