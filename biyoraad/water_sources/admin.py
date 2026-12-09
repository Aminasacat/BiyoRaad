from django.contrib import admin
from .models import WaterSource


@admin.register(WaterSource)
class WaterSourceAdmin(admin.ModelAdmin):
    list_display = ('name', 'source_type', 'town', 'availability_status', 'date_added')
    list_filter = ('source_type', 'availability_status', 'region')
    search_fields = ('name', 'town__name', 'district__name', 'region__name')
