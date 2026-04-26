from django.db import models
from django.utils import timezone
from trips.models import Trip


class DailyLogSheet(models.Model):
    """
    Model representing a single day's ELD log sheet
    """
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name='log_sheets')
    log_date = models.DateField(help_text="Date for this log sheet")
    
    # Header information
    carrier_name = models.CharField(max_length=200, default="Carrier Name", blank=True)
    main_office_address = models.CharField(max_length=500, blank=True)
    vehicle_number = models.CharField(max_length=50, blank=True)
    shipping_doc_number = models.CharField(max_length=100, blank=True)
    
    # Daily totals
    total_miles = models.FloatField(default=0.0)
    off_duty_hours = models.FloatField(default=0.0)
    sleeper_berth_hours = models.FloatField(default=0.0)
    driving_hours = models.FloatField(default=0.0)
    on_duty_not_driving_hours = models.FloatField(default=0.0)
    
    # Duty status timeline (stored as JSON)
    duty_status_timeline = models.JSONField(
        default=list,
        help_text="Timeline of duty status changes throughout the day"
    )
    
    # Remarks
    remarks = models.JSONField(
        default=list,
        help_text="Location remarks at each duty status change"
    )
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['trip', 'log_date']
        unique_together = ['trip', 'log_date']
        
    def __str__(self):
        return f"Log Sheet for Trip {self.trip.id} - {self.log_date}"
    
    @property
    def total_hours(self):
        """Calculate total hours (should equal 24)"""
        return (
            self.off_duty_hours +
            self.sleeper_berth_hours +
            self.driving_hours +
            self.on_duty_not_driving_hours
        )
    
    @property
    def is_valid(self):
        """Check if log sheet totals 24 hours"""
        return abs(self.total_hours - 24.0) < 0.1  # Allow small floating point errors


class DutyStatusEntry(models.Model):
    """
    Model representing a single duty status entry on a log sheet
    """
    DUTY_STATUS_CHOICES = [
        ('OFF_DUTY', 'Off Duty'),
        ('SLEEPER_BERTH', 'Sleeper Berth'),
        ('DRIVING', 'Driving'),
        ('ON_DUTY_NOT_DRIVING', 'On Duty (Not Driving)'),
    ]
    
    log_sheet = models.ForeignKey(
        DailyLogSheet,
        on_delete=models.CASCADE,
        related_name='duty_entries'
    )
    
    duty_status = models.CharField(max_length=30, choices=DUTY_STATUS_CHOICES)
    start_time = models.TimeField(help_text="Start time of this duty status")
    end_time = models.TimeField(help_text="End time of this duty status")
    duration_hours = models.FloatField(help_text="Duration in hours")
    
    # Location information
    location = models.CharField(max_length=500, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    
    # Additional notes
    remarks = models.TextField(blank=True)
    
    class Meta:
        ordering = ['log_sheet', 'start_time']
        verbose_name_plural = 'Duty status entries'
        
    def __str__(self):
        return f"{self.get_duty_status_display()}: {self.start_time} - {self.end_time}"
