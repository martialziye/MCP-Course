"""Read-only MCP server backed by a local JSON course catalog."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated, Any

from fastmcp import FastMCP
from pydantic import Field


mcp = FastMCP(name="course_catalog_mcp")

CATALOG_PATH = Path(__file__).with_name("courses.json")
Limit = Annotated[int, Field(ge=1, le=50, description="Maximum results to return")]
Offset = Annotated[int, Field(ge=0, description="Results to skip")]

READ_ONLY_ANNOTATIONS = {
    "readOnlyHint": True,
    "destructiveHint": False,
    "idempotentHint": True,
    "openWorldHint": False,
}


def load_courses(path: Path = CATALOG_PATH) -> list[dict[str, Any]]:
    """Load and validate the local course catalog."""
    try:
        with path.open(encoding="utf-8") as catalog_file:
            courses = json.load(catalog_file)
    except FileNotFoundError as error:
        raise RuntimeError(f"Course catalog was not found at {path}") from error
    except json.JSONDecodeError as error:
        raise RuntimeError(f"Course catalog contains invalid JSON: {error.msg}") from error

    if not isinstance(courses, list):
        raise RuntimeError("Course catalog root must be a JSON list")
    return courses


def _page(items: list[dict[str, Any]], limit: int, offset: int) -> dict[str, Any]:
    if not 1 <= limit <= 50:
        raise ValueError("limit must be between 1 and 50")
    if offset < 0:
        raise ValueError("offset cannot be negative")
    page_items = items[offset : offset + limit]
    next_offset = offset + len(page_items)
    has_more = next_offset < len(items)
    return {
        "items": page_items,
        "total_count": len(items),
        "count": len(page_items),
        "limit": limit,
        "offset": offset,
        "has_more": has_more,
        "next_offset": next_offset if has_more else None,
    }


def course_list_courses(
    level: str | None = None,
    language: str | None = None,
    limit: Limit = 10,
    offset: Offset = 0,
) -> dict[str, Any]:
    """List local courses with optional level/language filters and pagination."""
    courses = load_courses()
    if level:
        courses = [course for course in courses if course["level"].casefold() == level.casefold()]
    if language:
        courses = [
            course for course in courses if course["language"].casefold() == language.casefold()
        ]
    return _page(courses, limit, offset)


def course_get_course(course_id: str) -> dict[str, Any]:
    """Get one local course by its stable ID."""
    normalized_id = course_id.strip().casefold()
    if not normalized_id:
        raise ValueError("course_id cannot be blank")
    for course in load_courses():
        if course["id"].casefold() == normalized_id:
            return course
    raise ValueError(f"No course found with ID '{course_id}'")


def course_search_courses(query: str, limit: Limit = 10) -> dict[str, Any]:
    """Search course titles, descriptions, levels, languages, and topics."""
    normalized_query = query.strip().casefold()
    if not normalized_query:
        raise ValueError("query cannot be blank")

    matches = []
    for course in load_courses():
        searchable = " ".join(
            [
                course["title"],
                course["description"],
                course["level"],
                course["language"],
                *course["topics"],
            ]
        ).casefold()
        if normalized_query in searchable:
            matches.append(course)
    return _page(matches, limit, 0)


def course_catalog_stats() -> dict[str, Any]:
    """Return aggregate statistics for the local course catalog."""
    courses = load_courses()
    by_level: dict[str, int] = {}
    by_language: dict[str, int] = {}
    for course in courses:
        by_level[course["level"]] = by_level.get(course["level"], 0) + 1
        by_language[course["language"]] = by_language.get(course["language"], 0) + 1
    return {
        "total_courses": len(courses),
        "total_duration_hours": sum(course["duration_hours"] for course in courses),
        "courses_by_level": dict(sorted(by_level.items())),
        "courses_by_language": dict(sorted(by_language.items())),
    }


def _register_tool(function: Any, *, name: str, title: str) -> None:
    mcp.tool(name=name, title=title, annotations=READ_ONLY_ANNOTATIONS)(function)


_register_tool(course_list_courses, name="course_list_courses", title="List Courses")
_register_tool(course_get_course, name="course_get_course", title="Get Course")
_register_tool(course_search_courses, name="course_search_courses", title="Search Courses")
_register_tool(course_catalog_stats, name="course_catalog_stats", title="Course Catalog Statistics")


if __name__ == "__main__":
    mcp.run()
