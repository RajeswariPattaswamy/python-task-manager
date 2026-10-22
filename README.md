# Task Manager

A beginner-friendly command-line task manager built with Python's standard
library. Tasks are loaded from and saved to `tasks.json` in the project folder.

## Run

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python task_manager.py
```

You can also run the application as a package:

```powershell
python -m task_app
```

Choose an option in the menu to add, list, or complete tasks. Tasks are saved
when you add one, mark one complete, or choose **Save tasks**.

## Run tests

The project uses only Python's standard library, so it has no packages to
install.

```powershell
python -m unittest -v
```

## Project structure

```text
task_app/
    __init__.py    Package exports
    __main__.py    Enables `python -m task_app`
    cli.py         Menu and user interaction
    manager.py     Task operations and application state
    models.py      Task data model
    storage.py     JSON file reading and writing
test_task_manager.py
task_manager.py   Simple script entry point
```

`Task` is a dataclass. `TaskManager` owns the in-memory task list and its
operations. The storage module converts task objects to and from JSON, while
the CLI module handles input and output.

## Git and GitHub

Initialize Git and make the first commit:

```powershell
git init
git add README.md .gitignore task_manager.py test_task_manager.py task_app .github
git status
git commit -m "Build modular task manager"
```

Create an empty repository on GitHub, then connect and push it (replace the
URL with the one GitHub gives you):

```powershell
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Your personal `tasks.json` and virtual environment are excluded from Git by
`.gitignore`. The explicit `git add` list keeps the other Python practice
lessons in this folder out of the task manager repository.

## Concepts to explore

- **Object-oriented programming:** `Task` holds task data; `TaskManager` groups
  operations and the in-memory task list.
- **Modules and packages:** `task_app` is a package whose modules separate the
  model, storage, manager, and command-line interface.
- **Data structures and algorithms:** tasks are kept in a list. Looking up a
  task by ID and finding the next ID each scan that list, so both take linear
  time as the list grows.
- **Debugging and testing:** run a focused test with
  `python -m unittest -v test_task_manager.TaskManagerTests.test_add_task_assigns_next_id_and_trims_title`.
- **Virtual environments and package management:** `.venv` keeps any
  project-specific packages isolated. This project uses only the standard
  library, so there are no third-party dependencies to install.
