from datetime import date

from django.core.management.base import BaseCommand

from biyoraad.billing.models import Bill


class Command(BaseCommand):
    help = 'Mark unpaid bills whose due date has passed as overdue.'

    def handle(self, *args, **options):
        updated = Bill.objects.filter(
            status=Bill.Status.UNPAID, due_date__lt=date.today(),
        ).update(status=Bill.Status.OVERDUE)
        self.stdout.write(f'{updated} bill(s) marked overdue.')
