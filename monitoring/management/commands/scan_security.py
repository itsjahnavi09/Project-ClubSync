
from django.core.management.base import (
    BaseCommand,
    CommandError
)

from monitoring.ml import scan_activity


class Command(BaseCommand):
    help = "Scan ClubSync user activity for anomalies"

    def handle(self, *args, **options):

        result = scan_activity()

        if result is None:
            raise CommandError(
                "ML model not found. "
                "Run train_activity_model first."
            )

        new_alerts, detected = result

        self.stdout.write(
            self.style.SUCCESS(
                f"Security scan complete. "
                f"Detected patterns: {detected}. "
                f"New alerts: {new_alerts}."
            )
        )
