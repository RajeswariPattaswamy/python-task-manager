import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from task_app.cli import DEFAULT_TASKS_FILE, run_app, tasks_file_path


def run_with_inputs(file_path, *inputs):
    """Run the CLI with scripted answers and return everything it printed."""
    output = io.StringIO()
    with patch("builtins.input", side_effect=list(inputs)), redirect_stdout(output):
        run_app(file_path)
    return output.getvalue()


def saved_titles(file_path):
    return [item["title"] for item in json.loads(file_path.read_text(encoding="utf-8"))]


class CliTests(unittest.TestCase):
    def setUp(self):
        self._directory = tempfile.TemporaryDirectory()
        self.file_path = Path(self._directory.name) / "tasks.json"

    def tearDown(self):
        self._directory.cleanup()

    def test_add_task_is_saved_to_disk(self):
        output = run_with_inputs(self.file_path, "1", "Write report", "5")

        self.assertIn("Task 1 added and saved", output)
        self.assertEqual(saved_titles(self.file_path), ["Write report"])

    def test_blank_task_is_rejected(self):
        output = run_with_inputs(self.file_path, "1", "   ", "5")

        self.assertIn("Could not add task", output)
        self.assertFalse(self.file_path.exists())

    def test_toggle_marks_task_complete(self):
        output = run_with_inputs(self.file_path, "1", "Read", "3", "1", "5")

        self.assertIn("Task 1 completed and saved", output)
        saved = json.loads(self.file_path.read_text(encoding="utf-8"))
        self.assertTrue(saved[0]["completed"])

    def test_non_numeric_task_id_shows_error(self):
        output = run_with_inputs(self.file_path, "3", "abc", "5")

        self.assertIn("Please enter a whole-number task ID.", output)

    def test_delete_task_removes_it_from_disk(self):
        output = run_with_inputs(self.file_path, "1", "Temp", "6", "1", "5")

        self.assertIn("Deleted task: Temp", output)
        self.assertEqual(saved_titles(self.file_path), [])

    def test_rename_task_updates_saved_title(self):
        output = run_with_inputs(self.file_path, "1", "Draft", "9", "1", "Final", "5")

        self.assertIn("Task 1 renamed to: Final", output)
        self.assertEqual(saved_titles(self.file_path), ["Final"])

    def test_rename_unknown_task_shows_error(self):
        output = run_with_inputs(self.file_path, "9", "42", "5")

        self.assertIn("No task found with ID 42.", output)

    def test_set_priority_is_saved(self):
        output = run_with_inputs(self.file_path, "1", "Ship", "10", "1", "high", "5")

        self.assertIn("Task 1 priority set to high.", output)
        saved = json.loads(self.file_path.read_text(encoding="utf-8"))
        self.assertEqual(saved[0]["priority"], "high")

    def test_invalid_priority_shows_error(self):
        output = run_with_inputs(self.file_path, "1", "Ship", "10", "1", "urgent", "5")

        self.assertIn("Priority must be one of", output)

    def test_view_lists_high_priority_first(self):
        output = run_with_inputs(
            self.file_path, "1", "Later", "1", "Now", "10", "2", "high", "2", "5"
        )

        listing = output.split("ALL TASKS")[-1]
        self.assertLess(listing.index("Now"), listing.index("Later"))

    def test_search_lists_matching_tasks(self):
        output = run_with_inputs(
            self.file_path, "1", "Plan trip", "1", "Buy milk", "7", "trip", "5"
        )

        self.assertIn("SEARCH RESULTS (1)", output)

    def test_clear_completed_removes_done_tasks(self):
        output = run_with_inputs(
            self.file_path, "1", "Done", "1", "Active", "3", "1", "8", "5"
        )

        self.assertIn("Cleared 1 completed task.", output)
        self.assertEqual(saved_titles(self.file_path), ["Active"])

    def test_unknown_menu_choice_shows_help(self):
        output = run_with_inputs(self.file_path, "42", "5")

        self.assertIn("Choose an option from 1 to 10.", output)

    def test_corrupt_file_is_reported_instead_of_crashing(self):
        self.file_path.write_text("[1, 2, 3]", encoding="utf-8")

        output = run_with_inputs(self.file_path)

        self.assertIn("Could not load tasks", output)


class TasksFilePathTests(unittest.TestCase):
    def test_defaults_to_project_tasks_file(self):
        self.assertEqual(tasks_file_path({}), DEFAULT_TASKS_FILE)

    def test_blank_override_is_ignored(self):
        self.assertEqual(tasks_file_path({"TASKS_FILE": "  "}), DEFAULT_TASKS_FILE)

    def test_environment_variable_overrides_location(self):
        self.assertEqual(
            tasks_file_path({"TASKS_FILE": "/tmp/my-tasks.json"}),
            Path("/tmp/my-tasks.json"),
        )


if __name__ == "__main__":
    unittest.main()
