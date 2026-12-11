import os
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from web_tasks.gmail import DEFAULT_TOKEN_FILE, send_daily_summary
from web_tasks.models import TaskItem


class Command(BaseCommand):
    help = "Email a daily summary of the Django web app's tasks using Gmail."

    def add_arguments(self, parser):
        parser.add_argument(
            "--credentials",
            default=os.environ.get("GOOGLE_OAUTH_CLIENT_FILE"),
            help="Google OAuth desktop-app client JSON path.",
        )
        parser.add_argument(
            "--recipient",
            default=os.environ.get("GMAIL_RECIPIENT"),
            help="Destination email address.",
        )
        parser.add_argument(
            "--token",
            default=os.environ.get("GOOGLE_OAUTH_TOKEN_FILE", DEFAULT_TOKEN_FILE),
            help="OAuth token path.",
        )

    def handle(self, *args, **options):
        if not options["credentials"]:
            raise CommandError(
                "Provide --credentials or set GOOGLE_OAUTH_CLIENT_FILE."
            )
        if not options["recipient"]:
            raise CommandError("Provide --recipient or set GMAIL_RECIPIENT.")

        try:
            send_daily_summary(
                TaskItem.objects.all(),
                options["recipient"],
                Path(options["credentials"]),
                Path(options["token"]),
            )
        except FileNotFoundError as error:
            raise CommandError(str(error)) from error

        self.stdout.write(
            self.style.SUCCESS(f"Daily summary sent to {options['recipient']}.")
        )
