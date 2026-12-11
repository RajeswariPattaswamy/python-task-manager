import json
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from task_app.gmail_summary import build_summary, encode_message, send_summary
from task_app.manager import TaskManager
from task_app.models import Task
from task_app.storage import load_tasks, save_tasks


class TaskManagerTests(unittest.TestCase):
    def test_add_task_assigns_next_id_and_trims_title(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = TaskManager(Path(directory) / "tasks.json")
            manager.add_task("First")

            task = manager.add_task("  Second task  ")

            self.assertEqual(task, Task(2, "Second task"))
            self.assertEqual(len(manager.tasks), 2)

    def test_add_task_rejects_blank_title(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = TaskManager(Path(directory) / "tasks.json")

            with self.assertRaises(ValueError):
                manager.add_task("   ")

    def test_mark_completed_returns_false_for_unknown_id(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = TaskManager(Path(directory) / "tasks.json")
            task = manager.add_task("Read")

            self.assertTrue(manager.mark_completed(task.task_id))
            self.assertTrue(task.completed)
            self.assertFalse(manager.mark_completed(999))

    def test_save_and_reload_tasks(self):
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "tasks.json"
            tasks = [Task(1, "Read", True)]

            save_tasks(tasks, file_path)

            self.assertEqual(load_tasks(file_path), tasks)

    def test_missing_file_starts_with_no_tasks(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(load_tasks(Path(directory) / "missing.json"), [])

    def test_invalid_json_is_not_silently_ignored(self):
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "tasks.json"
            file_path.write_text("{not valid JSON", encoding="utf-8")

            with self.assertRaises(json.JSONDecodeError):
                load_tasks(file_path)

    def test_duplicate_ids_in_file_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "tasks.json"
            file_path.write_text(
                '[{"id": 1, "title": "A", "completed": false},'
                '{"id": 1, "title": "B", "completed": false}]',
                encoding="utf-8",
            )

            with self.assertRaisesRegex(ValueError, "duplicate task IDs"):
                load_tasks(file_path)

    def test_toggle_completed_reopens_completed_task(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = TaskManager(Path(directory) / "tasks.json")
            task = manager.add_task("Read")

            self.assertTrue(manager.toggle_completed(task.task_id))
            self.assertTrue(task.completed)
            self.assertTrue(manager.toggle_completed(task.task_id))
            self.assertFalse(task.completed)

    def test_delete_task_removes_and_returns_task(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = TaskManager(Path(directory) / "tasks.json")
            task = manager.add_task("Read")

            self.assertEqual(manager.delete_task(task.task_id), task)
            self.assertEqual(manager.tasks, [])
            self.assertIsNone(manager.delete_task(999))

    def test_clear_completed_removes_only_done_tasks(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = TaskManager(Path(directory) / "tasks.json")
            done = manager.add_task("Done")
            active = manager.add_task("Active")
            done.completed = True

            self.assertEqual(manager.clear_completed(), 1)
            self.assertEqual(manager.tasks, [active])

    def test_search_is_case_insensitive(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = TaskManager(Path(directory) / "tasks.json")
            manager.add_task("Plan project")
            manager.add_task("Buy groceries")

            self.assertEqual([task.title for task in manager.search("PROJECT")], ["Plan project"])


class GmailSummaryTests(unittest.TestCase):
    def test_build_summary_lists_active_tasks_and_counts_completed(self):
        tasks = [
            Task(1, "Write report"),
            Task(2, "Submit report", True),
        ]

        summary = build_summary(tasks)

        self.assertIn("Active tasks: 1", summary)
        self.assertIn("Completed tasks: 1", summary)
        self.assertIn("1. Write report", summary)
        self.assertNotIn("Submit report", summary)

    def test_build_summary_handles_no_tasks(self):
        self.assertIn("No active tasks.", build_summary([]))

    def test_encode_message_creates_gmail_compatible_base64_message(self):
        import base64
        from email import message_from_bytes

        raw_message = encode_message(
            "person@example.com",
            "Daily summary",
            "One task remains.",
        )
        message = message_from_bytes(base64.urlsafe_b64decode(raw_message))

        self.assertEqual(message["to"], "person@example.com")
        self.assertEqual(message["subject"], "Daily summary")
        self.assertEqual(
            message.get_payload(decode=True).decode("utf-8"),
            "One task remains.",
        )

    def test_send_summary_sends_to_configured_recipient(self):
        import base64
        from email import message_from_bytes

        with tempfile.TemporaryDirectory() as directory:
            tasks_file = Path(directory) / "tasks.json"
            save_tasks([Task(1, "Write report")], tasks_file)
            service = Mock()
            discovery = types.ModuleType("googleapiclient.discovery")
            discovery.build = Mock(return_value=service)
            googleapiclient = types.ModuleType("googleapiclient")
            googleapiclient.__path__ = []
            modules = {
                "googleapiclient": googleapiclient,
                "googleapiclient.discovery": discovery,
            }

            with (
                patch.dict(sys.modules, modules),
                patch(
                    "task_app.gmail_summary.authorize_gmail",
                    return_value=object(),
                ),
            ):
                recipient = send_summary(
                    tasks_file,
                    Path(directory) / "client_secret.json",
                    Path(directory) / "token.json",
                    "person@example.com",
                )

        self.assertEqual(recipient, "person@example.com")
        send_request = service.users.return_value.messages.return_value.send
        raw_message = send_request.call_args.kwargs["body"]["raw"]
        message = message_from_bytes(base64.urlsafe_b64decode(raw_message))
        self.assertEqual(message["to"], "person@example.com")
        self.assertIn(
            "1. Write report",
            message.get_payload(decode=True).decode("utf-8"),
        )


if __name__ == "__main__":
    unittest.main()
