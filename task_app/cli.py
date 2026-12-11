from pathlib import Path
import os
import sys

from task_app.manager import TaskManager


DEFAULT_TASKS_FILE = Path(__file__).resolve().parent.parent / "tasks.json"


def tasks_file_path(environ=None):
    """Return the tasks file, honoring the TASKS_FILE environment variable."""
    environ = os.environ if environ is None else environ
    override = environ.get("TASKS_FILE", "").strip()
    return Path(override).expanduser() if override else DEFAULT_TASKS_FILE

RESET = "\033[0m"
BOLD = "\033[1m"
CYAN = "\033[36m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
RED = "\033[31m"
DIM = "\033[2m"

PRIORITY_MARKERS = {"high": "!", "normal": " ", "low": "·"}


def color_enabled():
    return (
        getattr(sys.stdout, "isatty", lambda: False)()
        and "NO_COLOR" not in os.environ
    )


def style(text, code):
    return f"{code}{text}{RESET}" if color_enabled() else text


def display_tasks(tasks, heading=None):
    if heading:
        print(style(f"\n{heading}", BOLD))

    if not tasks:
        print(style("  No tasks found.", DIM))
        return

    for task in tasks:
        if task.completed:
            icon = style("[x]", GREEN)
            title = style(task.title, DIM)
        else:
            icon = style("[ ]", YELLOW)
            title = task.title
        marker = PRIORITY_MARKERS[task.priority]
        print(f"  {style(str(task.task_id).rjust(2), CYAN)}  {icon}  {marker} {title}")


def display_summary(tasks):
    total = len(tasks)
    completed = sum(task.completed for task in tasks)
    active = total - completed
    percentage = round((completed / total) * 100) if total else 0
    bar_width = 24
    filled = round(bar_width * percentage / 100)
    progress = "█" * filled + "░" * (bar_width - filled)

    print(style("\n  TASK OVERVIEW", BOLD))
    print(
        f"  {style(str(total), CYAN)} total  "
        f"{style(str(active), YELLOW)} active  "
        f"{style(str(completed), GREEN)} done"
    )
    print(f"  {style(progress, GREEN if completed == total and total else CYAN)}  {percentage}%")


def print_banner(manager):
    print(style("\n╭────────────────────────────────────────╮", CYAN))
    print(style("│", CYAN) + style("  TASKSPACE                            ", BOLD) + style("│", CYAN))
    print(style("│", CYAN) + style("  Make today count.                   ", DIM) + style("│", CYAN))
    print(style("╰────────────────────────────────────────╯", CYAN))
    display_summary(manager.tasks)


def print_menu():
    print(style("\n  MENU", BOLD))
    print("  1  Add task")
    print("  2  View tasks")
    print("  3  Toggle complete")
    print("  4  Save tasks")
    print("  5  Exit")
    print(style("  6  Delete task", RED))
    print("  7  Search tasks")
    print("  8  Clear completed")
    print("  9  Rename task")
    print("  10 Set priority")


def run_app(file_path=None):
    if file_path is None:
        file_path = tasks_file_path()
    try:
        manager = TaskManager(file_path)
    except (OSError, ValueError) as error:
        print(style(f"Could not load tasks: {error}", RED))
        return

    while True:
        print_banner(manager)
        print_menu()
        choice = input(style("\nChoose an option: ", CYAN)).strip()

        if choice == "1":
            try:
                task = manager.add_task(input("Enter the task: "))
            except ValueError as error:
                print(style(f"Could not add task: {error}", RED))
                continue
            try:
                manager.save()
                print(style(f"✓ Task {task.task_id} added and saved.", GREEN))
            except OSError as error:
                print(style(f"Task added, but could not save it: {error}", RED))
        elif choice == "2":
            display_tasks(manager.sorted_tasks(), "ALL TASKS  (! high  · low)")
        elif choice == "3":
            try:
                task_id = int(input("Enter the task number: "))
            except ValueError:
                print(style("Please enter a whole-number task ID.", RED))
                continue

            if not manager.toggle_completed(task_id):
                print(style(f"No task found with ID {task_id}.", RED))
                continue
            try:
                manager.save()
                task = manager.get_task(task_id)
                status = "completed" if task and task.completed else "reopened"
                print(style(f"✓ Task {task_id} {status} and saved.", GREEN))
            except OSError as error:
                print(style(f"Task updated, but could not save it: {error}", RED))
        elif choice == "4":
            try:
                manager.save()
                print(style("✓ Tasks saved.", GREEN))
            except OSError as error:
                print(style(f"Could not save tasks: {error}", RED))
        elif choice == "5":
            print(style("\nKeep going. You've got this! Goodbye.\n", CYAN))
            break
        elif choice == "6":
            try:
                task_id = int(input("Enter the task number to delete: "))
            except ValueError:
                print(style("Please enter a whole-number task ID.", RED))
                continue
            task = manager.delete_task(task_id)
            if task is None:
                print(style(f"No task found with ID {task_id}.", RED))
                continue
            try:
                manager.save()
                print(style(f"✓ Deleted task: {task.title}", GREEN))
            except OSError as error:
                print(style(f"Task deleted, but could not save it: {error}", RED))
        elif choice == "7":
            query = input("Search: ").strip()
            results = manager.search(query)
            display_tasks(results, f"SEARCH RESULTS ({len(results)})")
        elif choice == "8":
            count = manager.clear_completed()
            if not count:
                print(style("No completed tasks to clear.", DIM))
                continue
            try:
                manager.save()
                print(style(f"✓ Cleared {count} completed task{'s' if count != 1 else ''}.", GREEN))
            except OSError as error:
                print(style(f"Tasks cleared, but could not save: {error}", RED))
        elif choice == "9":
            try:
                task_id = int(input("Enter the task number to rename: "))
            except ValueError:
                print(style("Please enter a whole-number task ID.", RED))
                continue
            if manager.get_task(task_id) is None:
                print(style(f"No task found with ID {task_id}.", RED))
                continue
            try:
                task = manager.rename_task(task_id, input("New description: "))
            except ValueError as error:
                print(style(f"Could not rename task: {error}", RED))
                continue
            try:
                manager.save()
                print(style(f"✓ Task {task_id} renamed to: {task.title}", GREEN))
            except OSError as error:
                print(style(f"Task renamed, but could not save it: {error}", RED))
        elif choice == "10":
            try:
                task_id = int(input("Enter the task number: "))
            except ValueError:
                print(style("Please enter a whole-number task ID.", RED))
                continue
            try:
                task = manager.set_priority(task_id, input("Priority (low/normal/high): "))
            except ValueError as error:
                print(style(str(error), RED))
                continue
            if task is None:
                print(style(f"No task found with ID {task_id}.", RED))
                continue
            try:
                manager.save()
                print(style(f"✓ Task {task_id} priority set to {task.priority}.", GREEN))
            except OSError as error:
                print(style(f"Priority updated, but could not save it: {error}", RED))
        else:
            print(style("Choose an option from 1 to 10.", RED))


def main():
    run_app()
