import base64
import sys
import types
from datetime import date
from email import message_from_bytes
from pathlib import Path
from unittest.mock import Mock, patch

from django.test import TestCase
from django.urls import reverse

from web_tasks.gmail import build_summary, send_daily_summary
from web_tasks.models import TaskItem


class TaskPageTests(TestCase):
    def setUp(self):
        self.list_url = reverse("tasks:list")

    def test_task_page_shows_tabs_and_stylesheet(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Your tasks")
        self.assertContains(response, "Filter tasks")
        self.assertContains(response, "web_tasks/styles.css")

    def test_add_task_trims_title_and_displays_success(self):
        response = self.client.post(self.list_url, {"title": "  Plan project  "})

        self.assertRedirects(
            response,
            f"{self.list_url}?status=all&q=",
            fetch_redirect_response=False,
        )
        self.assertEqual(TaskItem.objects.get().title, "Plan project")
        self.assertContains(self.client.get(self.list_url), "Task added.")

    def test_blank_task_is_rejected(self):
        response = self.client.post(self.list_url, {"title": "   "})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(TaskItem.objects.count(), 0)
        self.assertContains(response, "This field is required.")

    def test_status_filter_and_search(self):
        active = TaskItem.objects.create(title="Write report")
        TaskItem.objects.create(title="Buy groceries", completed=True)

        response = self.client.get(
            self.list_url,
            {"status": "active", "q": "report"},
        )

        self.assertContains(response, "Write report")
        self.assertNotContains(response, "Buy groceries")
        self.assertEqual(list(response.context["tasks"]), [active])

    def test_toggle_and_delete_preserve_current_filter(self):
        task = TaskItem.objects.create(title="Write report")
        toggle_url = reverse("tasks:toggle", args=[task.pk])

        response = self.client.post(
            f"{toggle_url}?status=active&q=report",
        )

        self.assertRedirects(response, f"{self.list_url}?status=active&q=report")
        task.refresh_from_db()
        self.assertTrue(task.completed)

        response = self.client.post(
            f"{reverse('tasks:delete', args=[task.pk])}?status=completed&q=report",
        )

        self.assertRedirects(response, f"{self.list_url}?status=completed&q=report")
        self.assertFalse(TaskItem.objects.exists())

    def test_clear_completed_does_not_remove_active_tasks(self):
        TaskItem.objects.create(title="Done", completed=True)
        active = TaskItem.objects.create(title="Still working")

        response = self.client.post(reverse("tasks:clear_completed"))

        self.assertRedirects(response, f"{self.list_url}?status=all&q=")
        self.assertEqual(list(TaskItem.objects.all()), [active])


class GmailSummaryTests(TestCase):
    def test_build_summary_lists_only_active_tasks_and_counts_completed(self):
        active = TaskItem.objects.create(title="Write report")
        TaskItem.objects.create(title="Submit report", completed=True)

        summary = build_summary(
            TaskItem.objects.all(),
            date(2026, 12, 11),
        )

        self.assertIn("Active tasks: 1", summary)
        self.assertIn("Completed tasks: 1", summary)
        self.assertIn(f"{active.pk}. Write report", summary)
        self.assertNotIn("Submit report", summary)

    def test_send_daily_summary_uses_web_tasks_and_configured_recipient(self):
        TaskItem.objects.create(title="Write report")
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
            patch("web_tasks.gmail.authorize_gmail", return_value=object()),
        ):
            send_daily_summary(
                TaskItem.objects.all(),
                "person@example.com",
                Path("client_secret.json"),
                Path("token.json"),
            )

        send_request = service.users.return_value.messages.return_value.send
        raw_message = send_request.call_args.kwargs["body"]["raw"]
        message = message_from_bytes(base64.urlsafe_b64decode(raw_message))
        self.assertEqual(message["to"], "person@example.com")
        self.assertIn(
            "1. Write report",
            message.get_payload(decode=True).decode("utf-8"),
        )
