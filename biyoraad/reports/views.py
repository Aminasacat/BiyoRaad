from rest_framework import mixins, status, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .models import Report
from .permissions import ReportPermission, get_role
from .serializers import ReportSerializer, ReportStatusSerializer


class ReportViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = ReportSerializer
    permission_classes = [ReportPermission]

    def get_queryset(self):
        reports = Report.objects.select_related(
            'location__district__region',
            'water_source',
            'submitted_by',
        ).order_by('-date_submitted')
        role = get_role(self.request.user)
        if role in {'water_officer', 'administrator'}:
            return reports
        return reports.filter(submitted_by=self.request.user)

    def perform_create(self, serializer):
        serializer.save(submitted_by=self.request.user)

    def partial_update(self, request, *args, **kwargs):
        if set(request.data.keys()) != {'status'}:
            raise ValidationError({
                'detail': 'Only the report status can be changed here.',
            })

        report = self.get_object()
        serializer = ReportStatusSerializer(
            report,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            self.get_serializer(report).data,
            status=status.HTTP_200_OK,
        )
