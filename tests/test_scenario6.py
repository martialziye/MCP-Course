"""Tests for the local SQLite learning-notes MCP server."""

import asyncio
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import MainCode.Scenario6.learning_notes_mcp as notes_module


class LearningNotesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temporary_directory.name) / "notes.db"
        notes_module.initialize_database(self.database_path)
        self.database_patch = patch.object(notes_module, "DATABASE_PATH", self.database_path)
        self.database_patch.start()

    def tearDown(self) -> None:
        self.database_patch.stop()
        self.temporary_directory.cleanup()

    def test_list_and_exact_tag_filter(self) -> None:
        result = notes_module.notes_list_notes(tag="MCP", limit=2)
        self.assertEqual(result["total_count"], 3)
        self.assertEqual(result["count"], 2)
        self.assertTrue(result["has_more"])
        self.assertTrue(all("mcp" in note["tags"] for note in result["items"]))

    def test_unknown_tag_returns_empty_items(self) -> None:
        result = notes_module.notes_list_notes(tag="missing")
        self.assertEqual(result["items"], [])
        self.assertEqual(result["total_count"], 0)

    def test_get_note(self) -> None:
        note = notes_module.notes_get_note(4)
        self.assertEqual(note["topic"], "Database")
        self.assertIn("sqlite", note["tags"])

    def test_search_notes_and_literal_wildcard(self) -> None:
        result = notes_module.notes_search_notes("parameterized")
        self.assertEqual(result["total_count"], 1)
        self.assertEqual(result["items"][0]["id"], 4)
        self.assertEqual(notes_module.notes_search_notes("%")['total_count'], 0)

    def test_search_with_tag(self) -> None:
        result = notes_module.notes_search_notes("local", tag="testing")
        self.assertEqual(result["total_count"], 1)
        self.assertEqual(result["items"][0]["topic"], "Testing")

    def test_stats(self) -> None:
        stats = notes_module.notes_stats()
        self.assertEqual(stats["total_notes"], 8)
        self.assertEqual(stats["notes_by_topic"]["MCP"], 3)
        self.assertEqual(stats["tag_frequency"]["mcp"], 3)
        self.assertGreater(stats["total_words"], 100)

    def test_validation(self) -> None:
        with self.assertRaisesRegex(ValueError, "greater than zero"):
            notes_module.notes_get_note(0)
        with self.assertRaisesRegex(ValueError, "cannot be blank"):
            notes_module.notes_search_notes("   ")

    def test_server_registers_four_tools(self) -> None:
        tools = asyncio.run(notes_module.mcp.list_tools())
        self.assertEqual(len(tools), 4)


if __name__ == "__main__":
    unittest.main()
