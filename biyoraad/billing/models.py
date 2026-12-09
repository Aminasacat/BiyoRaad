"""
BiyoRaad - billing models.

Database design by Xamda Abdi Ali (Database & Testing), aligned with the
backend by Safa: meters now attach to the shared ``water_sources.WaterSource``
and to Django users (roles come from ``accounts.Profile``). Community
complaints are handled by ``reports.Report`` so there is no second complaint
table.

Models: Meter, WaterUsage, Bill, Payment.
"""
from datetime import date
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Sum


def price_per_unit():
    return Decimal(str(getattr(settings, 'WATER_PRICE_PER_UNIT', '1.50')))


class Meter(models.Model):
    class Status(models.TextChoices):
        ACTIVE = 'active', 'Active'
        FAULTY = 'faulty', 'Faulty'
        DISCONNECTED = 'disconnected', 'Disconnected'

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='meters',
    )
    water_source = models.ForeignKey(
        'water_sources.WaterSource',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='meters',
    )
    meter_number = models.CharField(max_length=30, unique=True)
    installed_date = models.DateField()
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.ACTIVE,
    )

    class Meta:
        ordering = ['meter_number']

    def __str__(self):
        return self.meter_number


class WaterUsage(models.Model):
    """One meter reading for one date (units are cubic metres)."""

    meter = models.ForeignKey(
        Meter, on_delete=models.CASCADE, related_name='usages',
    )
    reading_date = models.DateField()
    previous_reading = models.DecimalField(
        max_digits=10, decimal_places=2, default=0,
        validators=[MinValueValidator(0)],
    )
    current_reading = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)],
    )
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='recorded_usages',
    )

    class Meta:
        ordering = ['-reading_date']
        constraints = [
            models.UniqueConstraint(
                fields=['meter', 'reading_date'],
                name='unique_reading_per_meter_date',
            ),
        ]

    @property
    def consumption(self):
        return self.current_reading - self.previous_reading

    def clean(self):
        if (
            self.current_reading is not None
            and self.previous_reading is not None
            and self.current_reading < self.previous_reading
        ):
            raise ValidationError(
                'Current reading cannot be less than previous reading.',
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.meter} - {self.reading_date}'


class Bill(models.Model):
    class Status(models.TextChoices):
        UNPAID = 'unpaid', 'Unpaid'
        PARTIAL = 'partial', 'Partially Paid'
        PAID = 'paid', 'Paid'
        OVERDUE = 'overdue', 'Overdue'

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bills',
    )
    usage = models.OneToOneField(
        WaterUsage, on_delete=models.CASCADE, related_name='bill',
    )
    amount = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)],
    )
    issued_date = models.DateField(auto_now_add=True)
    due_date = models.DateField()
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.UNPAID,
    )

    class Meta:
        ordering = ['-issued_date', '-id']

    @classmethod
    def calculate_amount(cls, usage):
        return (usage.consumption * price_per_unit()).quantize(Decimal('0.01'))

    def clean(self):
        if self.usage_id and self.customer_id:
            if self.usage.meter.customer_id != self.customer_id:
                raise ValidationError(
                    'The bill customer must be the owner of the meter.',
                )

    @property
    def total_paid(self):
        total = self.payments.aggregate(t=Sum('amount'))['t']
        return total or Decimal('0.00')

    @property
    def balance(self):
        return self.amount - self.total_paid

    def refresh_status(self, today=None):
        """Recalculate the status from payments and the due date."""
        today = today or date.today()
        if self.total_paid >= self.amount:
            self.status = self.Status.PAID
        elif self.total_paid > 0:
            self.status = self.Status.PARTIAL
        elif self.due_date < today:
            self.status = self.Status.OVERDUE
        else:
            self.status = self.Status.UNPAID
        self.save(update_fields=['status'])

    def __str__(self):
        return f'Bill #{self.pk} - {self.customer} - {self.amount}'


class Payment(models.Model):
    class Method(models.TextChoices):
        CASH = 'cash', 'Cash'
        EVC = 'evc', 'EVC Plus'
        EDAHAB = 'edahab', 'eDahab'
        BANK = 'bank', 'Bank'

    bill = models.ForeignKey(
        Bill, on_delete=models.CASCADE, related_name='payments',
    )
    amount = models.DecimalField(
        max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
    )
    method = models.CharField(
        max_length=20, choices=Method.choices, default=Method.CASH,
    )
    reference = models.CharField(max_length=60, blank=True)
    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='received_payments',
    )
    paid_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-paid_at', '-id']

    def clean(self):
        if self.bill_id and self.amount is not None:
            already = self.bill.payments.exclude(pk=self.pk).aggregate(
                t=Sum('amount'),
            )['t'] or Decimal('0.00')
            if already + self.amount > self.bill.amount:
                raise ValidationError(
                    'Payment is more than the remaining balance of the bill.',
                )
        if self.method != self.Method.CASH and not self.reference:
            raise ValidationError(
                'A reference number is required for non-cash payments.',
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
        self.bill.refresh_status()

    def __str__(self):
        return f'Payment {self.amount} for Bill #{self.bill_id}'
