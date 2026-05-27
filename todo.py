from __future__ import annotations

import json
from enum import StrEnum
from pathlib import Path
from typing import Annotated, Any

import typer
from rich.console import Console
from rich.markup import escape
from rich.table import Table


class Priority(StrEnum):
    HIGH = "high"
    NORMAL = "normal"
    LOW = "low"


app = typer.Typer(help="A simple ToDo list CLI.")
console = Console()
TODO_FILE = Path(".todos.json")
PRIORITY_ORDER = {
    Priority.HIGH: 0,
    Priority.NORMAL: 1,
    Priority.LOW: 2,
}


def load_todos() -> list[dict[str, Any]]:
    if not TODO_FILE.exists():
        return []

    try:
        data = json.loads(TODO_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        console.print("[red]Could not read .todos.json. The file is invalid JSON.[/red]")
        raise typer.Exit(1) from None

    if not isinstance(data, list):
        console.print("[red]Could not read .todos.json. Expected a list.[/red]")
        raise typer.Exit(1)

    return data


def save_todos(todos: list[dict[str, Any]]) -> None:
    TODO_FILE.write_text(json.dumps(todos, indent=2), encoding="utf-8")


def next_id(todos: list[dict[str, Any]]) -> int:
    return max((int(todo["id"]) for todo in todos), default=0) + 1


def find_todo(todos: list[dict[str, Any]], todo_id: int) -> dict[str, Any] | None:
    return next((todo for todo in todos if todo["id"] == todo_id), None)


def get_priority(todo: dict[str, Any]) -> Priority:
    try:
        return Priority(todo.get("priority", Priority.NORMAL))
    except ValueError:
        return Priority.NORMAL


def priority_label(priority: Priority) -> str:
    labels = {
        Priority.HIGH: "[red]high[/red]",
        Priority.NORMAL: "[yellow]normal[/yellow]",
        Priority.LOW: "[green]low[/green]",
    }
    return labels[priority]


def sort_todos(todos: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(
        todos,
        key=lambda todo: (
            PRIORITY_ORDER[get_priority(todo)],
            int(todo["id"]),
        ),
    )


@app.command()
def add(
    title: Annotated[
        str,
        typer.Argument(help="Title of the ToDo item."),
    ],
    priority: Annotated[
        Priority,
        typer.Option("--priority", "-p", help="Priority: high, normal, or low."),
    ] = Priority.NORMAL,
) -> None:
    """Add a new ToDo item."""
    todos = load_todos()
    todo = {
        "id": next_id(todos),
        "title": title,
        "done": False,
        "priority": priority.value,
    }
    todos.append(todo)
    save_todos(todos)
    console.print(f"[green]Added[/green] #{todo['id']} ({priority.value}): {escape(title)}")


@app.command(name="list")
def list_todos(
    all_items: Annotated[
        bool,
        typer.Option("--all", "-a", help="Show completed items too."),
    ] = False,
) -> None:
    """Show ToDo items."""
    todos = load_todos()
    visible_todos = todos if all_items else [todo for todo in todos if not todo["done"]]
    visible_todos = sort_todos(visible_todos)

    if not visible_todos:
        console.print("[dim]No ToDo items found.[/dim]")
        return

    table = Table(title="ToDo List")
    table.add_column("ID", justify="right", style="cyan", no_wrap=True)
    table.add_column("Status", style="magenta")
    table.add_column("Priority")
    table.add_column("Title")

    for todo in visible_todos:
        priority = get_priority(todo)
        status = "[green]done[/green]" if todo["done"] else "[yellow]todo[/yellow]"
        title = escape(str(todo["title"]))
        title = f"[strike]{title}[/strike]" if todo["done"] else title
        table.add_row(str(todo["id"]), status, priority_label(priority), title)

    console.print(table)


@app.command()
def done(
    todo_id: Annotated[
        int,
        typer.Argument(help="ID of the ToDo item to mark as done."),
    ],
) -> None:
    """Mark a ToDo item as done."""
    todos = load_todos()
    todo = find_todo(todos, todo_id)

    if todo is None:
        console.print(f"[red]ToDo #{todo_id} was not found.[/red]")
        raise typer.Exit(1)

    todo["done"] = True
    save_todos(todos)
    console.print(f"[green]Done[/green] #{todo_id}: {escape(str(todo['title']))}")


@app.command()
def delete(
    todo_id: Annotated[
        int,
        typer.Argument(help="ID of the ToDo item to delete."),
    ],
) -> None:
    """Delete a ToDo item."""
    todos = load_todos()
    todo = find_todo(todos, todo_id)

    if todo is None:
        console.print(f"[red]ToDo #{todo_id} was not found.[/red]")
        raise typer.Exit(1)

    save_todos([item for item in todos if item["id"] != todo_id])
    console.print(f"[green]Deleted[/green] #{todo_id}: {escape(str(todo['title']))}")


@app.command()
def clear(
    yes: Annotated[
        bool,
        typer.Option("--yes", "-y", help="Skip confirmation."),
    ] = False,
) -> None:
    """Delete all ToDo items."""
    if not yes and not typer.confirm("Delete all ToDo items?"):
        console.print("[dim]Canceled.[/dim]")
        raise typer.Exit()

    save_todos([])
    console.print("[green]Cleared all ToDo items.[/green]")


if __name__ == "__main__":
    app()
