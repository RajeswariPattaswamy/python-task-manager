# Python Task Manager

A small command-line task manager built with Python's standard library. It demonstrates how to separate a Python application into a domain model, business logic, persistence, and a command-line interface.

## What it does

- Add tasks with validated, trimmed titles.
- View a live progress dashboard and polished task list.
- Toggle tasks between active and complete.
- Rename existing tasks.
- Set a priority (low, normal, high); the task list shows high-priority active tasks first.
- Search tasks by title.
- Delete individual tasks or clear all completed tasks.
- Persist task data as JSON, written atomically so an interrupted save cannot corrupt the file.
- Load saved tasks when the application starts.
- Reject malformed task data and duplicate task IDs rather than silently accepting corrupt state.

## Run locally

Requires Python 3.11 or newer. No third-party packages are required.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m task_app
```

Or install it as a command and run `taskspace` from anywhere:

```powershell
pip install .
taskspace
```

You can also use the top-level script:

```powershell
python task_manager.py
```

The application stores data in `tasks.json` in the project directory. That personal runtime data file is excluded from version control. To keep tasks somewhere else, set the `TASKS_FILE` environment variable to a file path before starting the app.

## Run the tests

```powershell
python -m unittest discover -v
```

GitHub Actions runs the unit test suite on Python 3.11, 3.12, and 3.13 for pushes to the main branch and pull requests targeting main.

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
├── .github/
│   └── workflows/
│       └── tests.yml  Continuous integration
├── task_manager.py    Script entry point
├── test_task_manager.py  Unit tests for the model, manager and storage
└── test_cli.py        Integration tests that drive the menu end to end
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
- CLI integration testing with `unittest.mock`
- Atomic file writes with `os.replace`
- Continuous integration with GitHub Actions

## Current design trade-offs

This project intentionally favors a simple, dependency-free implementation over a production service architecture. Tasks are stored in a local JSON file, and task lookup / next-ID calculation scan the in-memory list. This is appropriate for a small single-user CLI, but it is not designed for concurrent writers, multi-user access, or large datasets.

Saves are atomic: data is written to a temporary file and then swapped into place. The CLI is covered by integration tests that script user input.

Potential next steps include stronger persistence error handling, a repository interface, and due dates for tasks. These are intentionally presented as future work rather than existing capabilities.

## Project status

This is an educational project intended to demonstrate foundational Python application structure, testing, and maintainable separation of concerns.
