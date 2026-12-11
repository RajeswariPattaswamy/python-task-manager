from task_app.models import Task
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
