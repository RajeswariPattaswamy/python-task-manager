---
description: "Architecture decision record for local JSON file persistence."
---

# ADR 0001: Local JSON persistence

- **Status:** Accepted
- **Decision scope:** Current command-line implementation

## Context

Python Task Manager is an educational, single-user command-line application. It needs to preserve tasks between runs without imposing third-party runtime dependencies or requiring a database service.

## Decision

Persist the task list in a local JSON file named `tasks.json` in the repository root.

## Reasons

- JSON is human-readable and easy to inspect.
- Python's standard library provides serialization support.
- No database server or third-party package is required.
- The format is sufficient for a small, single-user task list.

## Consequences

### Benefits

- Simple setup and low operational overhead.
- Easy manual inspection and backup.
- Minimal dependency footprint.

### Trade-offs

- No transactional guarantees.
- No concurrent-writer coordination.
- File writes are not currently atomic.
- Query and update operations work against an in-memory list.
- The design is not intended for multi-user or large-scale workloads.

## Revisit this decision when

Consider SQLite or another persistence layer if the application needs transactions, richer queries, concurrent access, or a stronger durability model. Introduce a repository abstraction only when there is a concrete need for multiple storage implementations or isolated persistence substitution.
