from django.contrib import admin
from .models import DailyLogSheet, DutyStatusEntry


@admin.register(DailyLogSheet)
class DailyLogSheetAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'trip',
        'log_date',
        'total_miles',
        'total_hours',
        'is_valid'
    ]
    list_filter = ['log_date']
    search_fields = ['trip__id', 'carrier_name']
    readonly_fields = ['created_at', 'total_hours', 'is_valid']


@admin.register(DutyStatusEntry)
class DutyStatusEntryAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'log_sheet',
        'duty_status',
        'start_time',
        'end_time',
        'duration_hours',
        'location'
    ]
    list_filter = ['duty_status']
    search_fields = ['location', 'remarks']

# Made with Bob
