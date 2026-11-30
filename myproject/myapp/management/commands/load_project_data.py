from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.contrib.auth.models import User
import sys

class Command(BaseCommand):
    help = 'Automatically loads exported clinical, patient, and doctor data into PostgreSQL or SQLite if not already populated'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force reload data even if records already exist',
        )

    def handle(self, *args, **options):
        force = options.get('force', False)
        user_count = User.objects.count()

        if user_count > 0 and not force:
            self.stdout.write(self.style.WARNING(
                f'Database already contains {user_count} user(s). Skipping automatic data loading. '
                'Use --force to reload fixture data.'
            ))
            return

        self.stdout.write(self.style.NOTICE('Loading clinical fixture data into database...'))
        try:
            call_command('loaddata', 'myapp/fixtures/initial_data.json')
            self.stdout.write(self.style.SUCCESS('Successfully loaded initial clinical data into database!'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Failed to load fixture data: {e}'))
            sys.exit(1)
