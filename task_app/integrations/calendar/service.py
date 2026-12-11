"""Task-to-calendar orchestration and local event ID mapping."""

import json
import os
import tempfile
from datetime import datetime, timedelta
from pathlib import Path


class CalendarLinkStore:
    """Persist task ID to calendar event ID mappings in a local JSON file."""
    def __init__(self, file_path):
        self.file_path = Path(file_path)
        self._links = self._load()

    def _load(self):
        try:
            data = json.loads(self.file_path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return {}
        if not isinstance(data, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in data.items()):
            raise ValueError("Calendar link file must contain a JSON object of string IDs.")
        return data

    def get(self, task_id):
        return self._links.get(str(task_id))

    def set(self, task_id, event_id):
        self._links[str(task_id)] = event_id
        self._save()

    def remove(self, task_id):
        event_id = self._links.pop(str(task_id), None)
        if event_id is not None:
            self._save()
        return event_id

    def _save(self):
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.file_path.parent,
                    prefix=f".{self.file_path.name}.", suffix=".tmp", delete=False) as file:
                temporary_path = Path(file.name)
                json.dump(self._links, file, indent=2)
                file.write("\\n")
                file.flush()
                os.fsync(file.fileno())
            os.replace(temporary_path, self.file_path)
        finally:
            if temporary_path and temporary_path.exists():
                temporary_path.unlink()


class CalendarService:
    def __init__(self, provider, link_store):
        self.provider = provider
        self.link_store = link_store

    def schedule_task(self, task, start, *, duration_minutes=30):
        if not isinstance(start, datetime) or start.tzinfo is None or start.utcoffset() is None:
            raise ValueError("Start time must include a UTC offset, for example -06:00.")
        if isinstance(duration_minutes, bool) or not isinstance(duration_minutes, int) or duration_minutes <= 0:
            raise ValueError("Duration must be a positive whole number of minutes.")
        end = start + timedelta(minutes=duration_minutes)
        description = f"Scheduled from Python Task Manager (task ID: {task.task_id})."
        event_id = self.link_store.get(task.task_id)
        if event_id:
            event = self.provider.update_event(event_id, summary=task.title, description=description, start=start, end=end)
            return event, False
        event = self.provider.create_event(summary=task.title, description=description, start=start, end=end)
        created_event_id = event.get("id")
        if not created_event_id:
            raise RuntimeError("Calendar provider did not return an event ID.")
        try:
            self.link_store.set(task.task_id, created_event_id)
        except OSError:
            self.provider.delete_event(created_event_id)
            raise
        return event, True

    def cancel_task_event(self, task_id):
        event_id = self.link_store.get(task_id)
        if event_id is None:
            return False
        self.provider.delete_event(event_id)
        self.link_store.remove(task_id)
        return True

    def upcoming_events(self, *, max_results=10):
        if isinstance(max_results, bool) or not isinstance(max_results, int) or not 1 <= max_results <= 250:
            raise ValueError("max_results must be a whole number between 1 and 250.")
        return self.provider.list_upcoming_events(max_results=max_results)
