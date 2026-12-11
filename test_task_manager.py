import json
import tempfile
import unittest
from pathlib import Path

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

    def test_save_overwrites_existing_file_without_leaving_temp_files(self):
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "tasks.json"
            save_tasks([Task(1, "Old")], file_path)

            save_tasks([Task(1, "New"), Task(2, "Another")], file_path)

            self.assertEqual(load_tasks(file_path), [Task(1, "New"), Task(2, "Another")])
            self.assertEqual([p.name for p in Path(directory).iterdir()], ["tasks.json"])

    def test_failed_save_keeps_previous_file_intact(self):
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "tasks.json"
            save_tasks([Task(1, "Keep me")], file_path)

            class Unserializable(Task):
                def to_dict(self):
                    return {"id": self.task_id, "title": object()}

            with self.assertRaises(TypeError):
                save_tasks([Unserializable(2, "Broken")], file_path)

            self.assertEqual(load_tasks(file_path), [Task(1, "Keep me")])
            self.assertEqual([p.name for p in Path(directory).iterdir()], ["tasks.json"])

    def test_tasks_default_to_normal_priority(self):
        self.assertEqual(Task(1, "Read").priority, "normal")

    def test_invalid_priority_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "priority"):
            Task(1, "Read", priority="urgent")

    def test_old_files_without_priority_still_load(self):
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "tasks.json"
            file_path.write_text(
                '[{"id": 1, "title": "Old", "completed": false}]', encoding="utf-8"
            )

            self.assertEqual(load_tasks(file_path), [Task(1, "Old")])

    def test_priority_survives_save_and_reload(self):
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "tasks.json"
            save_tasks([Task(1, "Ship", priority="high")], file_path)

            self.assertEqual(load_tasks(file_path)[0].priority, "high")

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

    def test_get_task_finds_by_id(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = TaskManager(Path(directory) / "tasks.json")
            task = manager.add_task("Read")

            self.assertIs(manager.get_task(task.task_id), task)
            self.assertIsNone(manager.get_task(999))

    def test_rename_task_trims_and_updates_title(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = TaskManager(Path(directory) / "tasks.json")
            task = manager.add_task("Draft")

            renamed = manager.rename_task(task.task_id, "  Final version  ")

            self.assertIs(renamed, task)
            self.assertEqual(task.title, "Final version")

    def test_rename_task_rejects_blank_title_and_unknown_id(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = TaskManager(Path(directory) / "tasks.json")
            task = manager.add_task("Draft")

            with self.assertRaises(ValueError):
                manager.rename_task(task.task_id, "   ")
            self.assertEqual(task.title, "Draft")
            self.assertIsNone(manager.rename_task(999, "Anything"))

    def test_set_priority_normalizes_and_validates(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = TaskManager(Path(directory) / "tasks.json")
            task = manager.add_task("Ship")

            self.assertIs(manager.set_priority(task.task_id, "  HIGH "), task)
            self.assertEqual(task.priority, "high")
            with self.assertRaises(ValueError):
                manager.set_priority(task.task_id, "urgent")
            self.assertIsNone(manager.set_priority(999, "low"))

    def test_sorted_tasks_puts_active_high_priority_first(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = TaskManager(Path(directory) / "tasks.json")
            low = manager.add_task("Low")
            normal = manager.add_task("Normal")
            high = manager.add_task("High")
            done_high = manager.add_task("Done high")
            manager.set_priority(low.task_id, "low")
            manager.set_priority(high.task_id, "high")
            manager.set_priority(done_high.task_id, "high")
            done_high.completed = True

            self.assertEqual(manager.sorted_tasks(), [high, normal, low, done_high])

    def test_search_is_case_insensitive(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = TaskManager(Path(directory) / "tasks.json")
            manager.add_task("Plan project")
            manager.add_task("Buy groceries")

            self.assertEqual([task.title for task in manager.search("PROJECT")], ["Plan project"])


if __name__ == "__main__":
    unittest.main()
