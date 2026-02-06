# Quick Start Guide: Docker Containerization

**Feature**: 006-docker-containerization
**Date**: 2026-02-05

---

## Prerequisites

Before starting, ensure you have:

- [ ] **Docker Desktop** installed and running
  - Windows: Docker Desktop for Windows with WSL2 backend
  - macOS: Docker Desktop for Mac
  - Linux: Docker Engine + Docker Compose v2
- [ ] **Git** installed (to clone the repository)
- [ ] **Valid `.env` files** in both `backend/` and `frontend/` directories

---

## Quick Start (3 Commands)

```bash
# 1. Clone the repository (if not already done)
git clone <repository-url>
cd hackathon2_phase4

# 2. Build the containers
docker compose build

# 3. Start the application
docker compose up
```

**Access the application**:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8001
- API Documentation: http://localhost:8001/docs

---

## Environment Setup

### Backend (.env)

Create `backend/.env` with the following variables:

```bash
# Required
DATABASE_URL=postgresql://user:password@your-neon-host.neon.tech/neondb
OPENAI_API_KEY=sk-your-openai-api-key
JWT_SECRET_KEY=your-jwt-secret-key

# Optional (defaults shown)
ENVIRONMENT=development
CORS_ORIGINS=http://localhost:3000
```

### Frontend (.env)

Create `frontend/.env` with the following variables:

```bash
# Required
NEXT_PUBLIC_API_URL=http://localhost:8001
BETTER_AUTH_SECRET=your-better-auth-secret
DATABASE_URL=postgresql://user:password@your-neon-host.neon.tech/neondb

# Optional
NEXTAUTH_URL=http://localhost:3000
```

---

## Common Commands

### Building

```bash
# Build all services
docker compose build

# Build a specific service
docker compose build backend
docker compose build frontend

# Build with no cache (force full rebuild)
docker compose build --no-cache
```

### Starting

```bash
# Start in foreground (see logs)
docker compose up

# Start in background (detached)
docker compose up -d

# Start a specific service
docker compose up backend
```

### Stopping

```bash
# Stop all services
docker compose down

# Stop and remove volumes
docker compose down -v

# Stop a specific service
docker compose stop frontend
```

### Viewing Logs

```bash
# All services
docker compose logs

# Follow logs in real-time
docker compose logs -f

# Specific service
docker compose logs backend
docker compose logs -f frontend
```

### Executing Commands

```bash
# Run a command in a running container
docker compose exec backend bash
docker compose exec frontend sh

# Check environment variables
docker compose exec backend env
docker compose exec frontend env
```

---

## Troubleshooting

### Container Won't Start

1. **Check logs**:
   ```bash
   docker compose logs backend
   docker compose logs frontend
   ```

2. **Verify .env files exist**:
   ```bash
   ls -la backend/.env
   ls -la frontend/.env
   ```

3. **Check port availability**:
   ```bash
   # Windows (PowerShell)
   netstat -an | findstr "3000 8001"

   # macOS/Linux
   lsof -i :3000
   lsof -i :8001
   ```

### Database Connection Failed

1. **Verify DATABASE_URL** in `.env` is correct
2. **Check Neon PostgreSQL** is accessible from your network
3. **Test connection** (if psql is installed):
   ```bash
   psql $DATABASE_URL
   ```

### Frontend Can't Reach Backend

1. **Ensure both containers are running**:
   ```bash
   docker compose ps
   ```

2. **Check network connectivity**:
   ```bash
   docker compose exec frontend ping backend
   ```

3. **Verify NEXT_PUBLIC_API_URL**:
   - For container-to-container: `http://backend:8001`
   - For browser requests: `http://localhost:8001`

### Build Fails

1. **Clear Docker cache**:
   ```bash
   docker compose build --no-cache
   ```

2. **Check disk space**:
   ```bash
   docker system df
   docker system prune  # Clean up unused resources
   ```

3. **Verify all source files exist**:
   ```bash
   ls backend/src/
   ls frontend/app/
   ```

---

## Development Workflow

### Making Code Changes

1. Make your changes to source files
2. Rebuild the affected service:
   ```bash
   docker compose build backend  # or frontend
   ```
3. Restart the service:
   ```bash
   docker compose up -d backend  # or frontend
   ```

### Hot Reload (Development Mode)

For active development with hot reload, you can mount source directories as volumes. Add to `docker-compose.yml`:

```yaml
services:
  backend:
    volumes:
      - ./backend/src:/app/src
  frontend:
    volumes:
      - ./frontend/app:/app/app
      - ./frontend/components:/app/components
```

**Note**: This requires modifying docker-compose.yml and may affect build caching.

---

## Preparing for Kubernetes (Phase IV.B)

After validating Docker containers work correctly, prepare for Minikube deployment:

### Option 1: Build Inside Minikube

```bash
# Point Docker CLI to Minikube's daemon
eval $(minikube docker-env)

# Build images (they'll be available in Minikube)
docker compose build
```

### Option 2: Load Images into Minikube

```bash
# Build locally first
docker compose build

# Load into Minikube
minikube image load hackathon-backend:latest
minikube image load hackathon-frontend:latest
```

---

## Validation Checklist

Before considering containerization complete, verify:

- [ ] `docker compose build` completes without errors
- [ ] `docker compose up` starts both services
- [ ] http://localhost:3000 loads the frontend
- [ ] http://localhost:8001/docs loads the API documentation
- [ ] Frontend can make API calls to backend
- [ ] Backend can connect to Neon PostgreSQL
- [ ] Environment variables are correctly injected
- [ ] Incremental rebuilds are fast (< 90 seconds)

---

## Getting Help

- **Docker Documentation**: https://docs.docker.com/
- **Docker Compose Reference**: https://docs.docker.com/compose/
- **Next.js Docker Guide**: https://nextjs.org/docs/deployment#docker-image
- **FastAPI Docker Guide**: https://fastapi.tiangolo.com/deployment/docker/
