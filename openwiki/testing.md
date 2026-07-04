# Testing Guidance

## Current test coverage
The repository has one test module: `tests/test_todo.py`.

The tests cover:
- adding a task with an explicit priority
- defaulting to normal priority
- sorting list output by priority
- hiding done items from the default list
- deleting tasks
- rejecting invalid priority values

## How the tests work
The tests use `typer.testing.CliRunner` to invoke the app in-process.

They monkeypatch `todo.TODO_DB` to point at a temporary path, which keeps the test suite isolated from the real working directory.

A `read_todos` helper function in the test module reads the SQLite database directly using `sqlite3` to assert on stored state.

That means tests are documenting an important behavior choice: the storage path is a module constant and is easy to override in tests.

## What to verify when changing behavior
If you change any of these, update or extend the tests:
- command names or arguments
- output text or Rich formatting assumptions
- SQL column names
- sorting behavior
- error handling for missing or invalid data
- confirmation behavior for `clear`

## Practical validation checklist
For CLI changes, validate both behavior and storage:
1. run the test suite
2. manually invoke the command under `uv run todo.py ...`
3. inspect the resulting `.todos.sqlite3`
4. confirm non-zero exit codes for failure cases when relevant

## Notes for future agents
The tests are intentionally behavior-focused rather than unit-testing every helper. If the project grows, that could split into:
- command-level tests for CLI behavior
- helper-level tests for sorting and parsing logic
- integration tests for filesystem state
