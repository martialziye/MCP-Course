"""Read-only MCP server backed by a local SQLite learning-notes database."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Annotated, Any

from fastmcp import FastMCP
from pydantic import Field


mcp = FastMCP(name="learning_notes_mcp")

DATABASE_PATH = Path(__file__).with_name("learning_notes.db")
Limit = Annotated[int, Field(ge=1, le=50, description="Maximum results to return")]
Offset = Annotated[int, Field(ge=0, description="Results to skip")]

READ_ONLY_ANNOTATIONS = {
    "readOnlyHint": True,
    "destructiveHint": False,
    "idempotentHint": True,
    "openWorldHint": False,
}

SEED_NOTES = [
    (
        "FastMCP tool basics",
        "A FastMCP tool is a typed Python function exposed to an MCP client. Clear names and docstrings help the model choose it correctly.",
        "MCP",
        "2026-01-05T09:00:00Z",
        ["mcp", "python", "tools"],
    ),
    (
        "Choosing an MCP transport",
        "Use stdio for local single-user integrations. Streamable HTTP is appropriate for remote and multi-client deployments.",
        "MCP",
        "2026-01-08T10:30:00Z",
        ["mcp", "transport", "architecture"],
    ),
    (
        "Python context managers",
        "Context managers guarantee cleanup around files and database connections, including when an exception interrupts the operation.",
        "Python",
        "2026-01-11T14:15:00Z",
        ["python", "resources", "errors"],
    ),
    (
        "SQLite parameterized queries",
        "Bind query values with placeholders instead of building SQL strings. This prevents SQL injection and handles escaping correctly.",
        "Database",
        "2026-01-14T16:00:00Z",
        ["sqlite", "sql", "security"],
    ),
    (
        "Useful pagination metadata",
        "A list response should include total count, current count, offset, has more, and the next offset so an agent can continue efficiently.",
        "API Design",
        "2026-01-18T11:45:00Z",
        ["api", "pagination", "design"],
    ),
    (
        "Testing local data tools",
        "Use deterministic fixtures and temporary databases. Tests should cover normal results, empty results, invalid inputs, and path handling.",
        "Testing",
        "2026-01-22T08:20:00Z",
        ["testing", "sqlite", "fixtures"],
    ),
    (
        "Structured MCP responses",
        "Structured dictionaries are easier for clients to inspect than prose-only responses. Keep field names stable across related tools.",
        "MCP",
        "2026-01-25T13:10:00Z",
        ["mcp", "json", "design"],
    ),
    (
        "Case-insensitive search",
        "Normalize both the query and candidate text before comparing. Decide whether wildcard characters are literal or operators.",
        "Search",
        "2026-01-29T15:40:00Z",
        ["search", "text", "normalization"],
    ),
]


def initialize_database(path: Path = DATABASE_PATH, *, overwrite: bool = False) -> Path:
    """Create a deterministic sample database used by this tutorial."""
    path = path.resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if not overwrite:
            return path
        path.unlink()

    with closing(sqlite3.connect(path)) as connection:
        connection.executescript(
            """
            CREATE TABLE notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                topic TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE note_tags (
                note_id INTEGER NOT NULL REFERENCES notes(id) ON DELETE CASCADE,
                tag TEXT NOT NULL,
                PRIMARY KEY (note_id, tag)
            );
            CREATE INDEX idx_notes_topic ON notes(topic);
            CREATE INDEX idx_note_tags_tag ON note_tags(tag);
            """
        )
        for title, content, topic, created_at, tags in SEED_NOTES:
            cursor = connection.execute(
                "INSERT INTO notes (title, content, topic, created_at) VALUES (?, ?, ?, ?)",
                (title, content, topic, created_at),
            )
            connection.executemany(
                "INSERT INTO note_tags (note_id, tag) VALUES (?, ?)",
                [(cursor.lastrowid, tag) for tag in tags],
            )
        connection.commit()
    return path


def _connect_read_only(path: Path | None = None) -> sqlite3.Connection:
    database_path = (path or DATABASE_PATH).resolve()
    if not database_path.exists():
        raise RuntimeError(
            f"Learning notes database was not found at {database_path}. "
            "Run MainCode/Scenario6/init_database.py first."
        )
    connection = sqlite3.connect(f"{database_path.as_uri()}?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    return connection


def _escape_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _tags_for_notes(connection: sqlite3.Connection, note_ids: list[int]) -> dict[int, list[str]]:
    if not note_ids:
        return {}
    placeholders = ",".join("?" for _ in note_ids)
    rows = connection.execute(
        f"SELECT note_id, tag FROM note_tags WHERE note_id IN ({placeholders}) ORDER BY tag",
        note_ids,
    ).fetchall()
    tags: dict[int, list[str]] = {note_id: [] for note_id in note_ids}
    for row in rows:
        tags[row["note_id"]].append(row["tag"])
    return tags


def _serialize_notes(
    connection: sqlite3.Connection, rows: list[sqlite3.Row]
) -> list[dict[str, Any]]:
    tags = _tags_for_notes(connection, [row["id"] for row in rows])
    return [
        {
            "id": row["id"],
            "title": row["title"],
            "content": row["content"],
            "topic": row["topic"],
            "tags": tags[row["id"]],
            "created_at": row["created_at"],
        }
        for row in rows
    ]


def _page_response(
    items: list[dict[str, Any]], total_count: int, limit: int, offset: int
) -> dict[str, Any]:
    next_offset = offset + len(items)
    has_more = next_offset < total_count
    return {
        "items": items,
        "total_count": total_count,
        "count": len(items),
        "limit": limit,
        "offset": offset,
        "has_more": has_more,
        "next_offset": next_offset if has_more else None,
    }


def _validate_pagination(limit: int, offset: int = 0) -> None:
    if not 1 <= limit <= 50:
        raise ValueError("limit must be between 1 and 50")
    if offset < 0:
        raise ValueError("offset cannot be negative")


def notes_list_notes(
    tag: str | None = None,
    limit: Limit = 10,
    offset: Offset = 0,
) -> dict[str, Any]:
    """List local learning notes with optional exact-tag filtering."""
    _validate_pagination(limit, offset)
    normalized_tag = tag.strip().casefold() if tag else None
    with closing(_connect_read_only()) as connection:
        if normalized_tag:
            where = (
                "WHERE EXISTS (SELECT 1 FROM note_tags t "
                "WHERE t.note_id = n.id AND lower(t.tag) = ?)"
            )
            parameters: tuple[Any, ...] = (normalized_tag,)
        else:
            where = ""
            parameters = ()
        total_count = connection.execute(
            f"SELECT COUNT(*) FROM notes n {where}", parameters
        ).fetchone()[0]
        rows = connection.execute(
            f"SELECT n.* FROM notes n {where} ORDER BY n.id LIMIT ? OFFSET ?",
            (*parameters, limit, offset),
        ).fetchall()
        items = _serialize_notes(connection, rows)
    return _page_response(items, total_count, limit, offset)


def notes_get_note(note_id: Annotated[int, Field(gt=0, description="Positive note ID")]) -> dict[str, Any]:
    """Get one local learning note by ID."""
    if note_id <= 0:
        raise ValueError("note_id must be greater than zero")
    with closing(_connect_read_only()) as connection:
        row = connection.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
        if row is None:
            raise ValueError(f"No learning note found with ID {note_id}")
        return _serialize_notes(connection, [row])[0]


def notes_search_notes(
    query: str,
    tag: str | None = None,
    limit: Limit = 10,
) -> dict[str, Any]:
    """Search local note titles and content, optionally filtering by exact tag."""
    _validate_pagination(limit)
    normalized_query = query.strip().casefold()
    if not normalized_query:
        raise ValueError("query cannot be blank")
    pattern = f"%{_escape_like(normalized_query)}%"
    where = "WHERE (lower(n.title) LIKE ? ESCAPE '\\' OR lower(n.content) LIKE ? ESCAPE '\\')"
    parameters: list[Any] = [pattern, pattern]
    normalized_tag = tag.strip().casefold() if tag else None
    if normalized_tag:
        where += (
            " AND EXISTS (SELECT 1 FROM note_tags t "
            "WHERE t.note_id = n.id AND lower(t.tag) = ?)"
        )
        parameters.append(normalized_tag)

    with closing(_connect_read_only()) as connection:
        total_count = connection.execute(
            f"SELECT COUNT(*) FROM notes n {where}", parameters
        ).fetchone()[0]
        rows = connection.execute(
            f"SELECT n.* FROM notes n {where} ORDER BY n.id LIMIT ?",
            (*parameters, limit),
        ).fetchall()
        items = _serialize_notes(connection, rows)
    return _page_response(items, total_count, limit, 0)


def notes_stats() -> dict[str, Any]:
    """Return aggregate topic, tag, and word-count statistics."""
    with closing(_connect_read_only()) as connection:
        note_rows = connection.execute("SELECT content, topic FROM notes").fetchall()
        topic_rows = connection.execute(
            "SELECT topic, COUNT(*) AS count FROM notes GROUP BY topic ORDER BY topic"
        ).fetchall()
        tag_rows = connection.execute(
            "SELECT tag, COUNT(*) AS count FROM note_tags GROUP BY tag ORDER BY tag"
        ).fetchall()
    return {
        "total_notes": len(note_rows),
        "total_words": sum(len(row["content"].split()) for row in note_rows),
        "notes_by_topic": {row["topic"]: row["count"] for row in topic_rows},
        "tag_frequency": {row["tag"]: row["count"] for row in tag_rows},
    }


def _register_tool(function: Any, *, name: str, title: str) -> None:
    mcp.tool(name=name, title=title, annotations=READ_ONLY_ANNOTATIONS)(function)


_register_tool(notes_list_notes, name="notes_list_notes", title="List Learning Notes")
_register_tool(notes_get_note, name="notes_get_note", title="Get Learning Note")
_register_tool(notes_search_notes, name="notes_search_notes", title="Search Learning Notes")
_register_tool(notes_stats, name="notes_stats", title="Learning Notes Statistics")


if __name__ == "__main__":
    mcp.run()
