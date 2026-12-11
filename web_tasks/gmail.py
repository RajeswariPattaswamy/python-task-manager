import base64
from datetime import date
from email.mime.text import MIMEText
from pathlib import Path


DEFAULT_TOKEN_FILE = Path.home() / ".config" / "python-task-manager" / "token.json"
GMAIL_SEND_SCOPE = ["https://www.googleapis.com/auth/gmail.send"]


def build_summary(tasks, summary_date=None):
    summary_date = summary_date or date.today()
    tasks = list(tasks)
    active_tasks = [task for task in tasks if not task.completed]
    completed_count = sum(task.completed for task in tasks)

    lines = [
        f"Daily task summary - {summary_date.isoformat()}",
        "",
        f"Active tasks: {len(active_tasks)}",
        f"Completed tasks: {completed_count}",
        "",
    ]
    if active_tasks:
        lines.extend(f"{task.pk}. {task.title}" for task in active_tasks)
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

    credentials_file = Path(credentials_file)
    token_file = Path(token_file)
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


def send_daily_summary(tasks, recipient, credentials_file, token_file):
    from googleapiclient.discovery import build

    credentials = authorize_gmail(credentials_file, token_file)
    gmail = build("gmail", "v1", credentials=credentials, cache_discovery=False)
    today = date.today()
    raw_message = encode_message(
        recipient,
        f"Task Manager daily summary - {today.isoformat()}",
        build_summary(tasks, today),
    )
    gmail.users().messages().send(
        userId="me", body={"raw": raw_message}
    ).execute()
