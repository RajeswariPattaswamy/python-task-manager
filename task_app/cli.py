from pathlib import Path
import os
import sys

from task_app.manager import TaskManager


TASKS_FILE = Path(__file__).resolve().parent.parent / "tasks.json"

RESET = "\033[0m"
BOLD = "\033[1m"
CYAN = "\033[36m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
RED = "\033[31m"
DIM = "\033[2m"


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
        print(f"  {style(str(task.task_id).rjust(2), CYAN)}  {icon}  {title}")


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
    print("  9  Schedule or reschedule task in Google Calendar")
    print("  10 List upcoming Google Calendar events")
    print("  11 Remove task event from Google Calendar")


def _calendar_service(file_path):
    from task_app.integrations.calendar.google_calendar import GoogleCalendarClient
    from task_app.integrations.calendar.service import CalendarLinkStore, CalendarService

    provider = GoogleCalendarClient.from_environment()
    link_path = Path(file_path).resolve().parent / "calendar_links.json"
    return CalendarService(provider, CalendarLinkStore(link_path))


def _format_calendar_event(event):
    start = event.get("start", {}).get("dateTime") or event.get("start", {}).get("date") or "time unavailable"
    return "  {}  {}  [{}]".format(start, event.get("summary", "(untitled event)"), event.get("id", "no ID"))

def run_app(file_path=TASKS_FILE):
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
            display_tasks(manager.tasks, "ALL TASKS")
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
                task = next((item for item in manager.tasks if item.task_id == task_id), None)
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
                task_id = int(input("Enter the task ID to schedule: "))
                task = next((item for item in manager.tasks if item.task_id == task_id), None)
                if task is None:
                    print(style("No task found with ID {}.".format(task_id), RED))
                    continue
                from datetime import datetime
                start_text = input("Start date/time with UTC offset (YYYY-MM-DDTHH:MM:SS-06:00): ").strip()
                start = datetime.fromisoformat(start_text)
                duration_text = input("Duration in minutes [30]: ").strip()
                duration = int(duration_text) if duration_text else 30
                calendar = _calendar_service(file_path)
                event, created = calendar.schedule_task(task, start, duration_minutes=duration)
                action = "created" if created else "updated"
                print(style("Calendar event {}: {}".format(action, event.get("htmlLink", event.get("id"))), GREEN))
            except (ValueError, OSError, RuntimeError) as error:
                print(style("Could not schedule calendar event: {}".format(error), RED))
            except Exception as error:
                print(style("Google Calendar request failed: {}".format(error), RED))
        elif choice == "10":
            try:
                calendar = _calendar_service(file_path)
                events = calendar.upcoming_events()
                print(style("\nUPCOMING GOOGLE CALENDAR EVENTS", BOLD))
                if not events:
                    print("  No upcoming events found.")
                for event in events:
                    print(_format_calendar_event(event))
            except (ValueError, OSError, RuntimeError) as error:
                print(style("Could not load calendar events: {}".format(error), RED))
            except Exception as error:
                print(style("Google Calendar request failed: {}".format(error), RED))
        elif choice == "11":
            try:
                task_id = int(input("Enter the task ID whose calendar event should be removed: "))
                calendar = _calendar_service(file_path)
                if calendar.cancel_task_event(task_id):
                    print(style("Removed calendar event linked to task {}.".format(task_id), GREEN))
                else:
                    print(style("No calendar event is linked to task {}.".format(task_id), DIM))
            except (ValueError, OSError, RuntimeError) as error:
                print(style("Could not remove calendar event: {}".format(error), RED))
            except Exception as error:
                print(style("Google Calendar request failed: {}".format(error), RED))
        else:
            print(style("Choose an option from 1 to 11.", RED))


def main():
    run_app()
