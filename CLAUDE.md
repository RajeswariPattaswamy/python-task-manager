# Claude Code guidance

## Project overview

This is a dependency-free Python 3.11+ command-line task manager. Keep the existing separation between the domain model, task operations, JSON persistence, and CLI; avoid adding third-party dependencies unless the change requires them.

## Setup and verification

- Run the application with `python -m task_app` or `python task_manager.py`.
- Run the complete test suite with `python -m unittest discover -v`.
- Add or update focused `unittest` cases for behavior changes. Tests should use temporary directories for task files and must not modify the user's `tasks.json`.
- Keep compatibility with the Python 3.11, 3.12, and 3.13 versions exercised by GitHub Actions.

## Project structure

- `task_app/models.py`: `Task` model, validation, and serialization shape.
- `task_app/manager.py`: in-memory task operations and coordination with persistence.
- `task_app/storage.py`: JSON task-file loading and saving.
- `task_app/cli.py`: prompts, menu behavior, and user-facing output.
- `test_task_manager.py`: standard-library unit tests.

## Change expectations

- Preserve validation and explicit error behavior; malformed task data must not be silently ignored.
- Keep CLI output and behavior consistent unless the requested change requires otherwise.
- Do not commit runtime task data, generated files, or secrets.
- Update `README.md` when user-facing behavior, setup, or project structure changes.
