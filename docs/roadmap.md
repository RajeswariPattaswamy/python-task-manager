# Engineering Roadmap

This roadmap separates current capabilities from proposed work. Items below are not claims that the work has already been implemented.

## Current baseline

- Python standard-library CLI task manager.
- Task model, application manager, JSON persistence, and CLI are separated into modules.
- Unit tests cover core task operations and persistence cases.
- GitHub Actions tests Python 3.11, 3.12, and 3.13.
- Project is intended as an educational single-user application.

## Prioritized backlog

### P1 — Persistence correctness

- [ ] Write to a temporary file in the same directory, flush and close it, then replace the destination atomically where supported.
- [ ] Define behavior for permission errors, disk-full conditions, and failed writes.
- [ ] Preserve the previous valid data file if a write fails.
- [ ] Add tests for write failures and recovery behavior.

**Acceptance criteria:** a failed save does not silently report success or destroy the last known-good task file.

### P1 — CLI behavior and usability

- [ ] Add integration tests for menu selection, invalid input, and exit behavior.
- [ ] Verify user-facing errors are actionable and do not expose stack traces for expected input errors.
- [ ] Document how to choose or configure the data-file location, if that becomes a requirement.

**Acceptance criteria:** primary user journeys and expected error paths are reproducibly tested.

### P2 — Data integrity and schema evolution

- [ ] Document the JSON data format.
- [ ] Decide how future schema changes will be versioned and migrated.
- [ ] Add tests for unsupported versions and malformed individual records.

**Acceptance criteria:** incompatible persisted data is handled explicitly and safely.

### P2 — Maintainability

- [ ] Evaluate a storage interface only when multiple implementations or isolated substitution are needed.
- [ ] Add type checking or linting after choosing and documenting the toolchain.
- [ ] Add dependency management only if third-party dependencies are introduced.

**Acceptance criteria:** each added tool addresses a demonstrated maintenance need and is enforced in CI.

### P3 — Optional product evolution

- [ ] Evaluate SQLite for transactional local persistence.
- [ ] Consider export/import only with a defined format and validation rules.
- [ ] Consider an API or multi-user design only after identifying authentication, authorization, concurrency, and deployment requirements.

## Explicit non-goals for the current version

- Production-grade availability or disaster recovery.
- Concurrent multi-user access.
- Cloud deployment or distributed-system guarantees.
- AI features without a defined user problem and evaluation plan.

## Evidence policy

Move an item from proposed to complete only after implementation, tests, and documentation are present in the repository. Do not describe planned work as shipped functionality.
