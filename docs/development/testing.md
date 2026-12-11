---
description: "Set up the project for development and run the automated test suite."
---

# Testing and development

## Development environment

The application requires Python 3.11 or newer and currently has no third-party runtime dependencies.

Create and activate a virtual environment if you want to isolate development tools. See [installation](../getting-started/installation.md).

## Run tests locally

From the repository root:

```bash
python -m unittest discover -v
```

The tests use Python's built-in `unittest` framework and temporary directories for file-based cases. They cover task creation and validation, completion behavior, deletion, clearing completed tasks, search, JSON round-tripping, missing files, malformed JSON, and duplicate IDs.

## Continuous integration

The GitHub Actions workflow at `.github/workflows/tests.yml` runs the unit test suite on Python 3.11, 3.12, and 3.13 for pushes to the configured branches and pull requests targeting `main`.

## Change checklist

Before opening a pull request:

1. Keep changes focused and preserve the separation between CLI, domain, manager, and storage responsibilities.
2. Add or update tests for behavior changes.
3. Run the complete test suite locally.
4. Update documentation when user-visible behavior, setup, or architecture changes.
5. Never commit personal task data, credentials, OAuth tokens, or virtual-environment files.

## Current quality gaps

The current suite primarily tests model, manager, and storage behavior. CLI interaction tests, linting, static type checking, and dependency scanning are potential improvements rather than existing enforced checks.
