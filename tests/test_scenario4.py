"""Tests for the stateless developer toolkit MCP server."""

import asyncio
import unittest

from MainCode.Scenario4.developer_toolkit_mcp import (
    developer_analyze_text,
    developer_calculate_progress,
    developer_create_slug,
    mcp,
)


class DeveloperToolkitTests(unittest.TestCase):
    def test_analyze_text(self) -> None:
        result = developer_analyze_text("Python python\nMCP")
        self.assertEqual(result["character_count"], 17)
        self.assertEqual(result["word_count"], 3)
        self.assertEqual(result["line_count"], 2)
        self.assertEqual(result["unique_word_count"], 2)

    def test_analyze_empty_text(self) -> None:
        self.assertEqual(developer_analyze_text("")["line_count"], 0)

    def test_create_unicode_slug(self) -> None:
        self.assertEqual(
            developer_create_slug("  Python 与 MCP 入门  ")["slug"],
            "python-与-mcp-入门",
        )

    def test_create_slug_rejects_punctuation_only(self) -> None:
        with self.assertRaisesRegex(ValueError, "letter or number"):
            developer_create_slug("--- !!!")

    def test_calculate_progress(self) -> None:
        result = developer_calculate_progress(3, 8)
        self.assertEqual(result["remaining"], 5)
        self.assertEqual(result["percentage"], 37.5)

    def test_progress_validation(self) -> None:
        with self.assertRaisesRegex(ValueError, "greater than total"):
            developer_calculate_progress(9, 8)
        with self.assertRaisesRegex(ValueError, "greater than zero"):
            developer_calculate_progress(0, 0)

    def test_server_registers_three_tools(self) -> None:
        tools = asyncio.run(mcp.list_tools())
        self.assertEqual({tool.name for tool in tools}, {
            "developer_analyze_text",
            "developer_create_slug",
            "developer_calculate_progress",
        })


if __name__ == "__main__":
    unittest.main()
