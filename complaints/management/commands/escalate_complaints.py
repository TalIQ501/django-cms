from django.core.management.base import BaseCommand

from complaints.services import get_overdue_complaints, escalate_complaint

class Command(BaseCommand):
    help = "Escalate complaints when not attended"

    def handle(self, *args, **options):
        overdue = get_overdue_complaints()
        count = 0

        for complaint in overdue:
            try:
                escalate_complaint(complaint)
                count += 1
            except Exception:
                self.stderr.write(
                    self.style.ERROR(f"Failed to escalate complaint")
                )

        self.stdout.write(
            self.style.SUCCESS(f"Escalated {count} complaint(s)")
        )