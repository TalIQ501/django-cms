from django.core.management.base import BaseCommand

from complaints.services import get_overdue_complaints, escalate_complaint

class Command(BaseCommand):
    help = "Escalate complaints when not attended"

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be escalated without commiting changes'
        )

    def handle(self, *args, **options):
        overdue = get_overdue_complaints()

        if options['dry_run']:
            self.stdout.write(f'Would escalate {len(overdue)} complaint(s).')
            for complaint in overdue:
                self.stdout.write(f'  - Complaint #{complaint.id}')
            return

        count = 0

        for complaint in overdue:
            try:
                escalate_complaint(complaint)
                count += 1
            except Exception as err:
                self.stderr.write(
                    self.style.ERROR(f"Failed to escalate complaint #{complaint.id} : {err}")
                )

        self.stdout.write(
            self.style.SUCCESS(f"Escalated {count} complaint(s)")
        )