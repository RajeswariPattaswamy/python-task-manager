---
description: "Document the Task model, validation rules, and JSON persistence format."
---

# Task model and data format

## Task entity

The `Task` dataclass in `task_app/models.py` contains three fields:

| Field | Type | Meaning |
|---|---|---|
| `task_id` | integer | Identifier used by CLI operations. Boolean values are rejected. |
| `title` | string | Non-empty task description, trimmed at both ends. |
| `completed` | boolean | Whether the task is complete. Defaults to `false`. |

The model validates values during initialization. A title must be a string containing non-whitespace characters, and completion status must be a boolean.

## JSON representation

A task is serialized with these keys:

```json
{
  "id": 1,
  "title": "Review project documentation",
  "completed": false
}
```

The root of `tasks.json` is a JSON array of task objects.

## Loading behavior

- If the file does not exist, the application starts with an empty task list.
- The root JSON value must be an array.
- Each array item must be an object with the required fields.
- Task values are validated by the `Task` model.
- Duplicate task IDs are rejected.
- Invalid JSON is not silently ignored.

## Saving behavior

The storage module serializes the complete task list as indented JSON and appends a newline.

**Known limitation:** saving currently writes directly to the destination file. It does not use an atomic temporary-file replacement, file locking, or a transactional database. A process or disk failure during a write can therefore leave incomplete data. Atomic persistence is tracked as a future improvement in the [roadmap](../roadmap.md).
