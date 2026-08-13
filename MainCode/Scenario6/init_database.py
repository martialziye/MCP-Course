"""Create or reset the local SQLite database for Scenario 6."""

from learning_notes_mcp import initialize_database


if __name__ == "__main__":
    database_path = initialize_database(overwrite=True)
    print(f"Created learning-notes database at {database_path}")
