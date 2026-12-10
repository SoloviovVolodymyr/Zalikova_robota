import os
import argparse
import sys
import base_functions
import commands
import click
import typer



def repl():
    todos = base_functions.view_todos()
    while True:
        user_action = input("Введіть допомога, для довідки: ")
        if not commands.dispatch(todos, user_action):
            break

def build_parser():
    parser = argparse.ArgumentParser(
        prog="python cli.py", description="Todo: діалог або команда під час запуску."
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("show", help="Показати список")
    p_add = sub.add_parser("add", help="Додати тудушку")
    p_add.add_argument("text", nargs="+", help="Текст тудушки (одне або більше слів)")
    p_edit = sub.add_parser("edit", help="Редагувати тудушку")
    p_edit.add_argument("number", type=int, help="Номер тудушки (1..n)")
    p_complete = sub.add_parser("complete", help="Завершити тудушку")
    p_complete.add_argument("number", type=int, help="Номер тудушки (1..n)")
    sub.add_parser("count", help="Порахувати справи")
    sub.add_parser("clear", help="Очистити список")
    sub.add_parser("backup", help="Створити резервну копію")
    sub.add_parser("repl", help="Запустити діалог")
    return parser

@click.group(help="Ті самі справи через Click.")
def click_cli():
    pass


@click_cli.command("show")
def click_show():
    commands.dispatch(base_functions.get_todos(), "show")


@click_cli.command("add")
@click.argument("text", nargs=-1, required=True)
def click_add(text):
    text = " ".join(text)
    commands.dispatch(base_functions.get_todos(), f"add {text}")


@click_cli.command("edit")
@click.argument("number", type=int)
def click_edit(number):
    commands.dispatch(base_functions.get_todos(), f"edit {number}")


@click_cli.command("complete")
@click.argument("number", type=int)
def click_complete(number):
    commands.dispatch(base_functions.get_todos(), f"complete {number}")


@click_cli.command("count")
def click_count():
    commands.dispatch(base_functions.get_todos(), "count")


@click_cli.command("clear")
def click_clear():
    commands.dispatch(base_functions.get_todos(), "clear")


@click_cli.command("backup")
def click_backup():
    commands.dispatch(base_functions.get_todos(), "backup")


@click_cli.command("repl")
def click_repl():
    repl()


typer_app = typer.Typer(help="Ті самі справи через Typer")


@typer_app.command("show")
def typer_show():
    commands.dispatch(base_functions.get_todos(), "show")


@typer_app.command("add")
def typer_add(text: list[str]):
    text = " ".join(text)
    commands.dispatch(base_functions.get_todos(), f"add {text}")


@typer_app.command("edit")
def typer_edit(number: int):
    commands.dispatch(base_functions.get_todos(), f"edit {number}")


@typer_app.command("complete")
def typer_complete(number: int):
    commands.dispatch(base_functions.get_todos(), f"complete {number}")


@typer_app.command("count")
def typer_count():
    commands.dispatch(base_functions.get_todos(), "count")


@typer_app.command("clear")
def typer_clear():
    commands.dispatch(base_functions.get_todos(), "clear")


@typer_app.command("backup")
def typer_backup():
    commands.dispatch(base_functions.get_todos(), "backup")


@typer_app.command("repl")
def typer_repl():
    repl()

def main():
    os.makedirs("data", exist_ok = True)
    if not os.path.exists(base_functions.FILEPATH):
        with open(base_functions.FILEPATH, "w", encoding="utf-8"):
            pass

    repl()

if __name__ == "__main__":
    main()

