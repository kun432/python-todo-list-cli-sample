# python-todo-list-cli-sample

[Typer](https://typer.tiangolo.com/) と [Rich](https://rich.readthedocs.io/) を使った、
シンプルなコマンドラインToDoリストアプリです。

## 使い方

`uv`でコマンドを実行します。

```bash
uv run todo.py add "タスク名" --priority high
uv run todo.py list
uv run todo.py list --all
uv run todo.py done 1
uv run todo.py delete 1
uv run todo.py clear --yes
```

`--priority`には`high`、`normal`、`low`を指定できます。省略した場合は`normal`です。
`list`ではpriorityの高い順に表示されます。

ToDoはカレントディレクトリの`.todos.sqlite3`に保存されます。
