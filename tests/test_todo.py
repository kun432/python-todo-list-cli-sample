import json

import todo
from typer.testing import CliRunner


runner = CliRunner()


def read_todos(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_add_saves_todo_with_priority(tmp_path, monkeypatch):
    todo_file = tmp_path / ".todos.json"
    monkeypatch.setattr(todo, "TODO_FILE", todo_file)

    result = runner.invoke(
        todo.app,
        ["add", "Buy milk", "--priority", "high"],
    )

    assert result.exit_code == 0
    assert "Added #1 (high): Buy milk" in result.output
    assert read_todos(todo_file) == [
        {
            "id": 1,
            "title": "Buy milk",
            "done": False,
            "priority": "high",
        }
    ]


def test_add_uses_normal_priority_by_default(tmp_path, monkeypatch):
    todo_file = tmp_path / ".todos.json"
    monkeypatch.setattr(todo, "TODO_FILE", todo_file)

    result = runner.invoke(todo.app, ["add", "Write notes"])

    assert result.exit_code == 0
    assert read_todos(todo_file)[0]["priority"] == "normal"


def test_list_sorts_by_priority(tmp_path, monkeypatch):
    todo_file = tmp_path / ".todos.json"
    monkeypatch.setattr(todo, "TODO_FILE", todo_file)

    runner.invoke(todo.app, ["add", "Low task", "--priority", "low"])
    runner.invoke(todo.app, ["add", "High task", "--priority", "high"])
    runner.invoke(todo.app, ["add", "Normal task"])

    result = runner.invoke(todo.app, ["list"])

    assert result.exit_code == 0
    assert result.output.index("High task") < result.output.index("Normal task")
    assert result.output.index("Normal task") < result.output.index("Low task")


def test_done_hides_item_from_default_list(tmp_path, monkeypatch):
    todo_file = tmp_path / ".todos.json"
    monkeypatch.setattr(todo, "TODO_FILE", todo_file)

    runner.invoke(todo.app, ["add", "First task"])
    runner.invoke(todo.app, ["add", "Second task"])

    done_result = runner.invoke(todo.app, ["done", "1"])
    list_result = runner.invoke(todo.app, ["list"])
    list_all_result = runner.invoke(todo.app, ["list", "--all"])

    assert done_result.exit_code == 0
    assert read_todos(todo_file)[0]["done"] is True
    assert "First task" not in list_result.output
    assert "Second task" in list_result.output
    assert "First task" in list_all_result.output


def test_delete_removes_todo(tmp_path, monkeypatch):
    todo_file = tmp_path / ".todos.json"
    monkeypatch.setattr(todo, "TODO_FILE", todo_file)

    runner.invoke(todo.app, ["add", "Keep"])
    runner.invoke(todo.app, ["add", "Delete me"])

    result = runner.invoke(todo.app, ["delete", "2"])

    assert result.exit_code == 0
    assert [item["title"] for item in read_todos(todo_file)] == ["Keep"]


def test_invalid_priority_fails(tmp_path, monkeypatch):
    todo_file = tmp_path / ".todos.json"
    monkeypatch.setattr(todo, "TODO_FILE", todo_file)

    result = runner.invoke(
        todo.app,
        ["add", "Bad priority", "--priority", "urgent"],
    )

    assert result.exit_code != 0
    assert not todo_file.exists()
