"""Tutorial entry point for Scenario 5: querying a local JSON catalog.

The reference implementation resolves `courses.json` relative to its source
file, then exposes list, lookup, search, and statistics tools over STDIO.
"""

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from MainCode.Scenario5.course_catalog_mcp import mcp  # noqa: E402


if __name__ == "__main__":
    mcp.run()
