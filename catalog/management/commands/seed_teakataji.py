from django.core.management.base import BaseCommand

from core.seed import ensure_seeded


class Command(BaseCommand):
    help = 'Seed initial Teh Kataji Indonesian tea products, demo accounts, and sample orders.'

    def handle(self, *args, **options):
        ensure_seeded()
        self.stdout.write(self.style.SUCCESS('Teh Kataji initial SQLite data is ready.'))
