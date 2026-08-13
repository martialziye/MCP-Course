# FreeCodeCamp Model Context Protocol (MCP) Tutorial

This repository contains the code and examples for the FreeCodeCamp course on Model Context Protocol (MCP). The repository is structured to provide both the course reference code and practice materials.

## Repository Structure

The repository is organized into two main sections:

### 1. MainCode/
This directory contains the original code used during the course tutorial. It includes:
- `Scenario1/`: Basic MCP calculator implementation
- `Scenario2/`: FastAPI integration with MCP
- `Scenario3/`: Official French tax-policy feed search
- `deployment/`: Deployment configuration examples

### 2. Practice/
This directory contains tutorial-focused versions of the same code, with:
- Detailed step-by-step comments
- Comprehensive documentation
- Clear explanations of concepts
- Usage examples and instructions
Perfect for learning and experimenting on your own!

## Scenario 3: French Tax Policy Search

Scenario 3 now queries the official BOFiP-Impôts RSS feed published by the
French Direction générale des Finances publiques. It no longer queries
FreeCodeCamp or YouTube.

File: `MainCode/Scenario3/feed_mcp.py`

Available tools:

- `fr_tax_latest_policies`: return the latest official tax publications
- `fr_tax_search_policies`: search titles and summaries, with accent-insensitive matching
- `fr_tax_source_info`: return the official source, common tax category codes, and disclaimer

Both listing and search accept an optional BOFiP category code such as `IR`,
`TVA`, `IS`, or `INT`. Run the local STDIO server with:

```bash
python MainCode/Scenario3/feed_mcp.py
```

The HTTP deployment entry point remains available at `MainCode/deployment/feed.py`.
This scenario is for learning and policy discovery; it is not tax or legal advice.

## New Local MCP Tutorial Scenarios

The repository now includes three additional scenarios that progress from pure
functions to local files and then to a local database. They work without network
access and use STDIO transport by default.

### Scenario 4: Stateless Developer Toolkit

File: `MainCode/Scenario4/developer_toolkit_mcp.py`

This server never reads or writes external state. It exposes:

- `developer_analyze_text`: count characters, words, lines, and unique words
- `developer_create_slug`: turn a title into a lowercase Unicode slug
- `developer_calculate_progress`: calculate learning completion statistics

Run it with:

```bash
python MainCode/Scenario4/developer_toolkit_mcp.py
```

### Scenario 5: Local JSON Course Catalog

File: `MainCode/Scenario5/course_catalog_mcp.py`

Data: `MainCode/Scenario5/courses.json`

This read-only server exposes:

- `course_list_courses`: list, filter, and paginate all courses
- `course_get_course`: retrieve one course by ID
- `course_search_courses`: search titles, descriptions, languages, levels, and topics
- `course_catalog_stats`: summarize course levels, languages, and duration

Run it with:

```bash
python MainCode/Scenario5/course_catalog_mcp.py
```

Example request: call `course_list_courses` with `language="Python"`, `limit=2`,
and `offset=0`. List responses include `total_count`, `count`, `has_more`, and
`next_offset`, so an MCP client can fetch the next page.

### Scenario 6: Local SQLite Learning Notes

File: `MainCode/Scenario6/learning_notes_mcp.py`

Data: `MainCode/Scenario6/learning_notes.db`

This read-only server exposes:

- `notes_list_notes`: list notes with optional exact-tag filtering
- `notes_get_note`: retrieve one note by ID
- `notes_search_notes`: search note titles and content
- `notes_stats`: summarize topics, tags, and word counts

A sample database is included. To reset it to the original deterministic data:

```bash
python MainCode/Scenario6/init_database.py
```

Then run the server:

```bash
python MainCode/Scenario6/learning_notes_mcp.py
```

All server queries open SQLite in read-only mode and bind user-controlled values
as SQL parameters.

### Practice Entry Points

The matching tutorial entry points reuse the same implementation while explaining
the important concepts:

```text
Practice/Scenario4/developer_toolkit_tutorial.py
Practice/Scenario5/course_catalog_tutorial.py
Practice/Scenario6/learning_notes_tutorial.py
```

### VS Code MCP Configuration

Add the new servers to `.vscode/mcp.json`. On Windows with this repository's
virtual environment, use:

```json
{
  "servers": {
    "Developer-Toolkit": {
      "command": ".venv/Scripts/python.exe",
      "args": ["MainCode/Scenario4/developer_toolkit_mcp.py"]
    },
    "Course-Catalog": {
      "command": ".venv/Scripts/python.exe",
      "args": ["MainCode/Scenario5/course_catalog_mcp.py"]
    },
    "Learning-Notes": {
      "command": ".venv/Scripts/python.exe",
      "args": ["MainCode/Scenario6/learning_notes_mcp.py"]
    }
  }
}
```

### Run the Tests

The tests use Python's standard-library test runner and do not access the network:

```bash
python -m unittest discover -s tests -v
```

## Getting Started with MCP

To use MCP in Visual Studio Code, you need to configure it properly:

1. Create a `.vscode` folder in your project root:
```bash
mkdir .vscode
```

2. Create an `mcp.json` file inside the `.vscode` folder with this template:
```json
{
    "servers": {
        "Calculator-STDIO": {
            "command": "python",
            "args": [
                "Scenario1/fastmcp_calculator.py"
            ]
        },
        "Calculator-HTTP": {
            "command": "npx",
            "args": [
                "mcp-remote",
                "http://localhost:8002/mcp"
            ]
        }
    }
}
```

## Getting Started

1. Clone this repository
2. Set up your Python virtual environment
3. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```
4. Start with the Practice/ directory to learn the concepts
5. Reference MainCode/ to see the production-ready implementations

