import json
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
    path = Path(file_path)
    with path.open("w", encoding="utf-8") as file:
        json.dump([task.to_dict() for task in tasks], file, indent=2)
        file.write("\n")
