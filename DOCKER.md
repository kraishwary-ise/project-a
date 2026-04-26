# Docker Deployment Guide

This guide explains how to run the ELD Log Generator application using Docker containers.

## Prerequisites

- Docker Engine 20.10 or higher
- Docker Compose 2.0 or higher
- 2GB free disk space
- Ports 80 and 8000 available

## Quick Start

### 1. Build and Start All Services

```bash
# From the project-a directory
docker-compose up --build
```

This single command will:
- Build the Django backend container
- Build the React frontend container with Nginx
- Create a shared network for inter-container communication
- Start both services
- Set up persistent volume for database

### 2. Access the Application

Once containers are running:
- **Frontend**: http://localhost
- **Backend API**: http://localhost:8000/api/
- **Admin Panel**: http://localhost:8000/admin/

## Docker Commands

### Start Services (Detached Mode)
```bash
docker-compose up -d
```

### Stop Services
```bash
docker-compose down
```

### Stop and Remove Volumes
```bash
docker-compose down -v
```

### View Logs
```bash
# All services
docker-compose logs -f

# Backend only
docker-compose logs -f backend

# Frontend only
docker-compose logs -f frontend
```

### Rebuild Containers
```bash
# Rebuild all
docker-compose up --build

# Rebuild specific service
docker-compose up --build backend
```

### Execute Commands in Containers
```bash
# Django management commands
docker-compose exec backend python manage.py createsuperuser
docker-compose exec backend python manage.py migrate
docker-compose exec backend python manage.py shell

# Access backend shell
docker-compose exec backend sh

# Access frontend shell
docker-compose exec frontend sh
```

## Architecture

### Services

1. **Backend (Django)**
   - Container: `eld-backend`
   - Port: 8000
   - Base Image: `python:3.11-slim`
   - Features:
     - Django REST Framework API
     - SQLite database with persistent volume
     - Auto-migration on startup
     - Health checks

2. **Frontend (React + Nginx)**
   - Container: `eld-frontend`
   - Port: 80
   - Base Image: `node:18-alpine` (build) + `nginx:alpine` (serve)
   - Features:
     - Production-optimized React build
     - Nginx reverse proxy for API requests
     - Gzip compression
     - Static asset caching
     - Health checks

### Network

- **Network Name**: `eld-network`
- **Type**: Bridge network
- **Purpose**: Enables frontend to communicate with backend using service name `backend`

### Volumes

- **backend-data**: Persists SQLite database across container restarts

## Environment Variables

### Backend Environment Variables

Set in `docker-compose.yml` or create a `.env` file:

```env
DEBUG=True
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=localhost,127.0.0.1,backend
DATABASE_URL=sqlite:///data/db.sqlite3
OPENROUTE_API_KEY=your-api-key-here
```

### Frontend Build Variables

Set in `frontend/.env` if needed:

```env
VITE_API_URL=http://localhost:8000
```

## Production Deployment

### 1. Update Environment Variables

Create a `.env` file in the project root:

```env
DEBUG=False
SECRET_KEY=generate-a-strong-secret-key
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
OPENROUTE_API_KEY=your-production-api-key
```

### 2. Use Production Compose File

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    restart: always
    environment:
      - DEBUG=False
      - SECRET_KEY=${SECRET_KEY}
      - ALLOWED_HOSTS=${ALLOWED_HOSTS}
    volumes:
      - backend-data:/app/data
    networks:
      - eld-network

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    restart: always
    ports:
      - "80:80"
      - "443:443"
    depends_on:
      - backend
    networks:
      - eld-network

networks:
  eld-network:
    driver: bridge

volumes:
  backend-data:
    driver: local
```

### 3. Deploy

```bash
docker-compose -f docker-compose.prod.yml up -d
```

## Troubleshooting

### Container Won't Start

```bash
# Check logs
docker-compose logs backend
docker-compose logs frontend

# Check container status
docker-compose ps
```

### Port Already in Use

```bash
# Change ports in docker-compose.yml
services:
  backend:
    ports:
      - "8001:8000"  # Use different host port
  frontend:
    ports:
      - "8080:80"    # Use different host port
```

### Database Issues

```bash
# Reset database
docker-compose down -v
docker-compose up --build

# Or manually delete volume
docker volume rm project-a_backend-data
```

### Frontend Can't Connect to Backend

1. Check backend is running: `docker-compose ps`
2. Check network: `docker network inspect project-a_eld-network`
3. Verify nginx.conf proxy settings
4. Check backend ALLOWED_HOSTS includes 'backend'

### Build Failures

```bash
# Clean build
docker-compose down
docker system prune -a
docker-compose up --build
```

## Health Checks

Both services include health checks:

```bash
# Check health status
docker-compose ps

# Manual health check
curl http://localhost:8000/api/
curl http://localhost/
```

## Performance Optimization

### Backend
- Use Gunicorn instead of Django dev server in production
- Configure PostgreSQL instead of SQLite for production
- Enable Redis for caching

### Frontend
- Nginx already includes gzip compression
- Static assets cached for 1 year
- Consider CDN for static files in production

## Backup and Restore

### Backup Database

```bash
# Create backup
docker-compose exec backend python manage.py dumpdata > backup.json

# Or copy SQLite file
docker cp eld-backend:/app/data/db.sqlite3 ./backup.sqlite3
```

### Restore Database

```bash
# From JSON backup
docker cp backup.json eld-backend:/app/
docker-compose exec backend python manage.py loaddata backup.json

# Or copy SQLite file
docker cp backup.sqlite3 eld-backend:/app/data/db.sqlite3
docker-compose restart backend
```

## Monitoring

### Resource Usage

```bash
# View resource usage
docker stats

# Specific container
docker stats eld-backend eld-frontend
```

### Logs

```bash
# Follow logs
docker-compose logs -f --tail=100

# Export logs
docker-compose logs > application.log
```

## Scaling

To run multiple backend instances:

```bash
docker-compose up --scale backend=3
```

Note: You'll need to configure a load balancer (like Nginx) to distribute traffic.

## Security Best Practices

1. **Never commit secrets**: Use `.env` files (add to `.gitignore`)
2. **Use strong SECRET_KEY**: Generate with `python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'`
3. **Disable DEBUG in production**: Set `DEBUG=False`
4. **Use HTTPS**: Configure SSL certificates with Let's Encrypt
5. **Regular updates**: Keep base images updated
6. **Scan for vulnerabilities**: Use `docker scan eld-backend`

## Support

For issues or questions:
1. Check logs: `docker-compose logs`
2. Verify configuration: `docker-compose config`
3. Review this guide
4. Check Docker documentation: https://docs.docker.com/

---
