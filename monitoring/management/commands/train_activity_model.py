
from django.core.management.base import BaseCommand
from monitoring.ml import train_demo_model


class Command(BaseCommand):
    help = 'Train the demo Isolation Forest model'

    def handle(self, *args, **options):
        train_demo_model()

        self.stdout.write(
            self.style.SUCCESS(
                'Demo Isolation Forest model trained successfully.'
            )
        )
