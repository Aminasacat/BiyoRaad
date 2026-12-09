from rest_framework import filters, viewsets
from rest_framework.exceptions import ValidationError

from .models import WaterSource
from .permissions import WaterSourcePermission
from .serializers import WaterSourceSerializer


class WaterSourceViewSet(viewsets.ModelViewSet):
    serializer_class = WaterSourceSerializer
    permission_classes = [WaterSourcePermission]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name']

    def get_queryset(self):
        sources = WaterSource.objects.select_related(
            'region',
            'district',
            'town',
        ).order_by('name')

        source_type = self.request.query_params.get('source_type')
        availability = self.request.query_params.get('availability_status')
        region_id = self.request.query_params.get('region')

        if source_type:
            sources = sources.filter(source_type=source_type)
        if availability:
            sources = sources.filter(availability_status=availability)
        if region_id:
            try:
                region_id = int(region_id)
            except ValueError as error:
                raise ValidationError({
                    'region': 'Enter a valid region ID.',
                }) from error
            if region_id < 1:
                raise ValidationError({
                    'region': 'Enter a valid region ID.',
                })
            sources = sources.filter(region_id=region_id)
        return sources
