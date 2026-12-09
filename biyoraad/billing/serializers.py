from decimal import Decimal

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from biyoraad.water_sources.models import WaterSource

from .models import Bill, Meter, Payment, WaterUsage


def _full_name(user):
    return user.get_full_name() or user.username


class MeterSerializer(serializers.ModelSerializer):
    customer = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    customer_name = serializers.SerializerMethodField()
    water_source = serializers.PrimaryKeyRelatedField(
        queryset=WaterSource.objects.all(), required=False, allow_null=True,
    )
    water_source_name = serializers.CharField(
        source='water_source.name', read_only=True, allow_null=True,
    )
    status_display = serializers.CharField(
        source='get_status_display', read_only=True,
    )
    last_reading = serializers.SerializerMethodField()

    class Meta:
        model = Meter
        fields = (
            'id', 'customer', 'customer_name', 'water_source',
            'water_source_name', 'meter_number', 'installed_date', 'status',
            'status_display', 'last_reading',
        )

    def get_customer_name(self, meter):
        return _full_name(meter.customer)

    def get_last_reading(self, meter):
        latest = meter.usages.order_by('-reading_date', '-id').first()
        return str(latest.current_reading) if latest else '0.00'


class WaterUsageSerializer(serializers.ModelSerializer):
    meter_number = serializers.CharField(
        source='meter.meter_number', read_only=True,
    )
    consumption = serializers.DecimalField(
        max_digits=10, decimal_places=2, read_only=True,
    )
    previous_reading = serializers.DecimalField(
        max_digits=10, decimal_places=2, required=False,
    )
    bill_id = serializers.SerializerMethodField()
    bill_amount = serializers.SerializerMethodField()

    class Meta:
        model = WaterUsage
        fields = (
            'id', 'meter', 'meter_number', 'reading_date',
            'previous_reading', 'current_reading', 'consumption',
            'bill_id', 'bill_amount',
        )

    def _bill(self, usage):
        return getattr(usage, 'bill', None)

    def get_bill_id(self, usage):
        bill = self._bill(usage)
        return bill.id if bill else None

    def get_bill_amount(self, usage):
        bill = self._bill(usage)
        return str(bill.amount) if bill else None

    def validate(self, attrs):
        meter = attrs['meter']
        if meter.status != Meter.Status.ACTIVE:
            raise serializers.ValidationError(
                {'meter': 'Readings can only be added to an active meter.'},
            )
        if 'previous_reading' not in attrs:
            latest = meter.usages.order_by('-reading_date', '-id').first()
            attrs['previous_reading'] = (
                latest.current_reading if latest else Decimal('0.00')
            )
        usage = WaterUsage(**attrs)
        try:
            usage.full_clean(validate_unique=False)
        except DjangoValidationError as error:
            raise serializers.ValidationError(error.message_dict)
        if WaterUsage.objects.filter(
            meter=meter, reading_date=attrs['reading_date'],
        ).exists():
            raise serializers.ValidationError(
                {'reading_date': 'This meter already has a reading on that date.'},
            )
        return attrs


class BillSerializer(serializers.ModelSerializer):
    customer_name = serializers.SerializerMethodField()
    meter_number = serializers.CharField(
        source='usage.meter.meter_number', read_only=True,
    )
    consumption = serializers.DecimalField(
        source='usage.consumption', max_digits=10, decimal_places=2,
        read_only=True,
    )
    reading_date = serializers.DateField(
        source='usage.reading_date', read_only=True,
    )
    total_paid = serializers.DecimalField(
        max_digits=10, decimal_places=2, read_only=True,
    )
    balance = serializers.DecimalField(
        max_digits=10, decimal_places=2, read_only=True,
    )
    status_display = serializers.CharField(
        source='get_status_display', read_only=True,
    )

    class Meta:
        model = Bill
        fields = (
            'id', 'customer', 'customer_name', 'meter_number', 'usage',
            'reading_date', 'consumption', 'amount', 'total_paid', 'balance',
            'issued_date', 'due_date', 'status', 'status_display',
        )
        read_only_fields = fields

    def get_customer_name(self, bill):
        return _full_name(bill.customer)


class PaymentSerializer(serializers.ModelSerializer):
    bill = serializers.PrimaryKeyRelatedField(queryset=Bill.objects.all())
    method_display = serializers.CharField(
        source='get_method_display', read_only=True,
    )
    bill_status = serializers.CharField(
        source='bill.status', read_only=True,
    )
    bill_balance = serializers.DecimalField(
        source='bill.balance', max_digits=10, decimal_places=2, read_only=True,
    )

    class Meta:
        model = Payment
        fields = (
            'id', 'bill', 'amount', 'method', 'method_display', 'reference',
            'paid_at', 'bill_status', 'bill_balance',
        )
        read_only_fields = ('id', 'paid_at')

    def validate(self, attrs):
        payment = Payment(**attrs)
        try:
            payment.clean()
            payment.full_clean(exclude=['received_by'], validate_unique=False)
        except DjangoValidationError as error:
            raise serializers.ValidationError(error.message_dict
                                              if hasattr(error, 'error_dict')
                                              else {'detail': error.messages})
        return attrs
