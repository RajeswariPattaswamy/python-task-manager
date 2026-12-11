import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from task_app.integrations.calendar.service import CalendarLinkStore, CalendarService
from task_app.models import Task


class FakeCalendarProvider:
    def __init__(self):
        self.events = {}
        self.next_id = 1
    def create_event(self, *, summary, description, start, end):
        event_id = f"event-{self.next_id}"
        self.next_id += 1
        event = {"id": event_id, "summary": summary, "description": description,
                 "start": {"dateTime": start.isoformat()}, "end": {"dateTime": end.isoformat()}}
        self.events[event_id] = event
        return event
    def update_event(self, event_id, *, summary, description, start, end):
        event = {"id": event_id, "summary": summary, "description": description,
                 "start": {"dateTime": start.isoformat()}, "end": {"dateTime": end.isoformat()}}
        self.events[event_id] = event
        return event
    def delete_event(self, event_id):
        self.events.pop(event_id, None)
    def list_upcoming_events(self, *, max_results=10):
        return list(self.events.values())[:max_results]


class CalendarIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.provider = FakeCalendarProvider()
        self.store = CalendarLinkStore(Path(self.temp.name) / "calendar_links.json")
        self.service = CalendarService(self.provider, self.store)
        self.task = Task(1, "Prepare design review")
        self.start = datetime.fromisoformat("2026-12-15T14:00:00-06:00")

    def test_store_persists_mapping(self):
        self.store.set(1, "event-1")
        self.assertEqual(CalendarLinkStore(self.store.file_path).get(1), "event-1")

    def test_invalid_mapping_file_is_rejected(self):
        self.store.file_path.write_text('["bad"]', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "JSON object"):
            CalendarLinkStore(self.store.file_path)

    def test_schedule_creates_event_with_duration(self):
        event, created = self.service.schedule_task(self.task, self.start, duration_minutes=45)
        self.assertTrue(created)
        self.assertEqual(event["end"]["dateTime"], "2026-12-15T14:45:00-06:00")
        self.assertEqual(self.store.get(1), event["id"])

    def test_reschedule_updates_existing_event_without_duplicate(self):
        first, _ = self.service.schedule_task(self.task, self.start)
        later = datetime.fromisoformat("2026-12-15T15:00:00-06:00")
        second, created = self.service.schedule_task(self.task, later)
        self.assertFalse(created)
        self.assertEqual(first["id"], second["id"])
        self.assertEqual(len(self.provider.events), 1)

    def test_cancel_deletes_event_and_mapping(self):
        event, _ = self.service.schedule_task(self.task, self.start)
        self.assertTrue(self.service.cancel_task_event(1))
        self.assertNotIn(event["id"], self.provider.events)
        self.assertIsNone(self.store.get(1))
        self.assertFalse(self.service.cancel_task_event(1))

    def test_start_time_requires_utc_offset(self):
        with self.assertRaisesRegex(ValueError, "UTC offset"):
            self.service.schedule_task(self.task, datetime(2026, 12, 15, 14, 0))

    def test_duration_must_be_positive(self):
        with self.assertRaisesRegex(ValueError, "positive"):
            self.service.schedule_task(self.task, self.start, duration_minutes=0)

    def test_event_limit_is_validated(self):
        with self.assertRaisesRegex(ValueError, "between 1 and 250"):
            self.service.upcoming_events(max_results=0)


if __name__ == "__main__":
    unittest.main()
