from django.contrib import admin
from .models import Trip, RouteStop


@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'current_location',
        'dropoff_location',
        'total_distance_miles',
        'estimated_days',
        'created_at'
    ]
    list_filter = ['created_at', 'estimated_days']
    search_fields = ['current_location', 'pickup_location', 'dropoff_location']
    readonly_fields = [
        'created_at',
        'updated_at',
        'current_lat',
        'current_lng',
        'pickup_lat',
        'pickup_lng',
        'dropoff_lat',
        'dropoff_lng',
        'total_distance_miles',
        'total_duration_hours',
        'estimated_days',
        'route_data',
        'hos_schedule'
    ]


@admin.register(RouteStop)
class RouteStopAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'trip',
        'stop_type',
        'sequence',
        'location_name',
        'duration_minutes'
    ]
    list_filter = ['stop_type']
    search_fields = ['location_name']
    ordering = ['trip', 'sequence']
