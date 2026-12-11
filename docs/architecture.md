# Architecture Overview

## Scope

Python Task Manager is a small, single-user command-line application. It uses Python's standard library and stores task state in a local JSON file. It is an educational project, not a multi-user or production service.

## Runtime flow

```mermaid
flowchart TD
    User[User] --> CLI[CLI: task_app/cli.py]
    CLI --> Manager[TaskManager: task_app/manager.py]
    Manager --> Model[Task model: task_app/models.py]
    Manager --> Storage[JSON storage: task_app/storage.py]
    Storage --> File[(tasks.json)]
```

1. The CLI collects user input and presents task operations.
2. The application manager coordinates task creation, completion, and in-memory state.
3. The Task model validates individual task values and supports dictionary serialization.
4. The storage module loads and saves task records as JSON.

## Module responsibilities

| Module | Responsibility |
|---|---|
| `models.py` | Task data model, validation, dictionary conversion |
| `manager.py` | Application operations and task state |
| `storage.py` | JSON file persistence and stored-data validation |
| `cli.py` | Interactive user interface |
| `__main__.py` | Package execution entry point |

## Current quality controls

- Unit tests use Python's `unittest` framework.
- Persistence tests use temporary directories to isolate test data.
- Storage validation rejects malformed top-level data and duplicate task IDs.
- GitHub Actions runs the unit test suite on Python 3.11, 3.12, and 3.13.

## Boundaries and known limitations

- A local JSON file is suitable for a small single-user workload, but does not provide transactional or concurrent-write guarantees.
- There is no authentication, authorization, network API, database, or multi-user tenancy.
- File persistence is not equivalent to a durable database transaction.
- The current test suite covers core model, manager, and storage behavior; broader CLI integration coverage remains a possible improvement.

## Evolution path

1. Harden file writes with atomic replacement and explicit persistence error handling.
2. Add CLI-level tests for user interaction and error paths.
3. Introduce a persistence abstraction only if a second storage implementation is justified.
4. Consider SQLite if the project needs queryability, transactions, or more robust local persistence.
5. Add a service/API layer only if a concrete multi-client use case emerges.
