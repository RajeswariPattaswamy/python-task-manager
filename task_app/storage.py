import json
import os
import tempfile
from pathlib import Path

from task_app.models import Task


def load_tasks(file_path):
    path = Path(file_path)
    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        return []

    if not isinstance(data, list):
        raise ValueError("The tasks file must contain a list.")

    tasks = [Task.from_dict(item) for item in data]
    task_ids = [task.task_id for task in tasks]
    if len(task_ids) != len(set(task_ids)):
        raise ValueError("The tasks file contains duplicate task IDs.")
    return tasks


def save_tasks(tasks, file_path):
    """Write tasks atomically.

    The data is written to a temporary file in the same directory and then
    moved over the real file with os.replace, so an interrupted save never
    leaves a half-written tasks file behind.
    """
    path = Path(file_path)
    payload = json.dumps([task.to_dict() for task in tasks], indent=2) + "\n"

    fd, temp_name = tempfile.mkstemp(
        dir=path.parent, prefix=f".{path.name}.", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            file.write(payload)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temp_name, path)
    except BaseException:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise
