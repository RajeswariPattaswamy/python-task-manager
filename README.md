# Python Task Manager

A small command-line task manager built with Python's standard library. It demonstrates how to separate a Python application into a domain model, business logic, persistence, and a command-line interface.

## What it does

- Add tasks with validated, trimmed titles.
- View a live progress dashboard and polished task list.
- Toggle tasks between active and complete.
- Search tasks by title.
- Delete individual tasks or clear all completed tasks.
- Persist task data as JSON.
- Load saved tasks when the application starts.
- Reject malformed task data and duplicate task IDs rather than silently accepting corrupt state.

## Run locally

Requires Python 3.11 or newer. No third-party packages are required.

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

This project intentionally favors a simple, dependency-free implementation over a production service architecture. Tasks are stored in a local JSON file, and task lookup / next-ID calculation scan the in-memory list. This is appropriate for a small single-user CLI, but it is not designed for concurrent writers, multi-user access, or large datasets.

Potential next steps include atomic file replacement, stronger persistence error handling, a repository interface, and integration tests around CLI behavior. These are intentionally presented as future work rather than existing capabilities.

## Optional Google Calendar integration

The core CLI remains dependency-free. To enable calendar features, install the optional packages:

~~~powershell
python -m pip install -r requirements-calendar.txt
~~~

Configure a Google Cloud OAuth 2.0 Desktop client, enable the Google Calendar API, and set the path to its downloaded JSON file:

~~~powershell
$env:GOOGLE_CALENDAR_CREDENTIALS_FILE = "$PWD/.secrets/google-oauth-client.json"
python -m task_app
~~~

The CLI adds options to schedule or reschedule a task, list upcoming events, and remove a linked event. The first calendar action opens a browser for OAuth authorization. OAuth credentials, tokens, and local task-to-event mappings are excluded from Git.

See [Google Calendar integration setup](docs/integrations/calendar.md) for the complete configuration and security guidance. The integration is optional and only targets the primary Google Calendar; it does not run background synchronization.

## Project status

This is an educational project intended to demonstrate foundational Python application structure, testing, and maintainable separation of concerns.
