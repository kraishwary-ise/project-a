from django.db import models
from django.utils import timezone


class Trip(models.Model):
    """
    Model representing a truck trip with HOS calculations
    """
    # Trip identification
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Location inputs
    current_location = models.CharField(max_length=500, help_text="Driver's starting point")
    current_lat = models.FloatField(null=True, blank=True)
    current_lng = models.FloatField(null=True, blank=True)
    
    pickup_location = models.CharField(max_length=500, help_text="Freight pickup location")
    pickup_lat = models.FloatField(null=True, blank=True)
    pickup_lng = models.FloatField(null=True, blank=True)
    
    dropoff_location = models.CharField(max_length=500, help_text="Final delivery destination")
    dropoff_lat = models.FloatField(null=True, blank=True)
    dropoff_lng = models.FloatField(null=True, blank=True)
    
    # HOS inputs
    current_cycle_used = models.FloatField(
        default=0.0,
        help_text="Hours already on-duty in rolling 8-day window (0-70)"
    )
    
    # Calculated route data
    total_distance_miles = models.FloatField(null=True, blank=True)
    total_duration_hours = models.FloatField(null=True, blank=True)
    estimated_days = models.IntegerField(null=True, blank=True)
    
    # Route segments (stored as JSON)
    route_data = models.JSONField(null=True, blank=True, help_text="Complete route with segments")
    
    # HOS calculations
    hos_schedule = models.JSONField(null=True, blank=True, help_text="Calculated HOS schedule")
    
    class Meta:
        ordering = ['-created_at']
        
    def __str__(self):
        return f"Trip {self.id}: {self.current_location} → {self.dropoff_location}"
    
    @property
    def available_driving_hours(self):
        """Calculate available driving hours in 70-hour cycle"""
        return max(0, 70 - self.current_cycle_used)
    
    @property
    def requires_34_hour_restart(self):
        """Check if 34-hour restart is needed"""
        return self.current_cycle_used >= 70


class RouteStop(models.Model):
    """
    Model representing stops along the route (fuel, rest, pickup, dropoff)
    """
    STOP_TYPES = [
        ('PICKUP', 'Pickup'),
        ('DROPOFF', 'Dropoff'),
        ('FUEL', 'Fuel Stop'),
        ('REST', 'Rest Stop'),
        ('BREAK', '30-min Break'),
    ]
    
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name='stops')
    stop_type = models.CharField(max_length=20, choices=STOP_TYPES)
    sequence = models.IntegerField(help_text="Order in the route")
    
    # Location
    location_name = models.CharField(max_length=500)
    latitude = models.FloatField()
    longitude = models.FloatField()
    
    # Timing
    estimated_arrival = models.DateTimeField(null=True, blank=True)
    duration_minutes = models.IntegerField(default=0, help_text="Stop duration in minutes")
    
    # Distance from previous stop
    distance_from_previous_miles = models.FloatField(default=0.0)
    
    class Meta:
        ordering = ['trip', 'sequence']
        
    def __str__(self):
        return f"{self.get_stop_type_display()} at {self.location_name}"
