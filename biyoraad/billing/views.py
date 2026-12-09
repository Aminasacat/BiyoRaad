from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone
from rest_framework import mixins, viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from biyoraad.reports.permissions import get_role

from .models import Bill, Meter, Payment, WaterUsage
from .permissions import BillingPermission, STAFF_ROLES
from .serializers import (
    BillSerializer,
    MeterSerializer,
    PaymentSerializer,
    WaterUsageSerializer,
)


class OwnedQuerysetMixin:
    owner_field = 'customer'

    def scoped(self, queryset):
        if get_role(self.request.user) in STAFF_ROLES:
            return queryset
        return queryset.filter(**{self.owner_field: self.request.user})


class MeterViewSet(OwnedQuerysetMixin,
                   viewsets.ModelViewSet):
    serializer_class = MeterSerializer
    permission_classes = [BillingPermission]
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']

    def get_queryset(self):
        return self.scoped(
            Meter.objects.select_related('customer', 'water_source'),
        )


class WaterUsageViewSet(OwnedQuerysetMixin, mixins.ListModelMixin,
                        mixins.RetrieveModelMixin, mixins.CreateModelMixin,
                        viewsets.GenericViewSet):
    """Staff record a reading; a bill is created for it automatically."""

    serializer_class = WaterUsageSerializer
    permission_classes = [BillingPermission]
    owner_field = 'meter__customer'

    def get_queryset(self):
        return self.scoped(
            WaterUsage.objects.select_related('meter', 'bill'),
        )

    @transaction.atomic
    def perform_create(self, serializer):
        usage = serializer.save(recorded_by=self.request.user)
        days = int(getattr(settings, 'BILL_DUE_DAYS', 30))
        Bill.objects.create(
            customer=usage.meter.customer,
            usage=usage,
            amount=Bill.calculate_amount(usage),
            due_date=timezone.localdate() + timedelta(days=days),
        )


class BillViewSet(OwnedQuerysetMixin, mixins.ListModelMixin,
                  mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = BillSerializer
    permission_classes = [BillingPermission]

    def get_queryset(self):
        return self.scoped(
            Bill.objects.select_related(
                'customer', 'usage__meter',
            ).prefetch_related('payments'),
        )


class PaymentViewSet(OwnedQuerysetMixin, mixins.ListModelMixin,
                     mixins.RetrieveModelMixin, mixins.CreateModelMixin,
                     viewsets.GenericViewSet):
    serializer_class = PaymentSerializer
    permission_classes = [BillingPermission]
    owner_field = 'bill__customer'
    member_can_create = True

    def get_queryset(self):
        return self.scoped(Payment.objects.select_related('bill'))

    def perform_create(self, serializer):
        bill = serializer.validated_data['bill']
        role = get_role(self.request.user)
        if role not in STAFF_ROLES and bill.customer_id != self.request.user.id:
            raise PermissionDenied('You can only pay your own bills.')
        serializer.save(received_by=self.request.user)
