# Data Model: Docker Containerization Artifacts

**Feature**: 006-docker-containerization
**Date**: 2026-02-05
**Status**: Complete

---

## Overview

This document defines the Docker artifacts (files) that will be created during implementation. Since this feature involves containerization rather than application data, the "data model" describes the structure and content of Docker configuration files.

---

## Artifact Definitions

### 1. Backend Dockerfile

**Location**: `backend/Dockerfile`
**Purpose**: Define the container image for the FastAPI backend service

**Structure**:
```
┌─────────────────────────────────────┐
│ Base Image: python:3.11-slim        │
├─────────────────────────────────────┤
│ Working Directory: /app             │
├─────────────────────────────────────┤
│ Layer 1: System dependencies        │
│ Layer 2: Python dependencies        │
│ Layer 3: Application code           │
├─────────────────────────────────────┤
│ Exposed Port: 8001                  │
├─────────────────────────────────────┤
│ Entrypoint: uvicorn                 │
└─────────────────────────────────────┘
```

**Required Components**:
| Component | Value | Notes |
|-----------|-------|-------|
| FROM | `python:3.11-slim` | Base image |
| WORKDIR | `/app` | Application root |
| COPY | `pyproject.toml` | Dependencies first |
| RUN | `pip install .` | Install dependencies |
| COPY | `src/`, `ai_agents/`, `mcp_server/` | Application code |
| EXPOSE | `8001` | FastAPI port |
| CMD | `uvicorn src.main:app --host 0.0.0.0 --port 8001` | Startup command |

---

### 2. Frontend Dockerfile

**Location**: `frontend/Dockerfile`
**Purpose**: Define the container image for the Next.js frontend service

**Structure**:
```
┌─────────────────────────────────────┐
│ Base Image: node:20-alpine          │
├─────────────────────────────────────┤
│ Working Directory: /app             │
├─────────────────────────────────────┤
│ Layer 1: Package files              │
│ Layer 2: npm install                │
│ Layer 3: Application code           │
│ Layer 4: Build output               │
├─────────────────────────────────────┤
│ Exposed Port: 3000                  │
├─────────────────────────────────────┤
│ Entrypoint: npm start               │
└─────────────────────────────────────┘
```

**Required Components**:
| Component | Value | Notes |
|-----------|-------|-------|
| FROM | `node:20-alpine` | Base image |
| WORKDIR | `/app` | Application root |
| COPY | `package*.json` | Dependencies first |
| RUN | `npm ci` | Clean install |
| COPY | `.` | Application code |
| RUN | `npm run build` | Build Next.js |
| EXPOSE | `3000` | Next.js port |
| CMD | `npm start` | Production server |

---

### 3. Docker Compose File

**Location**: `docker-compose.yml` (repository root)
**Purpose**: Orchestrate multi-service local development environment

**Structure**:
```yaml
# Schema version: Compose Specification (v2)
services:
  backend:
    # FastAPI service definition
  frontend:
    # Next.js service definition
networks:
  app-network:
    # Shared network for service discovery
```

**Service Definitions**:

#### Backend Service
| Property | Value | Description |
|----------|-------|-------------|
| build | `./backend` | Build context |
| container_name | `hackathon-backend` | Container identifier |
| ports | `8001:8001` | Host:Container mapping |
| env_file | `./backend/.env` | Environment variables |
| networks | `app-network` | Network membership |
| restart | `unless-stopped` | Restart policy |

#### Frontend Service
| Property | Value | Description |
|----------|-------|-------------|
| build | `./frontend` | Build context |
| container_name | `hackathon-frontend` | Container identifier |
| ports | `3000:3000` | Host:Container mapping |
| env_file | `./frontend/.env` | Environment variables |
| depends_on | `backend` | Startup order |
| networks | `app-network` | Network membership |
| restart | `unless-stopped` | Restart policy |

---

### 4. Environment Variable Templates

#### Backend .env.example
**Location**: `backend/.env.example`

