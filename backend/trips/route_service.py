"""
Route Service for geocoding and route calculation
Uses OpenRouteService API (free tier)
"""
import requests
from typing import Dict, List, Tuple, Optional
from django.conf import settings


class RouteService:
    """
    Service for geocoding addresses and calculating routes
    """
    
    def __init__(self):
        self.api_key = settings.OPENROUTE_API_KEY
        self.base_url = "https://api.openrouteservice.org"
        
    def geocode_address(self, address: str) -> Optional[Tuple[float, float]]:
        """
        Convert address to latitude/longitude coordinates
        
        Args:
            address: Address string to geocode
            
        Returns:
            Tuple of (latitude, longitude) or None if not found
        """
        if not self.api_key:
            # Fallback to mock coordinates for development
            return self._mock_geocode(address)
        
        url = f"{self.base_url}/geocode/search"
        params = {
            'api_key': self.api_key,
            'text': address,
            'size': 1
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get('features'):
                coords = data['features'][0]['geometry']['coordinates']
                # OpenRouteService returns [lng, lat]
                return (coords[1], coords[0])
            
            return None
            
        except Exception as e:
            print(f"Geocoding error: {e}")
            return self._mock_geocode(address)
    
    def calculate_route(
        self,
        waypoints: List[Tuple[float, float]]
    ) -> Optional[Dict]:
        """
        Calculate route between multiple waypoints
        
        Args:
            waypoints: List of (latitude, longitude) tuples
            
        Returns:
            Dictionary with route data including distance, duration, and geometry
        """
        if not self.api_key or len(waypoints) < 2:
            return self._mock_route(waypoints)
        
        # Convert waypoints to [lng, lat] format for OpenRouteService
        coordinates = [[lng, lat] for lat, lng in waypoints]
        
        url = f"{self.base_url}/v2/directions/driving-car"
        headers = {
            'Authorization': self.api_key,
            'Content-Type': 'application/json'
        }
        payload = {
            'coordinates': coordinates,
            'units': 'mi',  # Miles
            'instructions': True
        }
        
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=15)
            response.raise_for_status()
            data = response.json()
            
            if data.get('routes'):
                route = data['routes'][0]
                summary = route['summary']
                
                return {
                    'distance_miles': summary['distance'],
                    'duration_hours': summary['duration'] / 3600,
                    'geometry': route['geometry'],
                    'segments': self._parse_segments(route),
                    'bbox': route.get('bbox', [])
                }
            
            return None
            
        except Exception as e:
            print(f"Route calculation error: {e}")
            return self._mock_route(waypoints)
    
    def _parse_segments(self, route: Dict) -> List[Dict]:
        """
        Parse route into segments between waypoints
        
        Args:
            route: Route data from OpenRouteService
            
        Returns:
            List of segment dictionaries
        """
        segments = []
        
        for i, segment in enumerate(route.get('segments', [])):
            segments.append({
                'segment_number': i + 1,
                'distance': segment['distance'],
                'duration': segment['duration'] / 3600,  # Convert to hours
                'steps': len(segment.get('steps', []))
            })
        
        return segments
    
    def _mock_geocode(self, address: str) -> Tuple[float, float]:
        """
        Mock geocoding for development without API key
        Returns approximate coordinates for common US cities
        """
        mock_locations = {
            'new york': (40.7128, -74.0060),
            'los angeles': (34.0522, -118.2437),
            'chicago': (41.8781, -87.6298),
            'houston': (29.7604, -95.3698),
            'phoenix': (33.4484, -112.0740),
            'philadelphia': (39.9526, -75.1652),
            'san antonio': (29.4241, -98.4936),
            'san diego': (32.7157, -117.1611),
            'dallas': (32.7767, -96.7970),
            'san jose': (37.3382, -121.8863),
        }
        
        address_lower = address.lower()
        for city, coords in mock_locations.items():
            if city in address_lower:
                return coords
        
        # Default to center of US
        return (39.8283, -98.5795)
    
    def _mock_route(self, waypoints: List[Tuple[float, float]]) -> Dict:
        """
        Mock route calculation for development
        """
        if len(waypoints) < 2:
            return None
        
        # Calculate approximate distance using Haversine formula
        total_distance = 0
        for i in range(len(waypoints) - 1):
            lat1, lon1 = waypoints[i]
            lat2, lon2 = waypoints[i + 1]
            distance = self._haversine_distance(lat1, lon1, lat2, lon2)
            total_distance += distance
        
        # Assume average speed of 55 mph
        duration_hours = total_distance / 55
        
        return {
            'distance_miles': total_distance,
            'duration_hours': duration_hours,
            'geometry': self._create_mock_geometry(waypoints),
            'segments': [
                {
                    'segment_number': i + 1,
                    'distance': self._haversine_distance(
                        waypoints[i][0], waypoints[i][1],
                        waypoints[i + 1][0], waypoints[i + 1][1]
                    ),
                    'duration': self._haversine_distance(
                        waypoints[i][0], waypoints[i][1],
                        waypoints[i + 1][0], waypoints[i + 1][1]
                    ) / 55,
                    'steps': 1
                }
                for i in range(len(waypoints) - 1)
            ],
            'bbox': self._calculate_bbox(waypoints)
        }
    
    def _haversine_distance(
        self,
        lat1: float,
        lon1: float,
        lat2: float,
        lon2: float
    ) -> float:
        """
        Calculate distance between two points using Haversine formula
        Returns distance in miles
        """
        from math import radians, sin, cos, sqrt, atan2
        
        R = 3959  # Earth's radius in miles
        
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
        c = 2 * atan2(sqrt(a), sqrt(1 - a))
        
        return R * c
    
    def _create_mock_geometry(self, waypoints: List[Tuple[float, float]]) -> str:
        """
        Create simple LineString geometry for mock routes
        """
        coords = [[lng, lat] for lat, lng in waypoints]
        return f"LINESTRING({', '.join([f'{c[0]} {c[1]}' for c in coords])})"
    
    def _calculate_bbox(self, waypoints: List[Tuple[float, float]]) -> List[float]:
        """
        Calculate bounding box for waypoints
        Returns [min_lng, min_lat, max_lng, max_lat]
        """
        lats = [w[0] for w in waypoints]
        lngs = [w[1] for w in waypoints]
        
        return [min(lngs), min(lats), max(lngs), max(lats)]
