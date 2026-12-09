from rest_framework import serializers

from biyoraad.locations.models import Town
from biyoraad.water_sources.models import WaterSource

from .models import Report


class ReportSerializer(serializers.ModelSerializer):
    town = serializers.PrimaryKeyRelatedField(
        source='location',
        queryset=Town.objects.select_related('district__region'),
    )
    town_name = serializers.CharField(source='location.name', read_only=True)
    district = serializers.IntegerField(
        source='location.district_id',
        read_only=True,
    )
    district_name = serializers.CharField(
        source='location.district.name',
        read_only=True,
    )
    region = serializers.IntegerField(
        source='location.district.region_id',
        read_only=True,
    )
    region_name = serializers.CharField(
        source='location.district.region.name',
        read_only=True,
    )
    water_source = serializers.PrimaryKeyRelatedField(
        queryset=WaterSource.objects.all(),
        required=False,
        allow_null=True,
    )
    water_source_name = serializers.CharField(
        source='water_source.name',
        read_only=True,
        allow_null=True,
    )
    report_type_display = serializers.CharField(
        source='get_report_type_display',
        read_only=True,
    )
    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True,
    )
    submitted_by_name = serializers.SerializerMethodField()

    class Meta:
        model = Report
        fields = (
            'id',
            'title',
            'description',
            'report_type',
            'report_type_display',
            'region',
            'region_name',
            'district',
            'district_name',
            'town',
            'town_name',
            'water_source',
            'water_source_name',
            'submitted_by',
            'submitted_by_name',
            'status',
            'status_display',
            'date_submitted',
        )
        read_only_fields = (
            'id',
            'region',
            'region_name',
            'district',
            'district_name',
            'town_name',
            'water_source_name',
            'submitted_by',
            'submitted_by_name',
            'status',
            'status_display',
            'date_submitted',
        )

    def get_submitted_by_name(self, report):
        return report.submitted_by.get_full_name() or report.submitted_by.username

    def validate(self, attrs):
        town = attrs.get(
            'location',
            self.instance.location if self.instance else None,
        )
        water_source = attrs.get(
            'water_source',
            self.instance.water_source if self.instance else None,
        )
        if water_source and town and water_source.town_id != town.id:
            raise serializers.ValidationError({
                'water_source': 'Choose a water source in the selected town.',
            })
        return attrs


class ReportStatusSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True,
    )

    class Meta:
        model = Report
        fields = ('status', 'status_display')
