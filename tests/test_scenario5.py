"""Tests for the local JSON course catalog MCP server."""

import asyncio
import os
import tempfile
import unittest
from pathlib import Path

from MainCode.Scenario5.course_catalog_mcp import (
    course_catalog_stats,
    course_get_course,
    course_list_courses,
    course_search_courses,
    load_courses,
    mcp,
)


class CourseCatalogTests(unittest.TestCase):
    def test_catalog_contains_ten_courses(self) -> None:
        self.assertEqual(len(load_courses()), 10)

    def test_list_filter_and_pagination(self) -> None:
        result = course_list_courses(language="python", limit=2, offset=1)
        self.assertEqual(result["total_count"], 4)
        self.assertEqual(result["count"], 2)
        self.assertTrue(result["has_more"])
        self.assertEqual(result["next_offset"], 3)

    def test_empty_filter_returns_empty_items(self) -> None:
        result = course_list_courses(language="Rust")
        self.assertEqual(result["items"], [])
        self.assertEqual(result["total_count"], 0)

    def test_get_and_search_courses(self) -> None:
        self.assertEqual(course_get_course("MCP-PYTHON")["title"], "MCP Servers with Python")
        results = course_search_courses("FastMCP")
        self.assertEqual(results["total_count"], 1)
        self.assertEqual(results["items"][0]["id"], "mcp-python")

    def test_unknown_course_is_clear(self) -> None:
        with self.assertRaisesRegex(ValueError, "No course found"):
            course_get_course("missing")

    def test_stats(self) -> None:
        stats = course_catalog_stats()
        self.assertEqual(stats["total_courses"], 10)
        self.assertEqual(stats["total_duration_hours"], 141)
        self.assertEqual(stats["courses_by_language"]["Python"], 4)

    def test_paths_do_not_depend_on_current_directory(self) -> None:
        original_directory = Path.cwd()
        with tempfile.TemporaryDirectory() as temporary_directory:
            try:
                os.chdir(temporary_directory)
                self.assertEqual(course_get_course("sql-essentials")["language"], "SQL")
            finally:
                os.chdir(original_directory)

    def test_pagination_validation(self) -> None:
        with self.assertRaisesRegex(ValueError, "between 1 and 50"):
            course_list_courses(limit=0)

    def test_server_registers_four_tools(self) -> None:
        tools = asyncio.run(mcp.list_tools())
        self.assertEqual(len(tools), 4)


if __name__ == "__main__":
    unittest.main()
