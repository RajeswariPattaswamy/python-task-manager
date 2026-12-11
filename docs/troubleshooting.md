---
description: "Resolve common installation, launch, input, and task-data problems."
---

# Troubleshooting

## `python` is not recognized

Python may not be installed or may not be available on your PATH.

- Install Python 3.11 or newer.
- On Windows, try the Python launcher command `py -3.11` if it is installed.
- Close and reopen the terminal after changing PATH.

## The application starts with no tasks

If `tasks.json` does not exist, the application starts with an empty task list. Confirm that you are launching the program from the expected repository checkout and that you have write access to the project directory.

## The tasks file cannot be loaded

The application reports invalid JSON, invalid task records, and duplicate task IDs rather than silently ignoring them.

Before editing the file, make a copy of it. Then validate that the file contains a JSON array and that each task has `id`, `title`, and `completed` fields with valid values.

## Changes are not saved

The application saves after normal create, toggle, delete, and clear-completed operations. Check that the repository directory is writable and that the process reports no save error. Option `4` can explicitly save the current in-memory task list.

## Colors do not appear

The interface only emits ANSI styling when standard output is an interactive terminal. Set the `NO_COLOR` environment variable to disable colors.

## Tests fail

Run the test suite from the repository root:

```bash
python -m unittest discover -v
```

Check that Python 3.11 or newer is active and that the command is being run from the project directory.
