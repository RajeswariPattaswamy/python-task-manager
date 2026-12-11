from task_app.models import PRIORITIES, Task
from task_app.storage import load_tasks, save_tasks


class TaskManager:
    def __init__(self, file_path):
        self.file_path = file_path
        self.tasks = load_tasks(file_path)

    def add_task(self, title):
        title = title.strip()
        if not title:
            raise ValueError("Task description cannot be empty.")

        next_id = max((task.task_id for task in self.tasks), default=0) + 1
        task = Task(task_id=next_id, title=title)
        self.tasks.append(task)
        return task

    def mark_completed(self, task_id):
        for task in self.tasks:
            if task.task_id == task_id:
                task.completed = True
                return True
        return False

    def toggle_completed(self, task_id):
        for task in self.tasks:
            if task.task_id == task_id:
                task.completed = not task.completed
                return True
        return False

    def get_task(self, task_id):
        return next((task for task in self.tasks if task.task_id == task_id), None)

    def rename_task(self, task_id, new_title):
        new_title = new_title.strip()
        if not new_title:
            raise ValueError("Task description cannot be empty.")

        task = self.get_task(task_id)
        if task is None:
            return None
        task.title = new_title
        return task

    def set_priority(self, task_id, priority):
        priority = priority.strip().casefold()
        if priority not in PRIORITIES:
            raise ValueError(f"Priority must be one of: {', '.join(PRIORITIES)}.")

        task = self.get_task(task_id)
        if task is None:
            return None
        task.priority = priority
        return task

    def sorted_tasks(self):
        """Active tasks first, then by priority (high to low), then by ID."""
        rank = {name: index for index, name in enumerate(reversed(PRIORITIES))}
        return sorted(
            self.tasks,
            key=lambda task: (task.completed, rank[task.priority], task.task_id),
        )

    def delete_task(self, task_id):
        for index, task in enumerate(self.tasks):
            if task.task_id == task_id:
                return self.tasks.pop(index)
        return None

    def clear_completed(self):
        completed_count = sum(task.completed for task in self.tasks)
        self.tasks = [task for task in self.tasks if not task.completed]
        return completed_count

    def search(self, query):
        needle = query.strip().casefold()
        if not needle:
            return list(self.tasks)
        return [
            task
            for task in self.tasks
            if needle in task.title.casefold()
        ]

    def save(self):
        save_tasks(self.tasks, self.file_path)
