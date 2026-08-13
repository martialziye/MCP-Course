"""Tutorial HTTP deployment for the French tax-policy MCP server.

The only difference from Scenario 3's local entry point is the transport:
`transport="http"` makes FastMCP expose a Streamable HTTP endpoint.
"""

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from MainCode.Scenario3.feed_mcp import mcp  # noqa: E402


if __name__ == "__main__":
    mcp.run(transport="http")
