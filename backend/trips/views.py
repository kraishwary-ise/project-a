from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from datetime import datetime

from .models import Trip, RouteStop
from .serializers import TripSerializer, TripPlanInputSerializer, RouteStopSerializer
from .hos_calculator import HOSCalculator
from .route_service import RouteService


class TripViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Trip CRUD operations and trip planning
    """
    queryset = Trip.objects.all()
    serializer_class = TripSerializer
    
    @action(detail=False, methods=['post'], url_path='plan')
    def plan_trip(self, request):
        """
        POST /api/trip/plan/
        Plan a trip with HOS calculations and route mapping
        """
        input_serializer = TripPlanInputSerializer(data=request.data)
        
        if not input_serializer.is_valid():
            return Response(
                input_serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )
        
        data = input_serializer.validated_data
        
        # Initialize services
        route_service = RouteService()
        hos_calculator = HOSCalculator(
            current_cycle_used=data['current_cycle_used']
        )
        
        # Geocode locations
        current_coords = route_service.geocode_address(data['current_location'])
        pickup_coords = route_service.geocode_address(data['pickup_location'])
        dropoff_coords = route_service.geocode_address(data['dropoff_location'])
        
        if not all([current_coords, pickup_coords, dropoff_coords]):
            return Response(
                {'error': 'Could not geocode one or more locations'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Calculate route
        waypoints = [current_coords, pickup_coords, dropoff_coords]
        route_data = route_service.calculate_route(waypoints)
        
        if not route_data:
            return Response(
                {'error': 'Could not calculate route'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        # Calculate HOS schedule
        hos_schedule = hos_calculator.calculate_trip_schedule(
            total_distance=route_data['distance_miles'],
            segments=route_data['segments'],
            start_time=datetime.now()
        )
        
        # Validate HOS compliance
        is_compliant, violations = hos_calculator.validate_hos_compliance(hos_schedule)
        
        if not is_compliant:
            hos_schedule['violations'] = violations
            hos_schedule['is_compliant'] = False
        else:
            hos_schedule['is_compliant'] = True
        
        # Create Trip record
        trip = Trip.objects.create(
            current_location=data['current_location'],
            current_lat=current_coords[0],
            current_lng=current_coords[1],
            pickup_location=data['pickup_location'],
            pickup_lat=pickup_coords[0],
            pickup_lng=pickup_coords[1],
            dropoff_location=data['dropoff_location'],
            dropoff_lat=dropoff_coords[0],
            dropoff_lng=dropoff_coords[1],
            current_cycle_used=data['current_cycle_used'],
            total_distance_miles=route_data['distance_miles'],
            total_duration_hours=route_data['duration_hours'],
            estimated_days=hos_schedule['total_days'],
            route_data=route_data,
            hos_schedule=hos_schedule
        )
        
        # Create route stops
        stops_data = [
            {
                'stop_type': 'PICKUP',
                'sequence': 1,
                'location_name': data['pickup_location'],
                'latitude': pickup_coords[0],
                'longitude': pickup_coords[1],
                'duration_minutes': 60
            },
            {
                'stop_type': 'DROPOFF',
                'sequence': 2,
                'location_name': data['dropoff_location'],
                'latitude': dropoff_coords[0],
                'longitude': dropoff_coords[1],
                'duration_minutes': 60
            }
        ]
        
        # Add fuel stops
        for i, fuel_stop in enumerate(hos_schedule.get('fuel_stops', [])):
            stops_data.append({
                'stop_type': 'FUEL',
                'sequence': len(stops_data) + 1,
                'location_name': fuel_stop.get('location', 'Fuel Stop'),
                'latitude': pickup_coords[0],  # Approximate
                'longitude': pickup_coords[1],  # Approximate
                'duration_minutes': 30
            })
        
        # Add rest stops
        for i, rest_stop in enumerate(hos_schedule.get('rest_stops', [])):
            if rest_stop['type'] == 'REST':
                stops_data.append({
                    'stop_type': 'REST',
                    'sequence': len(stops_data) + 1,
                    'location_name': 'Rest Area',
                    'latitude': pickup_coords[0],  # Approximate
                    'longitude': pickup_coords[1],  # Approximate
                    'duration_minutes': int(rest_stop['duration'] * 60)
                })
        
        # Create stops
        for stop_data in stops_data:
            RouteStop.objects.create(trip=trip, **stop_data)
        
        # Serialize and return
        serializer = TripSerializer(trip)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['get'], url_path='summary')
    def trip_summary(self, request, pk=None):
        """
        GET /api/trip/{id}/summary/
        Get trip summary with HOS details
        """
        trip = self.get_object()
        
        summary = {
            'trip_id': trip.id,
            'route': {
                'from': trip.current_location,
                'pickup': trip.pickup_location,
                'dropoff': trip.dropoff_location,
                'total_distance_miles': trip.total_distance_miles,
                'total_duration_hours': trip.total_duration_hours,
                'estimated_days': trip.estimated_days
            },
            'hos': {
                'current_cycle_used': trip.current_cycle_used,
                'available_hours': trip.available_driving_hours,
                'requires_restart': trip.requires_34_hour_restart,
                'schedule': trip.hos_schedule
            },
            'stops': RouteStopSerializer(trip.stops.all(), many=True).data
        }
        
        return Response(summary)


