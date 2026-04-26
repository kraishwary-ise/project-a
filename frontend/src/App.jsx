import { useState } from 'react'
import TripPlanner from './components/TripPlanner'
import RouteMap from './components/RouteMap'
import ELDLogSheets from './components/ELDLogSheets'

function App() {
  const [tripData, setTripData] = useState(null)
  const [activeTab, setActiveTab] = useState('planner')

  const handleTripPlanned = (data) => {
    setTripData(data)
    setActiveTab('map')
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <h1 className="text-3xl font-bold text-gray-900">
            ELD Log Generator
          </h1>
          <p className="mt-1 text-sm text-gray-600">
            FMCSA-Compliant Hours of Service Log Sheet Generator
          </p>
        </div>
      </header>

      {/* Navigation Tabs */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mt-6">
        <div className="border-b border-gray-200">
          <nav className="-mb-px flex space-x-8">
            <button
              onClick={() => setActiveTab('planner')}
              className={`${
                activeTab === 'planner'
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              } whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm transition-colors`}
            >
              Trip Planner
            </button>
            <button
              onClick={() => setActiveTab('map')}
              disabled={!tripData}
              className={`${
                activeTab === 'map'
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              } ${
                !tripData ? 'opacity-50 cursor-not-allowed' : ''
              } whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm transition-colors`}
            >
              Route Map
            </button>
            <button
              onClick={() => setActiveTab('logs')}
              disabled={!tripData}
              className={`${
                activeTab === 'logs'
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              } ${
                !tripData ? 'opacity-50 cursor-not-allowed' : ''
              } whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm transition-colors`}
            >
              ELD Log Sheets
            </button>
          </nav>
        </div>
      </div>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === 'planner' && (
          <TripPlanner onTripPlanned={handleTripPlanned} />
        )}
        {activeTab === 'map' && tripData && (
          <RouteMap tripData={tripData} />
        )}
        {activeTab === 'logs' && tripData && (
          <ELDLogSheets tripId={tripData.id} />
        )}
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-gray-200 mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <p className="text-center text-sm text-gray-500">
            © 2026 ELD Log Generator. FMCSA 49 CFR Part 395 Compliant.
          </p>
        </div>
      </footer>
    </div>
  )
}

export default App