| Variable | Example Value | Required | Description |
|----------|---------------|----------|-------------|
| DATABASE_URL | `postgresql://user:pass@host/db` | Yes | Neon PostgreSQL connection |
| OPENAI_API_KEY | `sk-...` | Yes | OpenAI API authentication |
| JWT_SECRET_KEY | `your-secret-key` | Yes | JWT signing secret |
| ENVIRONMENT | `development` | No | Runtime environment |
| CORS_ORIGINS | `http://localhost:3000` | No | Allowed CORS origins |

#### Frontend .env.example
**Location**: `frontend/.env.example`

| Variable | Example Value | Required | Description |
|----------|---------------|----------|-------------|
| NEXT_PUBLIC_API_URL | `http://localhost:8001` | Yes | Backend API URL |
| BETTER_AUTH_SECRET | `your-auth-secret` | Yes | Better Auth secret |
| DATABASE_URL | `postgresql://user:pass@host/db` | Yes | For Better Auth |
| NEXTAUTH_URL | `http://localhost:3000` | No | Auth callback URL |

---

### 5. Dockerignore Files

#### Backend .dockerignore
**Location**: `backend/.dockerignore`

```
# Version control
.git
.gitignore

# Virtual environments
.venv
venv
__pycache__
*.pyc
*.pyo

# IDE
.vscode
.idea

# Environment files (use env_file directive)
.env

# Test artifacts
.pytest_cache
.coverage
htmlcov

# Local database
*.db
*.sqlite

# Build artifacts
*.egg-info
dist
build
```

#### Frontend .dockerignore
**Location**: `frontend/.dockerignore`

```
# Version control
.git
.gitignore

# Dependencies (reinstalled in container)
node_modules

# Build output (rebuilt in container)
.next
out

# IDE
.vscode
.idea

# Environment files (use env_file directive)
.env
.env.local
.env.*.local

# Debug logs
npm-debug.log*

# TypeScript cache
*.tsbuildinfo
```

---

## Relationships

```
┌─────────────────────────────────────────────────────────────┐
│                    docker-compose.yml                        │
│   ┌─────────────────────┐    ┌─────────────────────┐        │
│   │   backend service    │    │  frontend service   │        │
│   │                     │    │                     │        │
│   │  build: ./backend   │    │  build: ./frontend  │        │
│   │  env_file: .env     │    │  env_file: .env     │        │
│   │  port: 8001         │───▶│  port: 3000         │        │
│   │                     │    │  depends_on: backend│        │
│   └─────────────────────┘    └─────────────────────┘        │
│              │                          │                    │
│              ▼                          ▼                    │
│   ┌─────────────────────┐    ┌─────────────────────┐        │
│   │ backend/Dockerfile  │    │frontend/Dockerfile  │        │
│   └─────────────────────┘    └─────────────────────┘        │
│                                                              │
│   ┌──────────────────────────────────────────────┐          │
│   │              app-network (bridge)             │          │
│   │  backend ◄───────────────────────► frontend  │          │
│   └──────────────────────────────────────────────┘          │
└─────────────────────────────────────────────────────────────┘
```

---

## Validation Rules

### Dockerfile Validation
- [ ] Base image exists and is accessible
- [ ] All COPY sources exist in build context
- [ ] Exposed ports match application configuration
- [ ] CMD/ENTRYPOINT correctly starts application

### Docker Compose Validation
- [ ] All referenced Dockerfiles exist
- [ ] All env_file paths are valid
- [ ] Port mappings don't conflict
- [ ] Network configuration is valid

### Environment Validation
- [ ] All required variables have values
- [ ] DATABASE_URL is a valid PostgreSQL connection string
- [ ] OPENAI_API_KEY has valid format
- [ ] CORS_ORIGINS includes frontend URL

---

## Image Specifications

| Image | Base | Expected Size | Build Time |
|-------|------|--------------|------------|
| hackathon-backend | python:3.11-slim | ~500MB | ~60s |
| hackathon-frontend | node:20-alpine | ~700MB | ~90s |
| **Total** | - | **< 2GB** | ~150s |
