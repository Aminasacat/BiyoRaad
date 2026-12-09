from rest_framework import serializers

from .models import District, Region, Town


class RegionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Region
        fields = ('id', 'name')
        read_only_fields = ('id',)


class DistrictSerializer(serializers.ModelSerializer):
    region_name = serializers.CharField(source='region.name', read_only=True)

    def validate(self, attrs):
        region = attrs.get('region')
        if (
            self.instance
            and region
            and region.id != self.instance.region_id
            and self.instance.water_sources.exists()
        ):
            raise serializers.ValidationError({
                'region': 'A district used by water sources cannot be moved.',
            })
        return attrs

    class Meta:
        model = District
        fields = ('id', 'name', 'region', 'region_name')
        read_only_fields = ('id', 'region_name')


class TownSerializer(serializers.ModelSerializer):
    district_name = serializers.CharField(source='district.name', read_only=True)
    region_name = serializers.CharField(
        source='district.region.name',
        read_only=True,
    )

    def validate(self, attrs):
        district = attrs.get('district')
        if (
            self.instance
            and district
            and district.id != self.instance.district_id
            and self.instance.water_sources.exists()
        ):
            raise serializers.ValidationError({
                'district': 'A town used by water sources cannot be moved.',
            })
        return attrs

    class Meta:
        model = Town
        fields = ('id', 'name', 'district', 'district_name', 'region_name')
        read_only_fields = ('id', 'district_name', 'region_name')
