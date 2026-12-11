---
description: "Configure Google Calendar OAuth and schedule task events from the CLI."
---

# Google Calendar integration

The Google Calendar integration is optional. The core task manager continues to run without Google libraries, OAuth credentials, or a Google account connection.

## Capabilities

- Schedule a task as an event on the primary Google Calendar.
- Reschedule a task by updating its linked event rather than creating a duplicate.
- List upcoming events.
- Delete the calendar event linked to a task.
- Store task ID to Google event ID mappings locally.

A task's completion status and its calendar event are independent. Completing a task does not automatically delete or modify its calendar event.

## Requirements

- Python 3.11 or newer.
- A Google account with Google Calendar enabled.
- A Google Cloud project with the Google Calendar API enabled.
- OAuth 2.0 credentials configured as a Desktop app.

## Configure Google Cloud

1. Open the [Google Cloud Console](https://console.cloud.google.com/).
2. Select or create a project.
3. Enable the [Google Calendar API](https://console.cloud.google.com/marketplace/product/google/calendar-json.googleapis.com).
4. Configure the OAuth consent screen for the intended audience. If the app is in Testing mode, add your Google account as a test user.
5. Create an OAuth client ID with application type **Desktop app**.
6. Download the client JSON file. Keep it private; do not commit it to Git.

## Install optional dependencies

~~~bash
python -m pip install -r requirements-calendar.txt
~~~

## Store credentials outside source control

Create a local secrets directory and place the downloaded OAuth client file there, for example:

~~~text
.secrets/
  google-oauth-client.json
~~~

Set the credentials path before launching the application.

### Windows PowerShell

~~~powershell
$env:GOOGLE_CALENDAR_CREDENTIALS_FILE = "$PWD/.secrets/google-oauth-client.json"
~~~

### macOS or Linux

~~~bash
export GOOGLE_CALENDAR_CREDENTIALS_FILE="$PWD/.secrets/google-oauth-client.json"
~~~

The OAuth token is stored by default at .secrets/google-calendar-token.json. To use another location, set GOOGLE_CALENDAR_TOKEN_FILE. Both the client JSON and token are sensitive and must remain out of version control. The integration attempts to restrict token file permissions on platforms that support POSIX permissions.

On first use, a browser window opens for Google authorization. The application requests the calendar.events scope, which permits creating, viewing, updating, and deleting calendar events. You can revoke access through your Google Account security settings.

## Use the CLI

Run the task manager:

~~~bash
python -m task_app
~~~

The calendar menu options are:

| Option | Action |
|---|---|
| 9 | Schedule or reschedule a task in Google Calendar |
| 10 | List upcoming Google Calendar events |
| 11 | Delete the calendar event linked to a task |

When scheduling, enter a task ID, a start date/time with an explicit UTC offset, and a positive duration in minutes. Example:

~~~text
2026-12-15T14:00:00-06:00
~~~

Including the offset makes the intended local time unambiguous. Use the offset applicable to the event date.

## Local mapping and idempotency

The application stores mappings in calendar_links.json beside the configured task file. A task ID maps to a Google Calendar event ID. Scheduling an already-linked task updates that event, preventing duplicate events on normal retries.

The mapping file is local application state. It is not a Google credential, but it is excluded from Git to avoid committing user-specific data. Back it up if you need to preserve task-to-event links across machines.

## Security and limitations

- OAuth credentials and tokens must never be committed to GitHub or shared.
- The integration targets the primary Google Calendar only.
- Event creation requires an explicit user action from the CLI.
- The integration does not run a background sync process.
- Task completion does not automatically change event status.
- Local task/event mappings are not synchronized across devices.
- A remote event can be created successfully while a local disk failure prevents saving its mapping; the implementation attempts a compensating event deletion if that mapping write fails.
- The app does not currently handle Google API quota management, automatic retries, or remote edits made outside this application.

## Troubleshooting

### Missing Google dependencies

Install the optional requirements with python -m pip install -r requirements-calendar.txt.

### Credentials file not found

Check that GOOGLE_CALENDAR_CREDENTIALS_FILE points to the downloaded Desktop OAuth client JSON file and that the file is readable.

### OAuth consent or access error

Confirm that the Calendar API is enabled, the OAuth consent screen is configured, and your account is listed as a test user if the application is in Testing mode.

### Wrong event time

Provide an ISO 8601 date/time with the correct UTC offset for the event date. Central Standard Time uses -06:00; Central Daylight Time uses -05:00.
