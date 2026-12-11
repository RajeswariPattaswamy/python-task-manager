"""Google Calendar API adapter with optional local OAuth authentication."""

import os
from pathlib import Path


class GoogleCalendarClient:
    SCOPES = ["https://www.googleapis.com/auth/calendar.events"]

    def __init__(self, service):
        self._service = service

    @classmethod
    def from_environment(cls):
        """Authenticate using a Desktop OAuth client and build the API client."""
        try:
            from google.auth.transport.requests import Request
            from google.oauth2.credentials import Credentials
            from google_auth_oauthlib.flow import InstalledAppFlow
            from googleapiclient.discovery import build
        except ImportError as error:
            raise RuntimeError("Install optional dependencies with python -m pip install -r requirements-calendar.txt.") from error

        credentials_file = os.environ.get("GOOGLE_CALENDAR_CREDENTIALS_FILE")
        if not credentials_file:
            raise RuntimeError("Set GOOGLE_CALENDAR_CREDENTIALS_FILE; see docs/integrations/calendar.md.")
        credentials_path = Path(credentials_file).expanduser()
        if not credentials_path.is_file():
            raise RuntimeError(f"OAuth credentials file not found: {credentials_path}")

        token_path = Path(os.environ.get(
            "GOOGLE_CALENDAR_TOKEN_FILE",
            str(Path.cwd() / ".secrets" / "google-calendar-token.json"),
        )).expanduser()
        token_path.parent.mkdir(parents=True, exist_ok=True)

        credentials = None
        if token_path.is_file():
            credentials = Credentials.from_authorized_user_file(str(token_path), cls.SCOPES)
        if credentials and credentials.expired and credentials.refresh_token:
            credentials.refresh(Request())
        elif not credentials or not credentials.valid:
            flow = InstalledAppFlow.from_client_secrets_file(str(credentials_path), cls.SCOPES)
            credentials = flow.run_local_server(port=0)

        token_path.write_text(credentials.to_json(), encoding="utf-8")
        try:
            token_path.chmod(0o600)
        except OSError:
            pass
        service = build("calendar", "v3", credentials=credentials, cache_discovery=False)
        return cls(service)

    @staticmethod
    def _event_body(*, summary, description, start, end):
        return {"summary": summary, "description": description,
                "start": {"dateTime": start.isoformat()},
                "end": {"dateTime": end.isoformat()}}

    def create_event(self, *, summary, description, start, end):
        body = self._event_body(summary=summary, description=description, start=start, end=end)
        return self._service.events().insert(calendarId="primary", body=body).execute()

    def update_event(self, event_id, *, summary, description, start, end):
        body = self._event_body(summary=summary, description=description, start=start, end=end)
        return self._service.events().update(calendarId="primary", eventId=event_id, body=body).execute()

    def delete_event(self, event_id):
        self._service.events().delete(calendarId="primary", eventId=event_id).execute()

    def list_upcoming_events(self, *, max_results=10):
        from datetime import datetime, timezone
        result = self._service.events().list(
            calendarId="primary", timeMin=datetime.now(timezone.utc).isoformat(),
            maxResults=max_results, singleEvents=True, orderBy="startTime"
        ).execute()
        return result.get("items", [])
