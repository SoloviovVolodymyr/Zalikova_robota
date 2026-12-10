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
        prog="python cli.py", 
        description="Todo: діалог або команда під час запуску."
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("show", help="Показати список")

    p_add = sub.add_parser("add", help="Додати тудушку")
    p_add.add_argument("text", nargs="+", help="Текст тудушки (одне або більше слів)")
    
    p_edit = sub.add_parser("edit", help="Редагувати тудушку")
    p_edit.add_argument("number", type=int, help="Номер тудушки (1..n)")
    
    p_complete = sub.add_parser("complete", help="Завершити тудушку")
    p_complete.add_argument("number", type=int, help="Номер тудушки (1..n)")
    
    p_print = sub.add_parser("print", help="Зробити PDF зі списком справ")
    p_print.add_argument("filename", nargs="?", default=None, help="Назва PDF-файлу (необов'язково)")
    
    sub.add_parser("repl", help="Запустити діалог")
    return parser

def run_from_args(args):
    if args.command == "repl":
        repl()
        return

    todos = base_functions.view_todos()
    if args.command == "show":
        commands.dispatch(todos, "показати")
    elif args.command == "add":
        commands.dispatch(todos, f"додати {' '.join(args.text)}")
    elif args.command == "edit":
        commands.dispatch(todos, f"змінити {args.number}")
    elif args.command == "complete":
        commands.dispatch(todos, f"завершити {args.number}")
    elif args.command == "print":
        commands.dispatch(todos, f"друк {args.filename}".strip())



@click.group(help="Ті самі справи через Click.")
def click_cli():
    pass


@click_cli.command("show")
def click_show():
    commands.dispatch(base_functions.view_todos(), "показати")


@click_cli.command("add")
@click.argument("text", nargs=-1, required=True)
def click_add(text):
    text = " ".join(text)
    commands.dispatch(base_functions.view_todos(), f"додати {text}")


@click_cli.command("edit")
@click.argument("number", type=int)
def click_edit(number):
    commands.dispatch(base_functions.view_todos(), f"змінити {number}")


@click_cli.command("complete")
@click.argument("number", type=int)
def click_complete(number):
    commands.dispatch(base_functions.view_todos(), f"завершити {number}")

@click_cli.command("print")
@click.argument("filename", required=False, default="")
def click_print(filename):
    commands.dispatch(base_functions.view_todos(), f"друк {filename}".strip())

@click_cli.command("repl")
def click_repl():
    repl()


typer_app = typer.Typer(help="Ті самі справи через Typer")


@typer_app.command("show")
def typer_show():
    commands.dispatch(base_functions.view_todos(), "показати")


@typer_app.command("add")
def typer_add(text: list[str]):
    text = " ".join(text)
    commands.dispatch(base_functions.view_todos(), f"додати {text}")


@typer_app.command("edit")
def typer_edit(number: int):
    commands.dispatch(base_functions.view_todos(), f"змінити {number}")


@typer_app.command("complete")
def typer_complete(number: int):
    commands.dispatch(base_functions.view_todos(), f"завершити {number}")

@typer_app.command("print")
def typer_print(filename: str = typer.Argument("", help="Назва PDF-файлу")):
    commands.dispatch(base_functions.view_todos(), f"друк {filename}".strip())


@typer_app.command("repl")
def typer_repl():
    repl()

def main():
    os.makedirs("data", exist_ok = True)
    if not os.path.exists(base_functions.FILEPATH):
        with open(base_functions.FILEPATH, "w", encoding="utf-8"):
            pass

    if len(sys.argv) == 1:
        repl()
        return

    if sys.argv[1] == "click":
        click_cli(args=sys.argv[2:], prog_name="python interface.py click")
        return

    if sys.argv[1] == "typer":
        typer_app(args=sys.argv[2:], prog_name="python interface.py typer")
        return

    parser = build_parser()
    args = parser.parse_args()
    run_from_args(args)

if __name__ == "__main__":
    main()

