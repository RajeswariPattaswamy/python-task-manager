---
description: "Understand the modules and runtime flow of Python Task Manager."
---

# Architecture overview

## Scope

The default-branch application is a small, single-user command-line program. It separates user interaction, task operations, domain validation, and file persistence.

## Runtime flow

```mermaid
flowchart TD
    User[User] --> CLI[CLI: task_app/cli.py]
    CLI --> Manager[TaskManager: task_app/manager.py]
    Manager --> Model[Task model: task_app/models.py]
    Manager --> Storage[JSON storage: task_app/storage.py]
    Storage --> File[(tasks.json)]
```

## Component responsibilities

| Component | Responsibility |
|---|---|
| `task_app/cli.py` | Prompts, menu handling, terminal output, and user-facing error messages. |
| `task_app/manager.py` | In-memory task operations and coordination with persistence. |
| `task_app/models.py` | Task data structure, validation, and dictionary conversion. |
| `task_app/storage.py` | JSON file loading and saving. |
| `task_app/__main__.py` | Package entry point for `python -m task_app`. |
| `test_task_manager.py` | Unit tests for model, manager, and persistence behavior. |

## Design characteristics

- **Dependency-free runtime:** the current application uses the Python standard library.
- **Explicit boundaries:** CLI concerns are separate from task operations and persistence.
- **Validated input:** task descriptions and persisted records are checked.
- **Local persistence:** JSON keeps the data format inspectable and easy to back up.
- **Single-user scope:** there is no locking or transactional concurrency control.

## Data flow

1. The CLI gathers an operation and its input.
2. The CLI calls a method on `TaskManager`.
3. The manager creates or updates `Task` objects.
4. The manager calls the storage module when saving is required.
5. The storage module serializes tasks to JSON.

See [Task model and data format](data-model.md) for the persisted record shape and [ADR 0001](decisions/0001-local-json-persistence.md) for the storage decision.
