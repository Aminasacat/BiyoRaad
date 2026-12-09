from django.contrib import admin

from .models import Bill, Meter, Payment, WaterUsage


@admin.register(Meter)
class MeterAdmin(admin.ModelAdmin):
    list_display = (
        'meter_number', 'customer', 'water_source', 'status', 'installed_date',
    )
    list_filter = ('status',)
    search_fields = ('meter_number', 'customer__username')


@admin.register(WaterUsage)
class WaterUsageAdmin(admin.ModelAdmin):
    list_display = (
        'meter', 'reading_date', 'previous_reading', 'current_reading',
        'consumption',
    )
    list_filter = ('reading_date',)
    search_fields = ('meter__meter_number',)


@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'amount', 'due_date', 'status')
    list_filter = ('status',)
    search_fields = ('customer__username',)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('bill', 'amount', 'method', 'reference', 'paid_at')
    list_filter = ('method',)
