"""Tutorial entry point for Scenario 3: official French tax-policy search.

Learning steps:
1. `feedparser` downloads the official BOFiP RSS feed.
2. Normal Python functions filter and format recent policy publications.
3. FastMCP exposes those functions as read-only tools over STDIO.

The implementation is reused from MainCode so both versions always query the
same official source and expose the same tool schemas.
"""

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from MainCode.Scenario3.feed_mcp import mcp  # noqa: E402


if __name__ == "__main__":
    mcp.run()
