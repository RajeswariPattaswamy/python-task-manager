---
description: "Reference for task creation, completion, search, deletion, and persistence."
---

# User guide

## Menu reference

| Option | Action | Description |
|---|---|---|
| 1 | Add task | Create a task with a non-empty description. |
| 2 | View tasks | Display all tasks and their status. |
| 3 | Toggle complete | Mark a task complete or reopen it by ID. |
| 4 | Save tasks | Explicitly save the current task list. |
| 5 | Exit | Close the application. |
| 6 | Delete task | Delete one task by ID. |
| 7 | Search tasks | Search titles using a case-insensitive query. |
| 8 | Clear completed | Remove all completed tasks. |

## Task IDs

Task IDs are positive integers assigned by the task manager. New tasks receive one greater than the highest ID currently loaded. Deleting a task does not renumber the remaining tasks.

## Task descriptions

Descriptions must contain at least one non-whitespace character. Leading and trailing whitespace is removed before the task is stored.

## Search

Search ignores letter case. An empty search query returns all tasks.

## Completion

The completion action is a toggle: it changes an active task to completed and a completed task back to active.

## Persistence

Task records are saved in the root-level `tasks.json` file. If the file does not exist, the application starts with an empty task list. Invalid JSON, invalid task records, and duplicate task IDs are reported rather than silently discarded.

## Terminal colors

The interface uses ANSI colors when standard output is an interactive terminal. Set the `NO_COLOR` environment variable to disable color output.
