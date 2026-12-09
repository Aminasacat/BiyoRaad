from django.contrib import admin
from .models import Report


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'report_type',
        'location',
        'water_source',
        'submitted_by',
        'status',
        'date_submitted',
    )
    list_filter = ('report_type', 'status', 'date_submitted')
    search_fields = (
        'title',
        'location__name',
        'location__district__name',
        'location__district__region__name',
        'submitted_by__username',
    )
