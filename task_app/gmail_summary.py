import argparse
import base64
import os
from datetime import date
from email.mime.text import MIMEText
from pathlib import Path

from task_app.storage import load_tasks


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_TASKS_FILE = PROJECT_ROOT / "tasks.json"
DEFAULT_TOKEN_FILE = Path.home() / ".config" / "python-task-manager" / "token.json"
GMAIL_SEND_SCOPE = ["https://www.googleapis.com/auth/gmail.send"]


def build_summary(tasks, summary_date=None):
    summary_date = summary_date or date.today()
    completed_count = sum(task.completed for task in tasks)
    active_tasks = [task for task in tasks if not task.completed]

    lines = [
        f"Daily task summary - {summary_date.isoformat()}",
        "",
        f"Active tasks: {len(active_tasks)}",
        f"Completed tasks: {completed_count}",
        "",
    ]
    if active_tasks:
        lines.extend(
            f"{task.task_id}. {task.title}"
            for task in active_tasks
        )
    else:
        lines.append("No active tasks.")
    return "\n".join(lines)


def encode_message(recipient, subject, body):
    message = MIMEText(body, "plain", "utf-8")
    message["to"] = recipient
    message["subject"] = subject
    return base64.urlsafe_b64encode(message.as_bytes()).decode("ascii")


def authorize_gmail(credentials_file, token_file):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

    credentials = None
    if token_file.exists():
        credentials = Credentials.from_authorized_user_file(
            str(token_file), GMAIL_SEND_SCOPE
        )

    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
    elif not credentials or not credentials.valid:
        if not credentials_file.is_file():
            raise FileNotFoundError(
                f"Google OAuth client file not found: {credentials_file}"
            )
        flow = InstalledAppFlow.from_client_secrets_file(
            str(credentials_file), GMAIL_SEND_SCOPE
        )
        credentials = flow.run_local_server(port=0)

    token_file.parent.mkdir(parents=True, exist_ok=True)
    token_file.write_text(credentials.to_json(), encoding="utf-8")
    return credentials


def send_summary(tasks_file, credentials_file, token_file, recipient):
    from googleapiclient.discovery import build

    tasks = load_tasks(tasks_file)
    credentials = authorize_gmail(credentials_file, token_file)
    gmail = build("gmail", "v1", credentials=credentials, cache_discovery=False)
    today = date.today()
    body = build_summary(tasks, today)
    raw_message = encode_message(
        recipient,
        f"Task Manager daily summary - {today.isoformat()}",
        body,
    )
    gmail.users().messages().send(
        userId="me", body={"raw": raw_message}
    ).execute()
    return recipient


def main():
    parser = argparse.ArgumentParser(
        description="Send today's task summary to an email address using Gmail."
    )
    parser.add_argument(
        "--tasks-file",
        type=Path,
        default=DEFAULT_TASKS_FILE,
        help="Path to the task JSON file (default: tasks.json in the project).",
    )
    parser.add_argument(
        "--credentials",
        type=Path,
        default=os.environ.get("GOOGLE_OAUTH_CLIENT_FILE"),
        help=(
            "Path to the Google OAuth desktop-app client JSON file. "
            "May also be set with GOOGLE_OAUTH_CLIENT_FILE."
        ),
    )
    parser.add_argument(
        "--token",
        type=Path,
        default=DEFAULT_TOKEN_FILE,
        help=f"Path for the local OAuth token (default: {DEFAULT_TOKEN_FILE}).",
    )
    parser.add_argument(
        "--recipient",
        default=os.environ.get("GMAIL_RECIPIENT"),
        help="Email address for the daily summary (or set GMAIL_RECIPIENT).",
    )
    args = parser.parse_args()

    if args.credentials is None:
        parser.error(
            "provide --credentials or set GOOGLE_OAUTH_CLIENT_FILE "
            "to your Google OAuth client JSON file"
        )
    if not args.recipient:
        parser.error(
            "provide --recipient or set GMAIL_RECIPIENT to the destination address"
        )

    recipient = send_summary(
        args.tasks_file, args.credentials, args.token, args.recipient
    )
    print(f"Daily summary sent to {recipient}.")


if __name__ == "__main__":
    main()
