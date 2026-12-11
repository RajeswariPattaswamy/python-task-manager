"""Provider contract for calendar integrations."""

from datetime import datetime
from typing import Protocol


class CalendarProvider(Protocol):
    def create_event(self, *, summary: str, description: str, start: datetime, end: datetime) -> dict:
        """Create an event and return the provider's event resource."""
    def update_event(self, event_id: str, *, summary: str, description: str, start: datetime, end: datetime) -> dict:
        """Update an existing event and return the provider's event resource."""
    def delete_event(self, event_id: str) -> None:
        """Delete an event by provider event ID."""
    def list_upcoming_events(self, *, max_results: int = 10) -> list[dict]:
        """Return upcoming events ordered by start time."""
