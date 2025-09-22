from django.core.management.base import BaseCommand
from django.core.management import call_command
from accounts.models import NINRecord, BVNRecord
import os


class Command(BaseCommand):
    help = "Seed the database with NIN and BVN records from fixture file"

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Clear existing NIN/BVN records before seeding",
        )

    def handle(self, *args, **options):
        fixture_path = os.path.join("accounts", "fixtures", "sample_identities.json")

        if options["reset"]:
            self.stdout.write(self.style.WARNING("⚠ Clearing existing identity records..."))
            NINRecord.objects.all().delete()
            BVNRecord.objects.all().delete()
            self.stdout.write(self.style.SUCCESS("✅ Existing records cleared."))

        self.stdout.write(self.style.NOTICE("Seeding identity records from fixture..."))

        try:
            call_command("loaddata", fixture_path, verbosity=1)
            self.stdout.write(self.style.SUCCESS("✅ Identity records seeded successfully."))
        except Exception as e:
            self.stderr.write(self.style.ERROR(f"❌ Failed to seed identities: {e}"))