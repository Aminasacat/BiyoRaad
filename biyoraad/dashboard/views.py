from decimal import Decimal

from django.contrib.auth.models import User
from django.db.models import Count, Sum
from rest_framework.response import Response
from rest_framework.views import APIView

from biyoraad.billing.models import Bill, Payment
from biyoraad.reports.models import Report
from biyoraad.reports.permissions import get_role
from biyoraad.reports.serializers import ReportSerializer
from biyoraad.water_sources.models import WaterSource

from .permissions import DashboardPermission


class DashboardSummaryView(APIView):
    permission_classes = [DashboardPermission]

    def get(self, request):
        role = get_role(request.user)
        sources = WaterSource.objects.all()
        reports = Report.objects.all()

        if role not in {'administrator', 'water_officer'}:
            reports = reports.filter(submitted_by=request.user)

        source_availability_counts = dict(
            sources.values('availability_status')
            .annotate(total=Count('id'))
            .values_list('availability_status', 'total')
        )
        source_type_counts = dict(
            sources.values('source_type')
            .annotate(total=Count('id'))
            .values_list('source_type', 'total')
        )
        report_status_counts = dict(
            reports.values('status')
            .annotate(total=Count('id'))
            .values_list('status', 'total')
        )
        data = {
            'role': role,
            'total_sources': sources.count(),
            'available_sources': sources.filter(
                availability_status='available',
            ).count(),
            'total_reports': reports.count(),
            'pending_reports': reports.filter(status='pending').count(),
            'resolved_reports': reports.filter(status='resolved').count(),
            'regions_covered': sources.values('region_id').distinct().count(),
            'sources_needing_attention_total': sources.exclude(
                availability_status='available',
            ).count(),
            'source_availability': [
                {
                    'status': value,
                    'count': source_availability_counts.get(value, 0),
                }
                for value, label in WaterSource.AVAILABILITY_CHOICES
            ],
            'source_types': [
                {
                    'type': value,
                    'count': source_type_counts.get(value, 0),
                }
                for value, label in WaterSource.TYPE_CHOICES
            ],
            'report_status': [
                {
                    'status': value,
                    'count': report_status_counts.get(value, 0),
                }
                for value, label in Report.STATUS_CHOICES
            ],
            'recent_reports': ReportSerializer(
                reports.select_related(
                    'location__district__region',
                    'water_source',
                    'submitted_by',
                ).order_by('-date_submitted')[:5],
                many=True,
                context={'request': request},
            ).data,
            'sources_needing_attention': list(
                sources.exclude(availability_status='available')
                .select_related('region', 'district', 'town')
                .order_by('name')
                .values(
                    'id',
                    'name',
                    'town__name',
                    'availability_status',
                )[:5],
            ),
        }
        bills = Bill.objects.all()
        payments = Payment.objects.all()
        if role not in {'administrator', 'water_officer'}:
            bills = bills.filter(customer=request.user)
            payments = payments.filter(bill__customer=request.user)
        billed = Decimal(bills.aggregate(t=Sum('amount'))['t'] or 0)
        collected = Decimal(payments.aggregate(t=Sum('amount'))['t'] or 0)
        data['billing'] = {
            'total_billed': f'{billed:.2f}',
            'total_collected': f'{collected:.2f}',
            'outstanding': f'{billed - collected:.2f}',
            'unpaid_bills': bills.exclude(status='paid').count(),
            'overdue_bills': bills.filter(status='overdue').count(),
        }
        if role == 'administrator':
            data['total_users'] = User.objects.count()

        return Response(data)
