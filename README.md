# Python Task Manager

A small command-line task manager built with Python's standard library, with optional Gmail daily-summary delivery. It demonstrates how to separate a Python application into a domain model, business logic, persistence, and a command-line interface.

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

Requires Python 3.11 or newer. The task manager itself has no third-party dependencies. Optional Gmail support requires the packages in `requirements-gmail.txt`.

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

## Optional Gmail daily summary

The Gmail integration sends a daily email containing counts of active and completed tasks and the titles of active tasks. It sends to the address you provide with `--recipient` or `GMAIL_RECIPIENT`; this can be the Gmail account authorizing the application. Gmail access uses Google's OAuth flow and the minimum `gmail.send` permission; no Gmail password is needed.

1. In Google Cloud Console, create a project, enable the Gmail API, configure the OAuth consent screen, and create an OAuth client ID for a **Desktop app**. Add your account as a test user if the consent screen is in testing mode. Google may expire refresh tokens after seven days while an external OAuth app with Gmail scopes is in testing; for uninterrupted daily delivery, publish the consent screen to production for your own use. An unverified app may show an authorization warning, and should not be distributed to others without completing Google's verification requirements.
2. Download the OAuth client JSON file and keep it outside this repository. Install the optional dependencies:

   ```sh
   python -m pip install -r requirements-gmail.txt
   ```

3. Run the sender once interactively to authorize Gmail and store a refresh token in your home directory:

   ```sh
   python -m task_app.gmail_summary --credentials /path/to/client_secret.json --recipient you@gmail.com
   ```

   On Windows, use the path to your downloaded JSON file, for example `C:\Users\you\Downloads\client_secret.json`. You can also set `GOOGLE_OAUTH_CLIENT_FILE` instead of passing `--credentials`. OAuth tokens are stored under `~/.config/python-task-manager/token.json`; the credentials and token filenames are ignored by Git if placed in the repository by mistake.

4. Schedule `python -m task_app.gmail_summary` to run daily at **9:00 AM local time** using your operating system's scheduler. On Linux/macOS, for example, add a cron entry (replace the paths with your own):

   ```cron
   0 9 * * * cd /path/to/python-task-manager && GOOGLE_OAUTH_CLIENT_FILE=/path/to/client_secret.json GMAIL_RECIPIENT=you@gmail.com /path/to/python-task-manager/.venv/bin/python -m task_app.gmail_summary
   ```

   On Windows, create a daily 9:00 AM task in Task Scheduler with program `python`, arguments `-m task_app.gmail_summary --credentials C:\path\to\client_secret.json --recipient you@gmail.com`, and the repository directory as **Start in**. Keep the computer on or configure it to wake for the task. The scheduler uses the computer's local timezone.

The scheduled job reads the same local `tasks.json` as the CLI. Keep the OAuth client file and token private, and do not commit them. Gmail delivery requires Google account authorization and is not run by GitHub Actions.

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
│   ├── gmail_summary.py Optional Gmail summary sender
│   ├── manager.py     Task operations and application state
│   ├── models.py      Task domain model and validation
│   └── storage.py     JSON serialization and persistence
├── .github/
│   └── workflows/
│       └── tests.yml  Continuous integration
├── task_manager.py    Script entry point
├── requirements-gmail.txt Optional Gmail API dependencies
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

## Project status

This is an educational project intended to demonstrate foundational Python application structure, testing, and maintainable separation of concerns.
