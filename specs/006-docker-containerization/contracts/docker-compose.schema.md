# Docker Compose Schema Contract

**Feature**: 006-docker-containerization
**Date**: 2026-02-05
**Version**: 1.0.0

---

## Overview

This document defines the contract for the `docker-compose.yml` file. The Docker Agent (Gordon) must generate a compose file that adheres to this schema.

---

## Compose File Schema

### Root Level

```yaml
# docker-compose.yml
services:
  backend: <BackendServiceSchema>
  frontend: <FrontendServiceSchema>

networks:
  app-network: <NetworkSchema>
```

---

## Service Schemas

### BackendServiceSchema

```yaml
backend:
  build: string              # Required: Build context path
  container_name: string     # Required: Container identifier
  ports:
    - string                 # Required: Port mapping "host:container"
  env_file:
    - string                 # Required: Path to .env file
  networks:
    - string                 # Required: Network name(s)
  restart: string            # Optional: Restart policy
  healthcheck:               # Optional: Health check configuration
    test: [string]
    interval: string
    timeout: string
    retries: integer
```

**Required Values**:
| Property | Value | Constraint |
|----------|-------|------------|
| build | `./backend` | Must be relative path |
| container_name | `hackathon-backend` | Must match naming convention |
| ports | `["8001:8001"]` | Host port must be 8001 |
| env_file | `["./backend/.env"]` | File must exist |
| networks | `["app-network"]` | Must reference defined network |

**Optional Values**:
| Property | Default | Constraint |
|----------|---------|------------|
| restart | `unless-stopped` | One of: no, always, unless-stopped, on-failure |

---

### FrontendServiceSchema

```yaml
frontend:
  build: string              # Required: Build context path
  container_name: string     # Required: Container identifier
  ports:
    - string                 # Required: Port mapping "host:container"
  env_file:
    - string                 # Required: Path to .env file
  depends_on:
    - string                 # Required: Service dependencies
  networks:
    - string                 # Required: Network name(s)
  restart: string            # Optional: Restart policy
  environment:               # Optional: Runtime environment overrides
    - string
```

**Required Values**:
| Property | Value | Constraint |
|----------|-------|------------|
| build | `./frontend` | Must be relative path |
| container_name | `hackathon-frontend` | Must match naming convention |
| ports | `["3000:3000"]` | Host port must be 3000 |
| env_file | `["./frontend/.env"]` | File must exist |
| depends_on | `["backend"]` | Must reference backend service |
| networks | `["app-network"]` | Must reference defined network |

**Optional Values**:
| Property | Default | Constraint |
|----------|---------|------------|
| restart | `unless-stopped` | One of: no, always, unless-stopped, on-failure |
| environment | `[]` | Can override env_file values |

---

## Network Schema

### NetworkSchema

```yaml
app-network:
  driver: string             # Required: Network driver
  name: string               # Optional: External name
```

**Required Values**:
| Property | Value | Constraint |
|----------|-------|------------|
| driver | `bridge` | Must be bridge for local development |

---

## Environment Variable Contracts

### Backend Environment Contract

The backend `.env` file must provide:

```bash
# Required - Application will fail without these
DATABASE_URL=<postgresql-connection-string>
OPENAI_API_KEY=<openai-api-key>
JWT_SECRET_KEY=<jwt-secret>

# Optional - Defaults exist
ENVIRONMENT=development
CORS_ORIGINS=http://localhost:3000
```

**Validation Rules**:
| Variable | Format | Example |
|----------|--------|---------|
| DATABASE_URL | `postgresql://user:pass@host:port/db` | `postgresql://user:pass@ep-xxx.neon.tech/neondb` |
| OPENAI_API_KEY | `sk-*` | `sk-abc123...` |
| JWT_SECRET_KEY | Non-empty string | `my-super-secret-key` |

---

### Frontend Environment Contract

The frontend `.env` file must provide:

```bash
# Required - Application will fail without these
NEXT_PUBLIC_API_URL=<backend-url>
BETTER_AUTH_SECRET=<auth-secret>
DATABASE_URL=<postgresql-connection-string>

# Optional - Defaults exist
NEXTAUTH_URL=http://localhost:3000
```

**Validation Rules**:
| Variable | Format | Example |
|----------|--------|---------|
| NEXT_PUBLIC_API_URL | HTTP(S) URL | `http://localhost:8001` or `http://backend:8001` |
| BETTER_AUTH_SECRET | Non-empty string | `my-auth-secret` |
| DATABASE_URL | PostgreSQL connection string | `postgresql://...` |

---

## Port Contract

| Service | Container Port | Host Port | Protocol |
|---------|---------------|-----------|----------|
| backend | 8001 | 8001 | TCP/HTTP |
| frontend | 3000 | 3000 | TCP/HTTP |

**Conflict Rules**:
- No two services may bind to the same host port
- Host ports 8001 and 3000 must be available on the host machine

---

## Network Contract

### Service Discovery

Services can communicate using service names as hostnames:

| From | To | URL Pattern |
|------|-------|-------------|
| frontend | backend | `http://backend:8001/api/...` |
| host | backend | `http://localhost:8001/api/...` |
| host | frontend | `http://localhost:3000/...` |

### Network Isolation

- All services must be on `app-network`
- External access only through published ports
- No service-to-service communication bypassing the network

---

## Example Compliant docker-compose.yml

```yaml
services:
  backend:
    build: ./backend
    container_name: hackathon-backend
    ports:
      - "8001:8001"
    env_file:
      - ./backend/.env
    networks:
      - app-network
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8001/docs"]
      interval: 30s
      timeout: 10s
      retries: 3

  frontend:
    build: ./frontend
    container_name: hackathon-frontend
    ports:
      - "3000:3000"
    env_file:
      - ./frontend/.env
    depends_on:
      - backend
    networks:
      - app-network
    restart: unless-stopped

networks:
  app-network:
    driver: bridge
```

---

## Validation Checklist

- [ ] `services.backend` exists and has all required properties
- [ ] `services.frontend` exists and has all required properties
- [ ] `services.frontend.depends_on` includes `backend`
- [ ] `networks.app-network` is defined with bridge driver
- [ ] All services reference `app-network`
- [ ] Port mappings are unique
- [ ] env_file paths are valid relative paths
- [ ] Container names follow naming convention
