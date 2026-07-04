import sqlite3

import todo
from typer.testing import CliRunner


runner = CliRunner()


def read_todos(path):
    with sqlite3.connect(path) as connection:
        rows = connection.execute(
            "SELECT id, title, done, priority FROM todos ORDER BY id"
        ).fetchall()

    return [
        {
            "id": row[0],
            "title": row[1],
            "done": bool(row[2]),
            "priority": row[3],
        }
        for row in rows
    ]


def test_add_saves_todo_with_priority(tmp_path, monkeypatch):
    todo_db = tmp_path / ".todos.sqlite3"
    monkeypatch.setattr(todo, "TODO_DB", todo_db)

    result = runner.invoke(
        todo.app,
        ["add", "Buy milk", "--priority", "high"],
    )

    assert result.exit_code == 0
    assert "Added #1 (high): Buy milk" in result.output
    assert read_todos(todo_db) == [
        {
            "id": 1,
            "title": "Buy milk",
            "done": False,
            "priority": "high",
        }
    ]


def test_add_uses_normal_priority_by_default(tmp_path, monkeypatch):
    todo_db = tmp_path / ".todos.sqlite3"
    monkeypatch.setattr(todo, "TODO_DB", todo_db)

    result = runner.invoke(todo.app, ["add", "Write notes"])

    assert result.exit_code == 0
    assert read_todos(todo_db)[0]["priority"] == "normal"


def test_list_sorts_by_priority(tmp_path, monkeypatch):
    todo_db = tmp_path / ".todos.sqlite3"
    monkeypatch.setattr(todo, "TODO_DB", todo_db)

    runner.invoke(todo.app, ["add", "Low task", "--priority", "low"])
    runner.invoke(todo.app, ["add", "High task", "--priority", "high"])
    runner.invoke(todo.app, ["add", "Normal task"])

    result = runner.invoke(todo.app, ["list"])

    assert result.exit_code == 0
    assert result.output.index("High task") < result.output.index("Normal task")
    assert result.output.index("Normal task") < result.output.index("Low task")


def test_done_hides_item_from_default_list(tmp_path, monkeypatch):
    todo_db = tmp_path / ".todos.sqlite3"
    monkeypatch.setattr(todo, "TODO_DB", todo_db)

    runner.invoke(todo.app, ["add", "First task"])
    runner.invoke(todo.app, ["add", "Second task"])

    done_result = runner.invoke(todo.app, ["done", "1"])
    list_result = runner.invoke(todo.app, ["list"])
    list_all_result = runner.invoke(todo.app, ["list", "--all"])

    assert done_result.exit_code == 0
    assert read_todos(todo_db)[0]["done"] is True
    assert "First task" not in list_result.output
    assert "Second task" in list_result.output
    assert "First task" in list_all_result.output


def test_delete_removes_todo(tmp_path, monkeypatch):
    todo_db = tmp_path / ".todos.sqlite3"
    monkeypatch.setattr(todo, "TODO_DB", todo_db)

    runner.invoke(todo.app, ["add", "Keep"])
    runner.invoke(todo.app, ["add", "Delete me"])

    result = runner.invoke(todo.app, ["delete", "2"])

    assert result.exit_code == 0
    assert [item["title"] for item in read_todos(todo_db)] == ["Keep"]


def test_invalid_priority_fails(tmp_path, monkeypatch):
    todo_db = tmp_path / ".todos.sqlite3"
    monkeypatch.setattr(todo, "TODO_DB", todo_db)

    result = runner.invoke(
        todo.app,
        ["add", "Bad priority", "--priority", "urgent"],
    )

    assert result.exit_code != 0
    assert not todo_db.exists()
