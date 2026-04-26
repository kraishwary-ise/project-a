import { useEffect, useState } from 'react';
import { MapContainer, TileLayer, Marker, Popup, Polyline } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

// Fix for default marker icons in React-Leaflet
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

// Custom marker icons
const createIcon = (color) => {
  return L.divIcon({
    className: 'custom-marker',
    html: `<div style="background-color: ${color}; width: 25px; height: 25px; border-radius: 50%; border: 3px solid white; box-shadow: 0 2px 5px rgba(0,0,0,0.3);"></div>`,
    iconSize: [25, 25],
    iconAnchor: [12, 12],
  });
};

const startIcon = createIcon('#10b981'); // Green
const pickupIcon = createIcon('#3b82f6'); // Blue
const dropoffIcon = createIcon('#ef4444'); // Red
const stopIcon = createIcon('#f59e0b'); // Orange

function RouteMap({ tripData }) {
  const [mapCenter, setMapCenter] = useState([39.8283, -98.5795]); // Center of US
  const [routeCoordinates, setRouteCoordinates] = useState([]);

  useEffect(() => {
    if (tripData) {
      // Set map center to pickup location
      if (tripData.pickup_lat && tripData.pickup_lng) {
        setMapCenter([tripData.pickup_lat, tripData.pickup_lng]);
      }

      // Create route coordinates
      const coords = [];
      if (tripData.current_lat && tripData.current_lng) {
        coords.push([tripData.current_lat, tripData.current_lng]);
      }
      if (tripData.pickup_lat && tripData.pickup_lng) {
        coords.push([tripData.pickup_lat, tripData.pickup_lng]);
      }
      if (tripData.dropoff_lat && tripData.dropoff_lng) {
        coords.push([tripData.dropoff_lat, tripData.dropoff_lng]);
      }
      setRouteCoordinates(coords);
    }
  }, [tripData]);

  if (!tripData) {
    return (
      <div className="card">
        <p className="text-gray-500">No trip data available</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Trip Summary */}
      <div className="card">
        <h2 className="text-2xl font-bold text-gray-900 mb-4">Route Overview</h2>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
          <div className="bg-blue-50 p-4 rounded-lg">
            <p className="text-sm font-medium text-blue-900">Total Distance</p>
            <p className="text-2xl font-bold text-blue-700">
              {tripData.total_distance_miles?.toFixed(1) || 0} mi
            </p>
          </div>
          <div className="bg-green-50 p-4 rounded-lg">
            <p className="text-sm font-medium text-green-900">Estimated Duration</p>
            <p className="text-2xl font-bold text-green-700">
              {tripData.total_duration_hours?.toFixed(1) || 0} hrs
            </p>
          </div>
          <div className="bg-purple-50 p-4 rounded-lg">
            <p className="text-sm font-medium text-purple-900">Estimated Days</p>
            <p className="text-2xl font-bold text-purple-700">
              {tripData.estimated_days || 0} days
            </p>
          </div>
        </div>

        {/* Route Details */}
        <div className="space-y-3">
          <div className="flex items-start">
            <div className="flex-shrink-0 w-8 h-8 bg-green-500 rounded-full flex items-center justify-center text-white font-bold">
              S
            </div>
            <div className="ml-3">
              <p className="text-sm font-medium text-gray-900">Start</p>
              <p className="text-sm text-gray-600">{tripData.current_location}</p>
            </div>
          </div>
          
          <div className="flex items-start">
            <div className="flex-shrink-0 w-8 h-8 bg-blue-500 rounded-full flex items-center justify-center text-white font-bold">
              P
            </div>
            <div className="ml-3">
              <p className="text-sm font-medium text-gray-900">Pickup</p>
              <p className="text-sm text-gray-600">{tripData.pickup_location}</p>
            </div>
          </div>
          
          <div className="flex items-start">
            <div className="flex-shrink-0 w-8 h-8 bg-red-500 rounded-full flex items-center justify-center text-white font-bold">
              D
            </div>
            <div className="ml-3">
              <p className="text-sm font-medium text-gray-900">Dropoff</p>
              <p className="text-sm text-gray-600">{tripData.dropoff_location}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Map */}
      <div className="card">
        <h3 className="text-xl font-bold text-gray-900 mb-4">Route Map</h3>
        <div className="h-96 rounded-lg overflow-hidden border border-gray-200">
          <MapContainer
            center={mapCenter}
            zoom={5}
            style={{ height: '100%', width: '100%' }}
          >
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
            
            {/* Route Line */}
            {routeCoordinates.length > 1 && (
              <Polyline
                positions={routeCoordinates}
                color="#3b82f6"
                weight={4}
                opacity={0.7}
              />
            )}
            
            {/* Start Marker */}
            {tripData.current_lat && tripData.current_lng && (
              <Marker
                position={[tripData.current_lat, tripData.current_lng]}
                icon={startIcon}
              >
                <Popup>
                  <div className="text-sm">
                    <p className="font-semibold">Start Location</p>
                    <p>{tripData.current_location}</p>
                  </div>
                </Popup>
              </Marker>
            )}
            
            {/* Pickup Marker */}
            {tripData.pickup_lat && tripData.pickup_lng && (
              <Marker
                position={[tripData.pickup_lat, tripData.pickup_lng]}
                icon={pickupIcon}
              >
                <Popup>
                  <div className="text-sm">
                    <p className="font-semibold">Pickup Location</p>
                    <p>{tripData.pickup_location}</p>
                  </div>
                </Popup>
              </Marker>
            )}
            
            {/* Dropoff Marker */}
            {tripData.dropoff_lat && tripData.dropoff_lng && (
              <Marker
                position={[tripData.dropoff_lat, tripData.dropoff_lng]}
                icon={dropoffIcon}
              >
                <Popup>
                  <div className="text-sm">
                    <p className="font-semibold">Dropoff Location</p>
                    <p>{tripData.dropoff_location}</p>
                  </div>
                </Popup>
              </Marker>
            )}
            
            {/* Stop Markers */}
            {tripData.stops?.map((stop) => (
              <Marker
                key={stop.id}
                position={[stop.latitude, stop.longitude]}
                icon={stopIcon}
              >
                <Popup>
                  <div className="text-sm">
                    <p className="font-semibold">{stop.stop_type_display}</p>
                    <p>{stop.location_name}</p>
                    <p className="text-gray-600">Duration: {stop.duration_minutes} min</p>
                  </div>
                </Popup>
              </Marker>
            ))}
          </MapContainer>
        </div>
      </div>

      {/* HOS Summary */}
      {tripData.hos_schedule && (
        <div className="card">
          <h3 className="text-xl font-bold text-gray-900 mb-4">HOS Summary</h3>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <p className="text-sm font-medium text-gray-700">Available Driving Hours</p>
              <p className="text-lg font-semibold text-gray-900">
                {tripData.available_driving_hours?.toFixed(1) || 0} hours
              </p>
            </div>
            <div>
              <p className="text-sm font-medium text-gray-700">Current Cycle Used</p>
              <p className="text-lg font-semibold text-gray-900">
                {tripData.current_cycle_used?.toFixed(1) || 0} / 70 hours
              </p>
            </div>
            <div>
              <p className="text-sm font-medium text-gray-700">Total Driving Hours</p>
              <p className="text-lg font-semibold text-gray-900">
                {tripData.hos_schedule.total_driving_hours?.toFixed(1) || 0} hours
              </p>
            </div>
            <div>
              <p className="text-sm font-medium text-gray-700">34-Hour Restart Required</p>
              <p className={`text-lg font-semibold ${tripData.requires_34_hour_restart ? 'text-red-600' : 'text-green-600'}`}>
                {tripData.requires_34_hour_restart ? 'Yes' : 'No'}
              </p>
            </div>
          </div>

          {tripData.hos_schedule.violations && tripData.hos_schedule.violations.length > 0 && (
            <div className="mt-4 bg-red-50 border border-red-200 rounded-lg p-4">
              <p className="font-semibold text-red-900 mb-2">HOS Violations Detected:</p>
              <ul className="list-disc list-inside text-sm text-red-700 space-y-1">
                {tripData.hos_schedule.violations.map((violation, index) => (
                  <li key={index}>{violation}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default RouteMap;

