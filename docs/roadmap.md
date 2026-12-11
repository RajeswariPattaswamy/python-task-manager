---
description: "Track potential improvements while distinguishing planned work from shipped capabilities."
---

# Roadmap

This roadmap describes candidate improvements. Items are not implemented unless they are present in the source code and covered by tests.

## Current baseline

- Standard-library Python CLI.
- Task model, manager, JSON storage, and terminal interface separated into modules.
- Local JSON persistence.
- Unit tests using `unittest`.
- GitHub Actions test matrix for Python 3.11, 3.12, and 3.13.

## Priority 1: Persistence reliability

- [ ] Write to a temporary file in the same directory and atomically replace the destination.
- [ ] Define behavior for permission errors, disk-full conditions, and failed writes.
- [ ] Preserve the last known-good file if a save fails.
- [ ] Add tests for write failures and recovery behavior.

**Acceptance criterion:** a failed save must not silently report success or destroy the last known-good task file.

## Priority 1: CLI test coverage

- [ ] Add tests for menu selection, invalid input, and exit behavior.
- [ ] Verify expected user errors are actionable.
- [ ] Test persistence errors through the CLI.

**Acceptance criterion:** primary user journeys and expected error paths are reproducibly tested.

## Priority 2: Data format evolution

- [ ] Document the JSON schema.
- [ ] Decide how future schema changes will be versioned.
- [ ] Add tests for malformed records and unsupported versions if versioning is introduced.

## Priority 2: Developer tooling

- [ ] Evaluate Ruff for linting and formatting.
- [ ] Evaluate static type checking.
- [ ] Add selected checks to CI after agreeing on configuration and scope.
- [ ] Add dependency scanning if third-party packages are introduced.

## Priority 3: Optional product evolution

- [ ] Evaluate SQLite if transactional local persistence becomes necessary.
- [ ] Consider import/export after defining a stable interchange format.
- [ ] Consider an API or multi-user model only with explicit authentication, authorization, concurrency, and deployment requirements.

## Non-goals for the current version

- Production-grade availability or disaster recovery.
- Concurrent multi-user access.
- Cloud synchronization or distributed-system guarantees.
- AI features without a defined user problem and evaluation approach.
