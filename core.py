import zipfile
from datetime import datetime
from pathlib import Path

import base_functions

from printer import Printer


def print_todos_pdf(todos, filename: str | None = None, output_dir: str = "data/exports"):
    service = Printer(output_dir=output_dir)
    return service.export_to_pdf(todos, filename=filename)


def add_todo(todos, todo):
    if not todo:
        print("\tВведіть тудушку")
        return True
    todos.append(todo)
    base_functions.write_todos(todos)
    return True

def edit_todo(todos, number, new_text):
    if number < 1 or number > len(todos):
        raise IndexError
    if not new_text:
        raise ValueError("Порожній текст")
    todos[number - 1] = new_text
    base_functions.write_todos(todos)

def complete_todo(todos, todo_number):
    todo_number = int(todo_number)
    if todo_number < 1 or todo_number > len(todos):
        raise IndexError
    todos.pop(todo_number - 1)
    base_functions.write_todos(todos)
    return True

def make_archive(name):
    name = name.strip()
    if not name or name in (".", "..") or "/" in name or "\\" in name:
        raise ValueError("Неправильне ім'я архіву")
    source = Path(base_functions.FILEPATH)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    destination = Path(f"{name}-{timestamp}.zip")
    with zipfile.ZipFile(destination, "x", compression = zipfile.ZIP_DEFLATED) as archive:
        archive.write(source, arcname=source.name)
    return destination