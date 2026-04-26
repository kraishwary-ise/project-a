import { useState } from 'react';
import { tripAPI } from '../services/api';

// Common US cities for autocomplete
const US_CITIES = [
  'New York, NY',
  'Los Angeles, CA',
  'Chicago, IL',
  'Houston, TX',
  'Phoenix, AZ',
  'Philadelphia, PA',
  'San Antonio, TX',
  'San Diego, CA',
  'Dallas, TX',
  'San Jose, CA',
  'Austin, TX',
  'Jacksonville, FL',
  'Fort Worth, TX',
  'Columbus, OH',
  'Charlotte, NC',
  'San Francisco, CA',
  'Indianapolis, IN',
  'Seattle, WA',
  'Denver, CO',
  'Washington, DC',
  'Boston, MA',
  'El Paso, TX',
  'Nashville, TN',
  'Detroit, MI',
  'Oklahoma City, OK',
  'Portland, OR',
  'Las Vegas, NV',
  'Memphis, TN',
  'Louisville, KY',
  'Baltimore, MD',
  'Milwaukee, WI',
  'Albuquerque, NM',
  'Tucson, AZ',
  'Fresno, CA',
  'Mesa, AZ',
  'Sacramento, CA',
  'Atlanta, GA',
  'Kansas City, MO',
  'Colorado Springs, CO',
  'Omaha, NE',
  'Raleigh, NC',
  'Miami, FL',
  'Long Beach, CA',
  'Virginia Beach, VA',
  'Oakland, CA',
  'Minneapolis, MN',
  'Tulsa, OK',
  'Tampa, FL',
  'Arlington, TX',
  'New Orleans, LA',
];

function TripPlanner({ onTripPlanned }) {
  const [formData, setFormData] = useState({
    current_location: '',
    pickup_location: '',
    dropoff_location: '',
    current_cycle_used: 0,
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: name === 'current_cycle_used' ? parseFloat(value) || 0 : value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      const tripData = await tripAPI.planTrip(formData);
      onTripPlanned(tripData);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to plan trip. Please try again.');
      console.error('Trip planning error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto">
      <div className="card">
        <h2 className="text-2xl font-bold text-gray-900 mb-6">
          Plan Your Trip
        </h2>

        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Current Location */}
          <div>
            <label htmlFor="current_location" className="block text-sm font-medium text-gray-700 mb-2">
              Current Location
            </label>
            <input
              type="text"
              id="current_location"
              name="current_location"
              list="cities-list"
              value={formData.current_location}
              onChange={handleChange}
              placeholder="e.g., New York, NY"
              className="input-field"
              required
              autoComplete="off"
            />
            <p className="mt-1 text-sm text-gray-500">
              Driver's starting point
            </p>
          </div>

          {/* Pickup Location */}
          <div>
            <label htmlFor="pickup_location" className="block text-sm font-medium text-gray-700 mb-2">
              Pickup Location
            </label>
            <input
              type="text"
              id="pickup_location"
              name="pickup_location"
              list="cities-list"
              value={formData.pickup_location}
              onChange={handleChange}
              placeholder="e.g., Chicago, IL"
              className="input-field"
              required
              autoComplete="off"
            />
            <p className="mt-1 text-sm text-gray-500">
              Where freight is collected
            </p>
          </div>

          {/* Dropoff Location */}
          <div>
            <label htmlFor="dropoff_location" className="block text-sm font-medium text-gray-700 mb-2">
              Dropoff Location
            </label>
            <input
              type="text"
              id="dropoff_location"
              name="dropoff_location"
              list="cities-list"
              value={formData.dropoff_location}
              onChange={handleChange}
              placeholder="e.g., Los Angeles, CA"
              className="input-field"
              required
              autoComplete="off"
            />
            <p className="mt-1 text-sm text-gray-500">
              Final delivery destination
            </p>
          </div>

          {/* Datalist for city autocomplete */}
          <datalist id="cities-list">
            {US_CITIES.map((city) => (
              <option key={city} value={city} />
            ))}
          </datalist>

          {/* Current Cycle Used */}
          <div>
            <label htmlFor="current_cycle_used" className="block text-sm font-medium text-gray-700 mb-2">
              Current Cycle Hours Used
            </label>
            <input
              type="number"
              id="current_cycle_used"
              name="current_cycle_used"
              value={formData.current_cycle_used}
              onChange={handleChange}
              min="0"
              max="70"
              step="0.5"
              className="input-field"
              required
            />
            <p className="mt-1 text-sm text-gray-500">
              Hours already on-duty in rolling 8-day window (0-70)
            </p>
          </div>

          {/* Error Message */}
          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
              <p className="font-medium">Error</p>
              <p className="text-sm">{error}</p>
            </div>
          )}

          {/* Submit Button */}
          <div className="flex justify-end">
            <button
              type="submit"
              disabled={loading}
              className={`btn-primary ${loading ? 'opacity-50 cursor-not-allowed' : ''}`}
            >
              {loading ? (
                <span className="flex items-center">
                  <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  Planning Trip...
                </span>
              ) : (
                'Plan Trip'
              )}
            </button>
          </div>
        </form>

        {/* HOS Rules Reference */}
        <div className="mt-8 pt-6 border-t border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900 mb-3">
            HOS Rules Reference
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
            <div className="bg-blue-50 p-3 rounded-lg">
              <p className="font-medium text-blue-900">70-Hour / 8-Day Rule</p>
              <p className="text-blue-700">Maximum 70 hours on-duty in rolling 8-day period</p>
            </div>
            <div className="bg-blue-50 p-3 rounded-lg">
              <p className="font-medium text-blue-900">14-Hour Window</p>
              <p className="text-blue-700">Maximum 14 hours on-duty after 10 hours off</p>
            </div>
            <div className="bg-blue-50 p-3 rounded-lg">
              <p className="font-medium text-blue-900">11-Hour Driving Limit</p>
              <p className="text-blue-700">Maximum 11 hours driving within 14-hour window</p>
            </div>
            <div className="bg-blue-50 p-3 rounded-lg">
              <p className="font-medium text-blue-900">30-Minute Break</p>
              <p className="text-blue-700">Required after 8 cumulative driving hours</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default TripPlanner;

