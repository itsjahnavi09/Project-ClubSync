
from django.core.management.base import BaseCommand
from monitoring.ml import train_real_activity_model


class Command(BaseCommand):
    help = "Train Isolation Forest using real ClubSync activity"

    def add_arguments(self, parser):
        parser.add_argument(
            '--check',
            action='store_true',
            help='Check available data without training'
        )

    def handle(self, *args, **options):

        result = train_real_activity_model(
            preview=options['check']
        )

        self.stdout.write(
            f"Recorded user-hour windows: "
            f"{result['total_windows']}"
        )

        self.stdout.write(
            f"Eligible training windows: "
            f"{result['eligible_windows']}"
        )

        self.stdout.write(
            f"Days represented: "
            f"{result['distinct_days']}"
        )

        if options['check']:
            if (
                result['eligible_windows'] >= result['min_samples']
                and result['distinct_days'] >= result['min_days']
            ):
                self.stdout.write(
                    self.style.SUCCESS(
                        "Enough data available for training."
                    )
                )
            else:
                self.stdout.write(
                    self.style.WARNING(
                        "Not enough real activity yet."
                    )
                )

        elif result['trained']:
            self.stdout.write(
                self.style.SUCCESS(
                    "Real activity model trained successfully!"
                )
            )

        else:
            self.stdout.write(
                self.style.WARNING(
                    "Insufficient data. Existing model unchanged."
                )
            )
