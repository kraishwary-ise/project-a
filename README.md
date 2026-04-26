# ELD Log Generator

A full-stack web application that generates FMCSA-compliant Hours of Service (HOS) ELD daily log sheets for property-carrying CMV drivers. The application accepts truck trip details, calculates optimal routes with HOS compliance, and generates professional ELD log sheets with PDF export capability.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.9+-blue.svg)
![Django](https://img.shields.io/badge/django-5.0-green.svg)
![React](https://img.shields.io/badge/react-18.2-blue.svg)

## 🎯 Features

### Core Functionality
- **Trip Planning**: Input current location, pickup, and dropoff locations with current cycle hours
- **Route Calculation**: Automatic geocoding and route mapping with distance/duration estimates
- **HOS Compliance**: FMCSA 49 CFR Part 395 rule implementation
- **ELD Log Generation**: Professional daily log sheets with 24-hour grid
- **PDF Export**: Download compliant log sheets for official use
- **Interactive Maps**: Leaflet.js-powered route visualization

### HOS Rules Implemented
- ✅ 70-hour / 8-day cycle limit
- ✅ 14-hour on-duty window
- ✅ 11-hour driving limit
- ✅ 30-minute break after 8 hours driving
- ✅ 10-hour off-duty reset
- ✅ 34-hour restart option
- ✅ Automatic fuel stop insertion (every ≤1,000 miles)
- ✅ Pickup/dropoff dwell time (1 hour each)

## 🏗️ Architecture

```
project-a/
├── backend/          # Django REST API
│   ├── eld_backend/  # Project settings
│   ├── trips/        # Trip management app
│   ├── logs/         # ELD log sheets app
│   └── manage.py
├── frontend/         # React + Vite
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   └── App.jsx
│   └── package.json
└── README.md
```


## 🐳 Docker Deployment (Recommended)

The easiest way to run the application is using Docker. This method requires no manual setup of Python, Node.js, or dependencies.

### Prerequisites
- Docker Engine 20.10+
- Docker Compose 2.0+

### Quick Start with Docker

```bash
# Clone the repository
cd project-a

# Start all services with one command
docker-compose up --build

# Access the application
# Frontend: http://localhost
# Backend API: http://localhost:8000/api/
```

That's it! Both frontend and backend will be running in containers with all dependencies installed.

For detailed Docker instructions, see [DOCKER.md](DOCKER.md).

---

## 💻 Manual Installation

If you prefer to run without Docker:

## 🚀 Quick Start

### Prerequisites

**Backend**:
- Python 3.9 or higher
- pip

**Frontend**:
- Node.js 18 or higher
- npm

### Installation

#### 1. Clone the Repository

```bash
git clone <repository-url>
cd project-a
```

#### 2. Backend Setup

```bash
cd backend
chmod +x setup.sh
./setup.sh

# Activate virtual environment
source venv/bin/activate

# Run migrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser

# Start backend server
python manage.py runserver
```

Backend will run at: `http://localhost:8000`

#### 3. Frontend Setup

Open a new terminal:

```bash
cd frontend
chmod +x setup.sh
./setup.sh

# Start frontend server
npm run dev
```

Frontend will run at: `http://localhost:5173`

### Access the Application

1. Open browser: `http://localhost:5173`
2. Fill in trip details
3. View route map and HOS schedule
4. Generate and export ELD log sheets

## 📖 Documentation

### Backend Documentation
See [backend/README.md](backend/README.md) for:
- API endpoints
- HOS calculation engine
- Database models
- Deployment guide

### Frontend Documentation
See [frontend/README.md](frontend/README.md) for:
- Component structure
- API integration
- Styling guide
- Build process

## 🔌 API Endpoints

### Trip Planning
```http
POST /api/trip/plan/
Content-Type: application/json

{
  "current_location": "New York, NY",
  "pickup_location": "Chicago, IL",
  "dropoff_location": "Los Angeles, CA",
  "current_cycle_used": 35.5
}
```

### Get Trip Details
```http
GET /api/trip/{id}/
```

### Get Log Sheets
```http
GET /api/logs/trip/{trip_id}/
```

### Export PDF
```http
GET /api/logs/trip/{trip_id}/export/
```

## 🛠️ Tech Stack

### Backend
- **Framework**: Django 5.0.4
- **API**: Django REST Framework 3.15.1
- **Database**: SQLite (dev) / PostgreSQL (prod)
- **PDF Generation**: ReportLab 4.1.0
- **Geocoding**: OpenRouteService API

### Frontend
- **Framework**: React 18.2
- **Build Tool**: Vite 5.2
- **Styling**: TailwindCSS 3.4
- **Maps**: Leaflet.js 1.9.4
- **HTTP Client**: Axios 1.6.8

## 📊 HOS Calculation Engine

The application implements a comprehensive HOS calculator that:

1. **Validates Input**: Ensures cycle hours are within 0-70 range
2. **Calculates Route**: Geocodes locations and computes distances
3. **Plans Schedule**: Inserts mandatory breaks and rest periods
4. **Checks Compliance**: Validates against all FMCSA rules
5. **Generates Logs**: Creates daily log sheets for each day

### Example Calculation

**Input**:
- Distance: 2,000 miles
- Current cycle: 35 hours used
- Average speed: 55 mph

**Output**:
- Estimated duration: 36.4 hours
- Days required: 3 days
- Rest stops: 3 (10-hour periods)
- Breaks: 4 (30-minute breaks)
- Fuel stops: 2 (every 1,000 miles)

## 🎨 Screenshots

### Trip Planner
Clean form interface for inputting trip details with HOS rules reference.

### Route Map
Interactive Leaflet.js map showing full route with markers for start, pickup, dropoff, and stops.

### ELD Log Sheets
Canvas-rendered FMCSA-compliant daily log sheets with 24-hour grid and duty status timeline.

## 🧪 Testing

### Backend Tests
```bash
cd backend
source venv/bin/activate
python manage.py test
```

### Frontend Tests
```bash
cd frontend
npm run test
```

## 📦 Deployment

### Backend Deployment

**Railway**:
```bash
railway login
railway init
railway up
```

**Render**:
- Connect GitHub repository
- Set build command: `pip install -r requirements.txt`
- Set start command: `gunicorn eld_backend.wsgi:application`

### Frontend Deployment

**Vercel**:
```bash
vercel
```

**Netlify**:
```bash
netlify deploy --prod
```

## 🔧 Configuration

### Backend Environment Variables

```env
DEBUG=False
SECRET_KEY=your-secret-key
ALLOWED_HOSTS=your-domain.com
CORS_ALLOWED_ORIGINS=https://your-frontend.com
DB_ENGINE=django.db.backends.postgresql
DB_NAME=eld_generator
DB_USER=postgres
DB_PASSWORD=your_password
OPENROUTE_API_KEY=your-api-key
```

### Frontend Environment Variables

```env
VITE_API_URL=https://your-backend-api.com/api
```

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- FMCSA for HOS regulations documentation
- OpenRouteService for geocoding and routing API
- OpenStreetMap contributors for map tiles
- React and Django communities

## 📞 Support

For issues, questions, or contributions:
- Open an issue on GitHub
- Check existing documentation
- Review FMCSA regulations: [49 CFR Part 395](https://www.fmcsa.dot.gov/regulations/hours-service)

## 🗺️ Roadmap

- [ ] User authentication and trip history
- [ ] Multi-driver team operations
- [ ] Sleeper berth split provision
- [ ] Mobile app (React Native)
- [ ] Real-time GPS tracking integration
- [ ] Carrier backend submission
- [ ] Advanced reporting and analytics
- [ ] Hazmat and intrastate rules

## ⚠️ Disclaimer

This application is designed to assist with HOS compliance but should not be used as the sole method of compliance. Always verify log sheets with official FMCSA regulations and consult with legal counsel for compliance matters.

## 📚 References

- [FMCSA Hours of Service](https://www.fmcsa.dot.gov/regulations/hours-service)
- [49 CFR Part 395](https://www.ecfr.gov/current/title-49/subtitle-B/chapter-III/subchapter-B/part-395)
- [ELD Mandate](https://www.fmcsa.dot.gov/hours-service/elds/electronic-logging-devices)

---

**Built with ❤️ for the trucking industry**