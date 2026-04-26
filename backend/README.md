# ELD Log Generator - Backend

Django REST API backend for the ELD Log Generator application.

## Features

- **Trip Planning API**: Calculate routes and HOS schedules
- **HOS Calculator**: FMCSA 49 CFR Part 395 compliance engine
- **Route Service**: Geocoding and route calculation with OpenRouteService
- **ELD Log Generation**: PDF export of FMCSA-compliant daily log sheets
- **RESTful API**: Django REST Framework endpoints

## Tech Stack

- **Framework**: Django 5.0.4
- **API**: Django REST Framework 3.15.1
- **Database**: SQLite (dev) / PostgreSQL (prod)
- **PDF Generation**: ReportLab 4.1.0
- **Geocoding**: OpenRouteService API / Mock service

## Project Structure

```
backend/
├── eld_backend/          # Django project settings
│   ├── settings.py       # Configuration
│   ├── urls.py           # Main URL routing
│   ├── wsgi.py           # WSGI application
│   └── asgi.py           # ASGI application
├── trips/                # Trip management app
│   ├── models.py         # Trip and RouteStop models
│   ├── views.py          # API views
│   ├── serializers.py    # DRF serializers
│   ├── hos_calculator.py # HOS business logic
│   ├── route_service.py  # Geocoding and routing
│   ├── urls.py           # Trip API routes
│   └── admin.py          # Django admin
├── logs/                 # ELD log sheets app
│   ├── models.py         # DailyLogSheet and DutyStatusEntry models
│   ├── views.py          # Log API views
│   ├── eld_generator.py  # PDF generation
│   ├── urls.py           # Log API routes
│   └── admin.py          # Django admin
├── manage.py             # Django management script
├── requirements.txt      # Python dependencies
├── setup.sh              # Setup script
└── .env.example          # Environment variables template
```

## Installation

### Prerequisites

- Python 3.9 or higher
- pip (Python package manager)
- Virtual environment (recommended)

### Quick Start

1. **Run the setup script**:
   ```bash
   cd backend
   chmod +x setup.sh
   ./setup.sh
   ```

2. **Activate virtual environment**:
   ```bash
   source venv/bin/activate
   ```

3. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Run migrations**:
   ```bash
   python manage.py migrate
   ```

5. **Create superuser** (optional):
   ```bash
   python manage.py createsuperuser
   ```

6. **Run development server**:
   ```bash
   python manage.py runserver
   ```

The API will be available at `http://localhost:8000/api/`

### Manual Installation

If you prefer manual setup:

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Run migrations
python manage.py migrate

# Start server
python manage.py runserver
```

## API Endpoints

### Trip Planning

#### POST /api/trip/plan/
Plan a trip with HOS calculations and route mapping.

**Request Body**:
```json
{
  "current_location": "New York, NY",
  "pickup_location": "Chicago, IL",
  "dropoff_location": "Los Angeles, CA",
  "current_cycle_used": 35.5
}
```

**Response**:
```json
{
  "id": 1,
  "current_location": "New York, NY",
  "pickup_location": "Chicago, IL",
  "dropoff_location": "Los Angeles, CA",
  "current_cycle_used": 35.5,
  "total_distance_miles": 2789.5,
  "total_duration_hours": 50.7,
  "estimated_days": 3,
  "available_driving_hours": 34.5,
  "requires_34_hour_restart": false,
  "route_data": { ... },
  "hos_schedule": { ... },
  "stops": [ ... ]
}
```

#### GET /api/trip/{id}/
Get trip details.

#### GET /api/trip/{id}/summary/
Get trip summary with HOS details.

### ELD Log Sheets

#### GET /api/logs/trip/{trip_id}/
Get all log sheets for a trip.

**Response**:
```json
[
  {
    "id": 1,
    "log_date": "2026-04-26",
    "total_miles": 929.8,
    "off_duty_hours": 2.0,
    "sleeper_berth_hours": 10.0,
    "driving_hours": 11.0,
    "on_duty_not_driving_hours": 1.0,
    "total_hours": 24.0,
    "is_valid": true,
    "duty_status_timeline": [ ... ],
    "remarks": [ ... ]
  }
]
```

#### GET /api/logs/trip/{trip_id}/export/
Export log sheets as PDF.

**Response**: PDF file download

## HOS Business Logic

The application implements FMCSA 49 CFR Part 395 rules:

### Rules Implemented

| Rule | Limit | Description |
|------|-------|-------------|
| **Weekly Cycle** | 70 hrs / 8 days | Rolling 8-day window |
| **Daily Window** | 14 hours | Maximum on-duty window after 10 hrs off |
| **Max Driving** | 11 hours | Maximum driving in duty period |
| **Rest Break** | 30 minutes | Required after 8 cumulative driving hours |
| **Off-Duty Reset** | 10 hours | Minimum consecutive off-duty |
| **34-Hour Restart** | 34 hours | Optional full cycle reset |
| **Fuel Stops** | Every ≤1,000 miles | Mandatory refueling |
| **Pickup/Dropoff** | 1 hour each | On Duty, Not Driving |

### HOS Calculator

The `HOSCalculator` class in `trips/hos_calculator.py` provides:

- Trip schedule calculation
- Duty period tracking
- Break and rest stop insertion
- Compliance validation
- Violation detection

## Configuration

### Environment Variables

Edit `.env` file:

```env
# Django Settings
DEBUG=True
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=localhost,127.0.0.1

# CORS
CORS_ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000

# Database (SQLite for development)
DB_ENGINE=django.db.backends.sqlite3
DB_NAME=db.sqlite3

# OpenRouteService API
OPENROUTE_API_KEY=your-api-key-here
```

### Database Configuration

**Development (SQLite)**:
```env
DB_ENGINE=django.db.backends.sqlite3
DB_NAME=db.sqlite3
```

**Production (PostgreSQL)**:
```env
DB_ENGINE=django.db.backends.postgresql
DB_NAME=eld_generator
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

## Development

### Running Tests

```bash
python manage.py test
```

### Creating Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### Django Admin

Access admin interface at `http://localhost:8000/admin/`

Create superuser:
```bash
python manage.py createsuperuser
```

### API Documentation

Browse API at `http://localhost:8000/api/` using Django REST Framework's browsable API.

## Deployment

### Production Checklist

1. **Set DEBUG=False** in `.env`
2. **Configure PostgreSQL** database
3. **Set strong SECRET_KEY**
4. **Configure ALLOWED_HOSTS**
5. **Set up static files**: `python manage.py collectstatic`
6. **Use production WSGI server** (Gunicorn, uWSGI)
7. **Set up HTTPS**
8. **Configure CORS** for frontend domain

### Deployment Platforms

**Railway**:
```bash
# Install Railway CLI
npm install -g @railway/cli

# Deploy
railway login
railway init
railway up
```

**Render**:
- Connect GitHub repository
- Set build command: `pip install -r requirements.txt`
- Set start command: `gunicorn eld_backend.wsgi:application`

**Heroku**:
```bash
# Install Heroku CLI
heroku create eld-backend
git push heroku main
heroku run python manage.py migrate
```

## Troubleshooting

### Common Issues

**Import errors**:
```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

**Database errors**:
```bash
# Reset database
rm db.sqlite3
python manage.py migrate
```

**CORS errors**:
- Check `CORS_ALLOWED_ORIGINS` in `.env`
- Ensure frontend URL is included

**Geocoding not working**:
- Add OpenRouteService API key to `.env`
- Or use mock geocoding (automatic fallback)

## License

MIT License - See LICENSE file for details

## Support

For issues and questions, please open an issue on GitHub.