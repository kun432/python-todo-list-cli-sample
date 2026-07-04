# Workflows

This page captures the user-facing command flows that the current implementation supports.
Use it when changing CLI behavior or when you need to understand how the app is expected to behave from a user's point of view.

## Add a todo
Command:
```bash
uv run todo.py add "Task name" --priority high
```

Behavior:
- loads existing items from `.todos.sqlite3`
- assigns the next numeric ID
- stores the new item with `done = False`
- prints a confirmation message that includes the ID and priority

If `--priority` is omitted, the command uses `normal`.

## List todos
Command:
```bash
uv run todo.py list
uv run todo.py list --all
```

Behavior:
- `list` shows only unfinished items
- `list --all` includes completed items too
- items are sorted by priority, then by ID
- completed items appear with a done status and struck-through title

If there are no visible items, the CLI prints a dimmed empty-state message instead of a table.

## Mark a todo done
Command:
```bash
uv run todo.py done 1
```

Behavior:
- looks up the item by ID
- sets `done` to `True`
- saves the updated list
- prints a success message

If the item does not exist, the command prints a red error and exits with a non-zero status.

## Delete a todo
Command:
```bash
uv run todo.py delete 1
```

Behavior:
- looks up the item by ID
- removes it from the saved list
- prints a success message

Missing IDs are treated as an error.

## Clear all todos
Command:
```bash
uv run todo.py clear --yes
```

Behavior:
- without `--yes`, asks for confirmation
- with `--yes`, skips confirmation and deletes every item
- prints a final confirmation message

## Storage and working directory implications
Because storage is relative to the current working directory, the same command can operate on different `.todos.sqlite3` databases depending on where it is run.
That is an intentional behavior to keep the app lightweight, but it is important to remember in tests and when debugging.

## Source references
- `/README.md`
- `/todo.py`
- `/tests/test_todo.py`

