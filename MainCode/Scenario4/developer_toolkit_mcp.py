"""Stateless MCP tools for common learning and developer tasks."""

from __future__ import annotations

import re
import unicodedata
from typing import Annotated, Any

from fastmcp import FastMCP
from pydantic import Field


mcp = FastMCP(name="developer_toolkit_mcp")

READ_ONLY_ANNOTATIONS = {
    "readOnlyHint": True,
    "destructiveHint": False,
    "idempotentHint": True,
    "openWorldHint": False,
}


def developer_analyze_text(text: str) -> dict[str, int | float]:
    """Count characters, words, lines, unique words, and reading time."""
    words = re.findall(r"\w+", text, flags=re.UNICODE)
    word_count = len(words)
    return {
        "character_count": len(text),
        "word_count": word_count,
        "line_count": len(text.splitlines()) if text else 0,
        "unique_word_count": len({word.casefold() for word in words}),
        "reading_time_minutes": round(word_count / 200, 2),
    }


def developer_create_slug(text: str) -> dict[str, str]:
    """Convert a title into a lowercase Unicode slug."""
    normalized = unicodedata.normalize("NFKC", text).casefold().strip()
    slug_parts: list[str] = []
    previous_was_separator = False

    for character in normalized:
        if character.isalnum():
            slug_parts.append(character)
            previous_was_separator = False
        elif slug_parts and not previous_was_separator:
            slug_parts.append("-")
            previous_was_separator = True

    slug = "".join(slug_parts).strip("-")
    if not slug:
        raise ValueError("text must contain at least one letter or number")
    return {"original": text, "slug": slug}


def developer_calculate_progress(
    completed: Annotated[int, Field(ge=0, description="Completed lessons")],
    total: Annotated[int, Field(gt=0, description="Total lessons")],
) -> dict[str, int | float]:
    """Calculate completion ratio, percentage, and remaining lessons."""
    if completed < 0:
        raise ValueError("completed cannot be negative")
    if total <= 0:
        raise ValueError("total must be greater than zero")
    if completed > total:
        raise ValueError("completed cannot be greater than total")
    ratio = completed / total
    return {
        "completed": completed,
        "total": total,
        "remaining": total - completed,
        "ratio": round(ratio, 4),
        "percentage": round(ratio * 100, 2),
    }


def _register_tool(function: Any, *, name: str, title: str) -> None:
    mcp.tool(
        name=name,
        title=title,
        annotations=READ_ONLY_ANNOTATIONS,
    )(function)


_register_tool(
    developer_analyze_text,
    name="developer_analyze_text",
    title="Analyze Text",
)
_register_tool(
    developer_create_slug,
    name="developer_create_slug",
    title="Create URL Slug",
)
_register_tool(
    developer_calculate_progress,
    name="developer_calculate_progress",
    title="Calculate Learning Progress",
)


if __name__ == "__main__":
    mcp.run()
