# OpenWiki Quickstart

This repository is a small Python CLI application: a ToDo list manager built with [Typer](https://typer.tiangolo.com/) and [Rich](https://rich.readthedocs.io/).
It stores data in a local `.todos.sqlite3` SQLite database in the current working directory and is currently implemented as a single module, `todo.py`.

Start here if you are new to the repo or if you are about to change behavior.

## What this project does
- Add ToDo items with a priority: `high`, `normal`, or `low`
- List open items, or all items including completed ones
- Mark an item done
- Delete a single item
- Clear all items with confirmation unless `--yes` is provided

The README is concise and matches the current implementation: see `/README.md` for the user-facing command examples.

## How the app is organized
- `/todo.py` contains the entire CLI, persistence helpers, sorting, and output formatting
- `/tests/test_todo.py` contains behavior tests that define the expected command outcomes
- `/pyproject.toml` defines dependencies and test configuration
- `/uv.lock` records pinned dependency resolution for `uv`

## Core behavior map
- Persistence: `.todos.sqlite3` (SQLite) is read and written in the current directory
- IDs: new items get the next integer ID based on the current contents
- Priority ordering: `high` first, then `normal`, then `low`
- Visibility: default `list` hides completed items; `list --all` includes them
- Error handling: invalid `.todos.sqlite3` database exits with an error message

## Navigation
- [Architecture notes](architecture.md)
- [User workflows](workflows.md)
- [Testing guide](testing.md)

## Change guidance for future agents
When changing behavior in this repo:
1. Update the CLI implementation in `todo.py`.
2. Adjust or extend `tests/test_todo.py` to describe the new expected behavior.
3. Keep the `.todos.sqlite3` schema and format stable unless you also update the load/save logic and the docs.
4. Re-check command output formatting, because the project intentionally uses Rich styling in console messages and the table view.

## Source references
- `/todo.py`
- `/tests/test_todo.py`
- `/README.md`
- `/pyproject.toml`
