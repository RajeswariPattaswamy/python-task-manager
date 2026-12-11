# Python Task Manager

A small task manager with a dependency-free Python command-line interface and an optional Django web app. The web app uses Django's ORM and SQLite, with a navy-and-silver interface.

## What it does

- Add tasks with validated, trimmed titles.
- View a live progress dashboard and polished task list.
- Toggle tasks between active and complete.
- Search tasks by title.
- Delete individual tasks or clear all completed tasks.
- Persist task data as JSON.
- Load saved tasks when the application starts.
- Reject malformed task data and duplicate task IDs rather than silently accepting corrupt state.

## Run the command-line app

Requires Python 3.11 or newer. The CLI uses only the Python standard library.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m task_app
```

You can also use the top-level script:

```powershell
python task_manager.py
```

The application stores data in `tasks.json` in the project directory. That personal runtime data file is excluded from version control.

## Run the Django web app

The web app stores its tasks in `db.sqlite3`, independently from the CLI's `tasks.json`. Existing CLI data is not automatically imported.

```sh
python -m venv .venv
```

Activate the virtual environment, then install Django and initialize the database:

```sh
python -m pip install -r requirements-django.txt
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. The web UI supports adding, searching, filtering, completing, deleting, and clearing tasks. It is intended for local use; do not expose Django's development server to the public internet.

## Run the tests

```powershell
python -m unittest test_task_manager -v
python manage.py test
```

GitHub Actions installs the optional Django dependency and runs both suites on Python 3.11, 3.12, and 3.13 for pushes to the main branch and pull requests targeting main.

## Architecture

```text
.
├── task_app/
│   ├── __init__.py    Package exports
│   ├── __main__.py    Package entry point
│   ├── cli.py         User interaction and menu
│   ├── manager.py     Task operations and application state
│   ├── models.py      Task domain model and validation
│   └── storage.py     JSON serialization and persistence
├── task_web/          Django project configuration
├── web_tasks/         Django task model, views, and templates
├── manage.py          Django management entry point
├── requirements-django.txt Optional web dependencies
├── .github/
│   └── workflows/
│       └── tests.yml  Continuous integration
├── task_manager.py    Script entry point
└── test_task_manager.py
```

The design keeps responsibilities distinct:

- **Model:** `Task` represents and validates an individual task.
- **Application logic:** `TaskManager` coordinates task operations and in-memory state.
- **Persistence:** the storage module reads and writes JSON.
- **Interface:** the CLI handles prompts, menu selection, and user-facing output.

## Engineering concepts demonstrated

- Python modules and packages
- Object-oriented design and dataclasses
- Input and domain validation
- JSON serialization and file I/O
- Unit testing with `unittest`
- Continuous integration with GitHub Actions

## Current design trade-offs

The CLI stores tasks in a local JSON file, while the Django web app stores its own tasks in SQLite. They are separate single-user interfaces and do not synchronize their task data. The local web app is not configured for public deployment or multi-user access.

Potential next steps include atomic file replacement, stronger persistence error handling, a repository interface, and integration tests around CLI behavior. These are intentionally presented as future work rather than existing capabilities.

## Project status

This is an educational project intended to demonstrate foundational Python application structure, testing, and maintainable separation of concerns across a CLI and a Django web app.
