# Architecture Notes

This project is intentionally small: a single-file Typer CLI with a SQLite database as its only persistence layer.
That simplicity is a feature. Most changes should stay localized to `todo.py` and the tests.

## Runtime structure
`todo.py` defines:
- a `typer.Typer` application object
- a `Priority` enum with values `high`, `normal`, `low`
- a constant `TODO_DB = Path(".todos.sqlite3")`
- helper functions for database connection, initialization, loading, saving, sorting, and searching todo items
- five commands: `add`, `list`, `done`, `delete`, `clear`

The file ends with the standard `if __name__ == "__main__": app()` entrypoint, so it can be run directly with Python or through `uv run`.

## Persistence model
The storage format is a SQLite database in `.todos.sqlite3`, stored in the current working directory.
Each item currently has these fields:
- `id`: integer (primary key)
- `title`: text
- `done`: integer (0 or 1, with a CHECK constraint)
- `priority`: text matching the enum values

The database is initialized lazily via `init_db()` on every read and write, creating the `todos` table with `CREATE TABLE IF NOT EXISTS`.

Important behavior:
- Missing file means an empty todo list (the connection and table creation happen on first write)
- A corrupted or unreadable database causes a red error message and exit code 1
- IDs are assigned by scanning existing items and using `max(id) + 1`
- `save_todos()` works by deleting all rows and re-inserting the full list

## Command behavior
### `add`
Creates a new item with `done: False` and the selected priority.

### `list`
Filters out completed items unless `--all` is set, then sorts by priority and ID.
Output is rendered as a Rich table with status and styled priority labels.

### `done`
Marks a matching item as completed.
If the ID is missing, the command prints an error and exits non-zero.

### `delete`
Removes the matching item from storage.
If the ID is missing, the command prints an error and exits non-zero.

### `clear`
Empties all items.
Without `--yes`, the command asks for confirmation using `typer.confirm`.

## Validation and safety notes
- Priority is a `StrEnum`, so Typer validates accepted values for the CLI option.
- `get_priority()` defensively falls back to `normal` if stored data contains an unexpected value.
- Output uses `rich.markup.escape()` so titles are rendered safely in terminal markup.

## Why this architecture exists
The project is a sample CLI, so the code favors readability and directness over abstraction.
There is no service layer, ORM, or package split yet, which keeps the command behavior easy to inspect and test.

## Good places to extend
If the repo grows, likely extension points are:
- adding new commands in `todo.py`
- enriching the todo record structure and migration behavior
- splitting helpers into a module if persistence logic grows
- adding tests for edge cases around database corruption, duplicate IDs, and new command flags

## Source references
- `/todo.py`
- `/tests/test_todo.py`
- `/pyproject.toml`
