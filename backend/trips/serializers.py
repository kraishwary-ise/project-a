from rest_framework import serializers
from .models import Trip, RouteStop


class RouteStopSerializer(serializers.ModelSerializer):
    """
    Serializer for RouteStop model
    """
    stop_type_display = serializers.CharField(source='get_stop_type_display', read_only=True)
    
    class Meta:
        model = RouteStop
        fields = [
            'id',
            'stop_type',
            'stop_type_display',
            'sequence',
            'location_name',
            'latitude',
            'longitude',
            'estimated_arrival',
            'duration_minutes',
            'distance_from_previous_miles'
        ]
        read_only_fields = ['id']


class TripSerializer(serializers.ModelSerializer):
    """
    Serializer for Trip model
    """
    stops = RouteStopSerializer(many=True, read_only=True)
    available_driving_hours = serializers.FloatField(read_only=True)
    requires_34_hour_restart = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Trip
        fields = [
            'id',
            'created_at',
            'updated_at',
            'current_location',
            'current_lat',
            'current_lng',
            'pickup_location',
            'pickup_lat',
            'pickup_lng',
            'dropoff_location',
            'dropoff_lat',
            'dropoff_lng',
            'current_cycle_used',
            'total_distance_miles',
            'total_duration_hours',
            'estimated_days',
            'route_data',
            'hos_schedule',
            'stops',
            'available_driving_hours',
            'requires_34_hour_restart'
        ]
        read_only_fields = [
            'id',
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
    
    def validate_current_cycle_used(self, value):
        """
        Validate that current_cycle_used is between 0 and 70
        """
        if value < 0 or value > 70:
            raise serializers.ValidationError(
                "Current cycle hours must be between 0 and 70"
            )
        return value


class TripPlanInputSerializer(serializers.Serializer):
    """
    Serializer for trip planning input
    """
    current_location = serializers.CharField(
        max_length=500,
        help_text="Driver's starting point"
    )
    pickup_location = serializers.CharField(
        max_length=500,
        help_text="Freight pickup location"
    )
    dropoff_location = serializers.CharField(
        max_length=500,
        help_text="Final delivery destination"
    )
    current_cycle_used = serializers.FloatField(
        default=0.0,
        min_value=0.0,
        max_value=70.0,
        help_text="Hours already on-duty in rolling 8-day window"
    )

# Made with Bob
