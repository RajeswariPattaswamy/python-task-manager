from pathlib import Path

from task_app.manager import TaskManager


TASKS_FILE = Path(__file__).resolve().parent.parent / "tasks.json"


def display_tasks(tasks):
    if not tasks:
        print("No tasks yet.")
        return

    for task in tasks:
        status = "Done" if task.completed else "Not done"
        print(f"{task.task_id}. [{status}] {task.title}")


def run_app(file_path=TASKS_FILE):
    try:
        manager = TaskManager(file_path)
    except (OSError, ValueError) as error:
        print(f"Could not load tasks: {error}")
        return

    while True:
        print("\nTask Manager")
        print("1. Add a task")
        print("2. Display all tasks")
        print("3. Mark a task as completed")
        print("4. Save tasks")
        print("5. Exit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            try:
                task = manager.add_task(input("Enter the task: "))
            except ValueError as error:
                print(f"Could not add task: {error}")
                continue
            try:
                manager.save()
                print(f"Task {task.task_id} added and saved.")
            except OSError as error:
                print(f"Task added, but could not save it: {error}")
        elif choice == "2":
            display_tasks(manager.tasks)
        elif choice == "3":
            try:
                task_id = int(input("Enter the task number: "))
            except ValueError:
                print("Please enter a whole-number task ID.")
                continue

            if not manager.mark_completed(task_id):
                print(f"No task found with ID {task_id}.")
                continue
            try:
                manager.save()
                print("Task marked completed and saved.")
            except OSError as error:
                print(f"Task updated, but could not save it: {error}")
        elif choice == "4":
            try:
                manager.save()
                print("Tasks saved.")
            except OSError as error:
                print(f"Could not save tasks: {error}")
        elif choice == "5":
            print("Goodbye.")
            break
        else:
            print("Choose an option from 1 to 5.")


def main():
    run_app()
