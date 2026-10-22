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

    def save(self):
        save_tasks(self.tasks, self.file_path)
