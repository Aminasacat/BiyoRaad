from decimal import Decimal

from rest_framework import serializers

from biyoraad.locations.models import District, Region, Town
from .models import WaterSource


class WaterSourceSerializer(serializers.ModelSerializer):
    latitude = serializers.DecimalField(
        max_digits=9,
        decimal_places=6,
        min_value=Decimal('-90'),
        max_value=Decimal('90'),
    )
    longitude = serializers.DecimalField(
        max_digits=9,
        decimal_places=6,
        min_value=Decimal('-180'),
        max_value=Decimal('180'),
    )
    region_name = serializers.CharField(source='region.name', read_only=True)
    district_name = serializers.CharField(source='district.name', read_only=True)
    town_name = serializers.CharField(source='town.name', read_only=True)
    source_type_display = serializers.CharField(
        source='get_source_type_display',
        read_only=True,
    )
    availability_display = serializers.CharField(
        source='get_availability_status_display',
        read_only=True,
    )

    class Meta:
        model = WaterSource
        fields = (
            'id',
            'name',
            'source_type',
            'source_type_display',
            'region',
            'region_name',
            'district',
            'district_name',
            'town',
            'town_name',
            'latitude',
            'longitude',
            'availability_status',
            'availability_display',
            'description',
            'date_added',
        )
        read_only_fields = (
            'id',
            'region_name',
            'district_name',
            'town_name',
            'source_type_display',
            'availability_display',
            'date_added',
        )

    def validate(self, attrs):
        region = attrs.get(
            'region',
            self.instance.region if self.instance else None,
        )
        district = attrs.get(
            'district',
            self.instance.district if self.instance else None,
        )
        town = attrs.get(
            'town',
            self.instance.town if self.instance else None,
        )

        if region and district and district.region_id != region.id:
            raise serializers.ValidationError({
                'district': 'Choose a district in the selected region.',
            })
        if district and town and town.district_id != district.id:
            raise serializers.ValidationError({
                'town': 'Choose a town in the selected district.',
            })
        return attrs
