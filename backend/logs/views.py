from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.http import HttpResponse
from datetime import datetime, timedelta

from .models import DailyLogSheet, DutyStatusEntry
from .eld_generator import ELDLogGenerator
from trips.models import Trip


class LogSheetViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for ELD log sheet operations
    """
    queryset = DailyLogSheet.objects.all()
    
    @action(detail=False, methods=['get'], url_path='trip/(?P<trip_id>[^/.]+)')
    def get_trip_logs(self, request, trip_id=None):
        """
        GET /api/logs/trip/{trip_id}/
        Get all log sheets for a trip
        """
        try:
            trip = Trip.objects.get(id=trip_id)
        except Trip.DoesNotExist:
            return Response(
                {'error': 'Trip not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Generate log sheets if they don't exist
        if not trip.log_sheets.exists():
            self._generate_log_sheets_for_trip(trip)
        
        log_sheets = trip.log_sheets.all()
        
        # Serialize log sheet data
        data = []
        for log_sheet in log_sheets:
            data.append({
                'id': log_sheet.id,
                'log_date': log_sheet.log_date.isoformat(),
                'total_miles': log_sheet.total_miles,
                'off_duty_hours': log_sheet.off_duty_hours,
                'sleeper_berth_hours': log_sheet.sleeper_berth_hours,
                'driving_hours': log_sheet.driving_hours,
                'on_duty_not_driving_hours': log_sheet.on_duty_not_driving_hours,
                'total_hours': log_sheet.total_hours,
                'is_valid': log_sheet.is_valid,
                'duty_status_timeline': log_sheet.duty_status_timeline,
                'remarks': log_sheet.remarks
            })
        
        return Response(data)
    
    @action(detail=False, methods=['get'], url_path='trip/(?P<trip_id>[^/.]+)/export')
    def export_trip_logs(self, request, trip_id=None):
        """
        GET /api/logs/trip/{trip_id}/export/
        Export log sheets as PDF
        """
        try:
            trip = Trip.objects.get(id=trip_id)
        except Trip.DoesNotExist:
            return Response(
                {'error': 'Trip not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Generate log sheets if they don't exist
        if not trip.log_sheets.exists():
            self._generate_log_sheets_for_trip(trip)
        
        log_sheets = trip.log_sheets.all()
        
        if not log_sheets:
            return Response(
                {'error': 'No log sheets found for this trip'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Generate PDF for first log sheet (in production, combine all sheets)
        log_sheet = log_sheets.first()
        generator = ELDLogGenerator()
        
        trip_data = {
            'carrier_name': log_sheet.carrier_name,
            'vehicle_number': log_sheet.vehicle_number,
            'total_miles': log_sheet.total_miles
        }
        
        pdf_buffer = generator.generate_log_sheet(
            log_date=log_sheet.log_date,
            duty_timeline=log_sheet.duty_status_timeline,
            trip_data=trip_data,
            output_format='pdf'
        )
        
        # Return PDF response
        response = HttpResponse(pdf_buffer.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="eld_log_{trip.id}_{log_sheet.log_date}.pdf"'
        
        return response
    
    def _generate_log_sheets_for_trip(self, trip: Trip):
        """
        Generate log sheets for a trip based on HOS schedule
        """
        if not trip.hos_schedule:
            return
        
        start_date = datetime.now().date()
        estimated_days = trip.estimated_days or 1
        
        # Create log sheets for each day
        for day in range(estimated_days):
            log_date = start_date + timedelta(days=day)
            
            # Calculate daily totals from HOS schedule
            duty_timeline = self._extract_daily_timeline(
                trip.hos_schedule,
                day,
                trip
            )
            
            # Calculate totals
            totals = self._calculate_daily_totals(duty_timeline)
            
            # Create log sheet
            log_sheet, created = DailyLogSheet.objects.get_or_create(
                trip=trip,
                log_date=log_date,
                defaults={
                    'total_miles': trip.total_distance_miles / estimated_days,
                    'off_duty_hours': totals['OFF_DUTY'],
                    'sleeper_berth_hours': totals['SLEEPER_BERTH'],
                    'driving_hours': totals['DRIVING'],
                    'on_duty_not_driving_hours': totals['ON_DUTY_NOT_DRIVING'],
                    'duty_status_timeline': duty_timeline,
                    'remarks': self._generate_remarks(duty_timeline, trip)
                }
            )
    
    def _extract_daily_timeline(
        self,
        hos_schedule: dict,
        day_index: int,
        trip: Trip
    ) -> list:
        """
        Extract duty status timeline for a specific day
        """
        timeline = []
        
        # Simplified timeline generation
        # In production, this would parse the HOS schedule more carefully
        
        if day_index == 0:
            # First day: pickup and initial driving
            timeline.append({
                'status': 'ON_DUTY_NOT_DRIVING',
                'start_time': '08:00',
                'duration': 1.0,
                'location': trip.pickup_location,
                'remarks': 'Loading freight'
            })
            timeline.append({
                'status': 'DRIVING',
                'start_time': '09:00',
                'duration': 8.0,
                'location': 'En route',
                'remarks': 'Driving'
            })
            timeline.append({
                'status': 'OFF_DUTY',
                'start_time': '17:00',
                'duration': 0.5,
                'location': 'Rest area',
                'remarks': '30-min break'
            })
            timeline.append({
                'status': 'DRIVING',
                'start_time': '17:30',
                'duration': 3.0,
                'location': 'En route',
                'remarks': 'Driving'
            })
            timeline.append({
                'status': 'SLEEPER_BERTH',
                'start_time': '20:30',
                'duration': 10.0,
                'location': 'Rest area',
                'remarks': '10-hour rest'
            })
            timeline.append({
                'status': 'OFF_DUTY',
                'start_time': '06:30',
                'duration': 1.5,
                'location': 'Rest area',
                'remarks': 'Off duty'
            })
        else:
            # Subsequent days: similar pattern
            timeline.append({
                'status': 'DRIVING',
                'start_time': '08:00',
                'duration': 8.0,
                'location': 'En route',
                'remarks': 'Driving'
            })
            timeline.append({
                'status': 'OFF_DUTY',
                'start_time': '16:00',
                'duration': 0.5,
                'location': 'Rest area',
                'remarks': '30-min break'
            })
            timeline.append({
                'status': 'DRIVING',
                'start_time': '16:30',
                'duration': 3.0,
                'location': 'En route',
                'remarks': 'Driving'
            })
            timeline.append({
                'status': 'ON_DUTY_NOT_DRIVING',
                'start_time': '19:30',
                'duration': 1.0,
                'location': trip.dropoff_location if day_index == trip.estimated_days - 1 else 'En route',
                'remarks': 'Unloading' if day_index == trip.estimated_days - 1 else 'Inspection'
            })
            timeline.append({
                'status': 'SLEEPER_BERTH',
                'start_time': '20:30',
                'duration': 10.0,
                'location': 'Rest area',
                'remarks': '10-hour rest'
            })
            timeline.append({
                'status': 'OFF_DUTY',
                'start_time': '06:30',
                'duration': 1.5,
                'location': 'Rest area',
                'remarks': 'Off duty'
            })
        
        return timeline
    
    def _calculate_daily_totals(self, timeline: list) -> dict:
        """
        Calculate total hours for each duty status
        """
        totals = {
            'OFF_DUTY': 0.0,
            'SLEEPER_BERTH': 0.0,
            'DRIVING': 0.0,
            'ON_DUTY_NOT_DRIVING': 0.0
        }
        
        for entry in timeline:
            status = entry.get('status', 'OFF_DUTY')
            duration = entry.get('duration', 0)
            if status in totals:
                totals[status] += duration
        
        return totals
    
    def _generate_remarks(self, timeline: list, trip: Trip) -> list:
        """
        Generate remarks list from timeline
        """
        remarks = []
        
        for entry in timeline:
            remarks.append({
                'time': entry.get('start_time', ''),
                'location': entry.get('location', ''),
                'remarks': entry.get('remarks', '')
            })
        
        return remarks
