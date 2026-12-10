import os
import time
import FreeSimpleGUI as sg

import base_functions
import core


def open_compress_modal():
    modal_layout = [
        [sg.Text("Назва архіву:")],
        [sg.Input(default_text="todos", key="archive_name")],
        [sg.Button("Створити архів", key="create"), sg.Button("Відміна", key="cancel")],
    ]
    modal_window = sg.Window("Створення архіву", modal_layout, modal=True)
    try:
        while True:
            event, values = modal_window.read()
            if event in (sg.WINDOW_CLOSED, "cancel"):
                return None
            elif event == "create":
                name = values["archive_name"].strip()
                if not name:
                    sg.popup("Введіть назву архіву")
                    continue
                return name
    finally:
        modal_window.close()


def main():
    os.makedirs("data", exist_ok=True)
    if not os.path.exists(base_functions.FILEPATH):
        with open(base_functions.FILEPATH, "w", encoding="utf-8"):
            pass

    todos = base_functions.view_todos()

    layout = [
        [sg.Text(time.strftime("%d.%m.%Y %H:%M:%S"), key="clock")],
        [sg.Text("Введіть тудушку:")],
        [sg.Input(key="new_todo"), sg.Button("Додати", key="add")],
        [sg.Listbox(values=todos, size=(40, 10), key="todo_list", enable_events=True)],
        [
            sg.Button("Редагувати", key="edit"),
            sg.Button("Завершити", key="complete"),
            sg.Button("Вихід", key="exit"),
        ],
        [sg.Button("Архівувати", key="compress")],
        [sg.Button("Друк PDF", key="print_pdf")],

    ]

    window = sg.Window("Тудушки", layout)

    while True:
        event, values = window.read(timeout=200)
        
        if event != sg.TIMEOUT_EVENT:
            print(event, values)
        window["clock"].update(value=time.strftime("%d.%m.%Y %H:%M:%S"))
        if event in (sg.WINDOW_CLOSED, "exit"):
            break
        elif event == "add":
            new_todo = values["new_todo"].strip()
            if not new_todo:
                sg.popup_error("Введіть тудушку")
                continue
            core.add_todo(todos, new_todo)
            window["todo_list"].update(values=todos)
            window["new_todo"].update(value="")
        elif event == "todo_list":
            indexes = window["todo_list"].get_indexes()
            if indexes:
                window["new_todo"].update(value=todos[indexes[0]])
        elif event == "edit":
            indexes = window["todo_list"].get_indexes()
            if not indexes:
                sg.popup_error("Виберіть справу для зміни")
                continue
            new_todo = values["new_todo"].strip()
            if not new_todo:
                sg.popup_error("Введіть нову тудушку")
                continue
            number = indexes[0] + 1
            core.edit_todo(todos, number, new_todo)
            window["todo_list"].update(values=todos)
            window["new_todo"].update(value="")
        elif event == "complete":
            indexes = window["todo_list"].get_indexes()
            if not indexes:
                sg.popup_error("Виберіть справу для завершення")
                continue
            number = indexes[0] + 1
            core.complete_todo(todos, number)
            window["todo_list"].update(values=todos)
            window["new_todo"].update(value="")
        elif event == "compress":
            archive_name = open_compress_modal()
            if archive_name is not None:
                try:
                    archive_path = core.make_archive(archive_name)
                except (ValueError, OSError) as error:
                    sg.popup_error(str(error))
                else:
                    sg.popup("Архів створено:", str(archive_path))
        elif event == "print_pdf":
            try:
                pdf_path = core.print_todos_pdf(todos)
            except OSError as error:
                sg.popup_error(f"Помилка збереження PDF: {error}")
            else:
                sg.popup("PDF створено:", str(pdf_path))


    window.close()


if __name__ == "__main__":
    main()
