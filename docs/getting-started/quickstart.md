---
description: "Launch Python Task Manager and complete your first task workflow."
---

# Quickstart

This guide takes you from the project directory to your first saved task.

## 1. Launch the application

From the repository root, run:

```bash
python -m task_app
```

You can also launch the top-level script:

```bash
python task_manager.py
```

## 2. Add a task

Choose option `1` and enter a non-empty task description. The application trims leading and trailing whitespace and assigns the next available integer ID.

## 3. View your tasks

Choose option `2` to display all tasks. The overview shows total, active, and completed counts plus a completion percentage.

## 4. Complete a task

Choose option `3`, then enter the task ID. Selecting the same task again reopens it.

## 5. Exit

Choose option `5` to exit. Changes made through the normal add, toggle, delete, and clear-completed actions are saved as part of those operations. Option `4` also saves the current task list explicitly.

## Where is my data?

The CLI writes task data to `tasks.json` in the repository root. The file is created when the application saves tasks and is excluded from Git by `.gitignore`.

For the complete menu reference, see the [user guide](../user-guide.md).
