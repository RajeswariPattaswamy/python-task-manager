# ADR 0001: Use local JSON persistence for the current project

- **Status:** Accepted for the current educational scope
- **Date:** 2026-12-10

## Context

The application is a small, single-user command-line task manager. Its current data volume and interaction model do not require a database server or network service. The project uses Python's standard library and already persists tasks as JSON.

## Decision

Keep local JSON-file persistence for the current scope.

## Rationale

- No external package or database setup is required.
- The format is human-readable and easy to inspect.
- The implementation is appropriate for demonstrating serialization, file I/O, validation, and unit testing.
- Operational complexity remains low for a single-user local CLI.

## Consequences

### Positive

- Simple setup and portability.
- Low dependency and operational overhead.
- Easy manual inspection and backup of the data file.

### Negative / risks

- No built-in transaction isolation or concurrent-writer coordination.
- Atomicity and durability depend on implementation details and filesystem behavior.
- Querying and indexing are limited compared with a database.
- Schema evolution must be handled by application code.

## Revisit when

Reconsider this decision if the project requires concurrent writers, larger datasets, complex queries, stronger transactional guarantees, or multiple clients. SQLite is a reasonable next candidate for a local application; a network database should require a concrete service-level need.
