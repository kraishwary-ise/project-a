# ELD Log Generator - Frontend

React + Vite frontend for the ELD Log Generator application.

## Features

- **Trip Planning Form**: Input trip details with validation
- **Interactive Route Map**: Leaflet.js map with route visualization
- **ELD Log Sheets**: Canvas-rendered FMCSA-compliant daily logs
- **PDF Export**: Download log sheets as PDF
- **Responsive Design**: TailwindCSS-based UI

## Tech Stack

- **Framework**: React 18.2
- **Build Tool**: Vite 5.2
- **Styling**: TailwindCSS 3.4
- **Maps**: Leaflet.js + React-Leaflet
- **HTTP Client**: Axios
- **Icons**: Heroicons

## Project Structure

```
frontend/
├── public/              # Static assets
├── src/
│   ├── components/      # React components
│   │   ├── TripPlanner.jsx
│   │   ├── RouteMap.jsx
│   │   └── ELDLogSheets.jsx
│   ├── services/        # API services
│   │   └── api.js
│   ├── utils/           # Utility functions
│   ├── App.jsx          # Main app component
│   ├── main.jsx         # Entry point
│   └── index.css        # Global styles
├── index.html           # HTML template
├── package.json         # Dependencies
├── vite.config.js       # Vite configuration
├── tailwind.config.js   # Tailwind configuration
└── setup.sh             # Setup script
```

## Installation

### Prerequisites

- Node.js 18 or higher
- npm or yarn
- Backend API running on http://localhost:8000

### Quick Start

1. **Run the setup script**:
   ```bash
   cd frontend
   chmod +x setup.sh
   ./setup.sh
   ```

2. **Start development server**:
   ```bash
   npm run dev
   ```

3. **Open browser**:
   Navigate to `http://localhost:5173`

### Manual Installation

If you prefer manual setup:

```bash
# Install dependencies
npm install

# Create .env file
cat > .env << EOF
VITE_API_URL=http://localhost:8000/api
EOF

# Start development server
npm run dev
```

## Available Scripts

### Development

```bash
npm run dev
```
Starts the development server at `http://localhost:5173` with hot module replacement.

### Build

```bash
npm run build
```
Creates an optimized production build in the `dist/` directory.

### Preview

```bash
npm run preview
```
Preview the production build locally.

### Lint

```bash
npm run lint
```
Run ESLint to check code quality.

## Configuration

### Environment Variables

Create a `.env` file in the frontend directory:

```env
# API Base URL
VITE_API_URL=http://localhost:8000/api
```

For production:
```env
VITE_API_URL=https://your-backend-domain.com/api
```

### Vite Configuration

The `vite.config.js` includes:
- React plugin
- API proxy for development
- Port configuration (5173)

### Tailwind Configuration

Custom theme colors and utilities are defined in `tailwind.config.js`.

## Components

### TripPlanner

Trip planning form with:
- Location inputs with validation
- Current cycle hours input (0-70)
- HOS rules reference
- Error handling
- Loading states

**Props**: `onTripPlanned(tripData)`

### RouteMap

Interactive map displaying:
- Route visualization with Leaflet.js
- Start, pickup, and dropoff markers
- Stop markers (fuel, rest)
- Route polyline
- Trip summary statistics
- HOS compliance status

**Props**: `tripData`

### ELDLogSheets

ELD log sheet viewer with:
- Canvas-rendered log sheets
- 24-hour grid with 15-min increments
- Duty status timeline
- Totals calculation
- PDF export functionality
- Log sheet selector for multi-day trips

**Props**: `tripId`

## API Integration

The frontend communicates with the Django backend via REST API:

### Trip API

```javascript
import { tripAPI } from './services/api';

// Plan a trip
const tripData = await tripAPI.planTrip({
  current_location: "New York, NY",
  pickup_location: "Chicago, IL",
  dropoff_location: "Los Angeles, CA",
  current_cycle_used: 35.5
});

// Get trip details
const trip = await tripAPI.getTrip(tripId);

// Get trip summary
const summary = await tripAPI.getTripSummary(tripId);
```

### Logs API

```javascript
import { logsAPI } from './services/api';

// Get log sheets
const logs = await logsAPI.getTripLogs(tripId);

// Export as PDF
const pdfBlob = await logsAPI.exportTripLogs(tripId);
```

## Styling

### TailwindCSS Utilities

Custom utility classes defined in `index.css`:

```css
.btn-primary      /* Primary button */
.btn-secondary    /* Secondary button */
.input-field      /* Form input */
.card             /* Card container */
```

### Color Palette

Primary colors (blue):
- 50-900 shades available
- Primary: `#3b82f6`

## Map Integration

### Leaflet.js Setup

The map uses OpenStreetMap tiles and custom markers:

```javascript
// Custom marker colors
- Green: Start location
- Blue: Pickup location
- Red: Dropoff location
- Orange: Stops (fuel, rest)
```

### Map Features

- Interactive markers with popups
- Route polyline visualization
- Auto-centering on route
- Responsive container

## Canvas Rendering

### ELD Log Sheet

The log sheet is rendered on HTML5 Canvas:

- **Grid**: 24 hours × 4 duty statuses
- **Cell Size**: 15-minute increments
- **Duty Statuses**:
  - Off Duty
  - Sleeper Berth
  - Driving
  - On Duty (Not Driving)

### Rendering Process

1. Clear canvas
2. Draw header and labels
3. Draw 24-hour grid
4. Plot duty status timeline
5. Draw vertical drop lines
6. Display totals
7. Add remarks section

## Development

### Adding New Components

1. Create component in `src/components/`
2. Import in `App.jsx`
3. Add routing if needed

### API Service Extension

Add new endpoints in `src/services/api.js`:

```javascript
export const newAPI = {
  method: async (params) => {
    const response = await api.get('/endpoint/', params);
    return response.data;
  },
};
```

### Styling Guidelines

- Use Tailwind utility classes
- Follow mobile-first approach
- Use custom utilities for common patterns
- Maintain consistent spacing (4, 6, 8 units)

## Deployment

### Build for Production

```bash
npm run build
```

This creates optimized files in `dist/`:
- Minified JavaScript
- Optimized CSS
- Compressed assets

### Deployment Platforms

**Vercel** (Recommended):
```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
vercel
```

**Netlify**:
```bash
# Install Netlify CLI
npm install -g netlify-cli

# Deploy
netlify deploy --prod
```

**Static Hosting**:
Upload the `dist/` directory to any static hosting service.

### Environment Variables

Set production environment variables in your hosting platform:

```
VITE_API_URL=https://your-backend-api.com/api
```

## Troubleshooting

### Common Issues

**Map not displaying**:
- Check Leaflet CSS is loaded
- Verify map container has height
- Check console for tile loading errors

**API connection errors**:
- Verify backend is running
- Check CORS configuration
- Confirm API URL in `.env`

**Build errors**:
```bash
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

**Canvas rendering issues**:
- Check canvas dimensions
- Verify data format
- Check browser console for errors

## Browser Support

- Chrome/Edge: Latest 2 versions
- Firefox: Latest 2 versions
- Safari: Latest 2 versions

## Performance

- Code splitting with Vite
- Lazy loading for routes
- Optimized bundle size
- Fast refresh in development

## License

MIT License - See LICENSE file for details

## Support

For issues and questions, please open an issue on GitHub.