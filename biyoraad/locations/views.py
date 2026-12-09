from django.db.models import Prefetch
from django.db.models.deletion import ProtectedError
from rest_framework import status, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import District, Region, Town
from .permissions import LocationPermission
from .serializers import DistrictSerializer, RegionSerializer, TownSerializer


def positive_id(request, key):
    value = request.query_params.get(key)
    if not value:
        return None
    try:
        identifier = int(value)
    except ValueError as error:
        raise ValidationError({key: 'Enter a valid ID.'}) from error
    if identifier < 1:
        raise ValidationError({key: 'Enter a valid ID.'})
    return identifier


class LocationViewSet(viewsets.ModelViewSet):
    permission_classes = [LocationPermission]

    def destroy(self, request, *args, **kwargs):
        location = self.get_object()
        try:
            self.perform_destroy(location)
        except ProtectedError as error:
            raise ValidationError({
                'detail': 'This location is used by a water source and cannot be deleted.',
            }) from error
        return Response(status=status.HTTP_204_NO_CONTENT)


class RegionViewSet(LocationViewSet):
    queryset = Region.objects.all().order_by('name')
    serializer_class = RegionSerializer


class DistrictViewSet(LocationViewSet):
    serializer_class = DistrictSerializer

    def get_queryset(self):
        districts = District.objects.select_related('region').order_by('name')
        region_id = positive_id(self.request, 'region')
        if region_id:
            districts = districts.filter(region_id=region_id)
        return districts


class TownViewSet(LocationViewSet):
    serializer_class = TownSerializer

    def get_queryset(self):
        towns = Town.objects.select_related('district__region').order_by('name')
        district_id = positive_id(self.request, 'district')
        if district_id:
            towns = towns.filter(district_id=district_id)
        return towns


class LocationOptionsView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        regions = Region.objects.prefetch_related(
            Prefetch(
                'districts',
                queryset=District.objects.prefetch_related('towns').order_by('name'),
            ),
        ).order_by('name')
        data = [
            {
                'id': region.id,
                'name': region.name,
                'districts': [
                    {
                        'id': district.id,
                        'name': district.name,
                        'towns': [
                            {'id': town.id, 'name': town.name}
                            for town in district.towns.all()
                        ],
                    }
                    for district in region.districts.all()
                ],
            }
            for region in regions
        ]
        return Response(data)
