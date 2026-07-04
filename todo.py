from __future__ import annotations

import sqlite3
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
TODO_DB = Path(".todos.sqlite3")
PRIORITY_ORDER = {
    Priority.HIGH: 0,
    Priority.NORMAL: 1,
    Priority.LOW: 2,
}


def connect_db() -> sqlite3.Connection:
    connection = sqlite3.connect(TODO_DB)
    connection.row_factory = sqlite3.Row
    return connection


def init_db(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            done INTEGER NOT NULL DEFAULT 0 CHECK (done IN (0, 1)),
            priority TEXT NOT NULL
        )
        """
    )


def load_todos() -> list[dict[str, Any]]:
    try:
        with connect_db() as connection:
            init_db(connection)
            rows = connection.execute(
                "SELECT id, title, done, priority FROM todos ORDER BY id"
            ).fetchall()
    except sqlite3.DatabaseError:
        console.print("[red]Could not read .todos.sqlite3. The database is invalid.[/red]")
        raise typer.Exit(1) from None

    return [
        {
            "id": int(row["id"]),
            "title": row["title"],
            "done": bool(row["done"]),
            "priority": row["priority"],
        }
        for row in rows
    ]


def save_todos(todos: list[dict[str, Any]]) -> None:
    try:
        with connect_db() as connection:
            init_db(connection)
            connection.execute("DELETE FROM todos")
            connection.executemany(
                """
                INSERT INTO todos (id, title, done, priority)
                VALUES (:id, :title, :done, :priority)
                """,
                [
                    {
                        "id": int(todo["id"]),
                        "title": str(todo["title"]),
                        "done": int(bool(todo["done"])),
                        "priority": str(todo["priority"]),
                    }
                    for todo in todos
                ],
            )
    except sqlite3.DatabaseError:
        console.print("[red]Could not write .todos.sqlite3.[/red]")
        raise typer.Exit(1) from None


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
