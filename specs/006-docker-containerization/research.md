# Research: Docker Containerization (Phase IV.A)

**Feature**: 006-docker-containerization
**Date**: 2026-02-05
**Status**: Complete

---

## Research Questions

| ID | Question | Status |
|----|----------|--------|
| R-001 | Python/FastAPI containerization best practices | ✅ Resolved |
| R-002 | Next.js containerization best practices | ✅ Resolved |
| R-003 | Docker Compose v2 configuration patterns | ✅ Resolved |
| R-004 | Layer caching optimization strategies | ✅ Resolved |
| R-005 | uv package manager in Docker containers | ✅ Resolved |
| R-006 | Minikube compatibility requirements | ✅ Resolved |

---

## R-001: Python/FastAPI Containerization Best Practices

### Context
The backend is a FastAPI application with Python 3.11+, using pyproject.toml for dependencies. It includes psycopg2-binary for PostgreSQL connectivity.

### Research Findings

**Base Image Selection**:
| Image | Size | Pros | Cons |
|-------|------|------|------|
| `python:3.11` | ~1GB | Full toolchain, all packages work | Large image size |
| `python:3.11-slim` | ~150MB | Small size, glibc included | May need extra build deps |
| `python:3.11-alpine` | ~50MB | Smallest size | musl libc issues with psycopg2 |

**Decision**: Use `python:3.11-slim`
- psycopg2-binary requires glibc (not musl), making alpine problematic
- Slim variant provides good balance of size and compatibility
- Can install build dependencies if needed, then remove in multi-stage

**Dockerfile Pattern**:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies first (cached layer)
COPY pyproject.toml ./
RUN pip install --no-cache-dir .

# Copy application code (changes frequently)
COPY src/ ./src/
COPY ai_agents/ ./ai_agents/
COPY mcp_server/ ./mcp_server/

EXPOSE 8001

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8001"]
```

---

## R-002: Next.js Containerization Best Practices

### Context
The frontend is a Next.js 14.2.35 application using TypeScript and the App Router. It needs to connect to the backend API.

### Research Findings

**Base Image Selection**:
| Image | Size | Pros | Cons |
|-------|------|------|------|
| `node:20` | ~1GB | Full toolchain | Large image size |
| `node:20-slim` | ~200MB | Smaller than full | Larger than alpine |
| `node:20-alpine` | ~130MB | Smallest | May have native module issues |

**Decision**: Use `node:20-alpine` with multi-stage build
- Next.js doesn't have native module dependencies that require glibc
- Multi-stage build keeps final image small
- Standalone output mode reduces final image size further

**Dockerfile Pattern** (Multi-Stage):
```dockerfile
# Build stage
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Production stage
FROM node:20-alpine AS runner
WORKDIR /app
COPY --from=builder /app/.next/standalone ./
COPY --from=builder /app/.next/static ./.next/static
COPY --from=builder /app/public ./public
EXPOSE 3000
CMD ["node", "server.js"]
```

**Note**: The multi-stage pattern above requires `output: 'standalone'` in next.config.js. Since we cannot modify application code, we'll use a simpler pattern that runs `npm start`.

**Simplified Pattern** (No Code Changes):
```dockerfile
FROM node:20-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "start"]
```

---

## R-003: Docker Compose v2 Configuration Patterns

### Context
Need to orchestrate two services (frontend, backend) with environment variable injection and inter-service networking.

### Research Findings

**Compose Version**:
- Docker Compose v2 is the current standard
- The `version` key is now optional and ignored
- Use `docker compose` (with space) not `docker-compose` (hyphen)

**Service Discovery**:
- Services can reach each other by service name
- Frontend can call backend at `http://backend:8001`
- Named networks provide isolation

**Environment Variable Handling**:
| Method | Pros | Cons |
|--------|------|------|
| `environment:` block | Simple, visible | Secrets in compose file |
| `env_file:` directive | Secrets separate | Requires .env file |
| Docker secrets | Most secure | Overkill for local dev |

**Decision**: Use `env_file` directive
- Keeps secrets out of docker-compose.yml
- .env files are gitignored
- Easy to switch between environments

**Pattern**:
```yaml
services:
  backend:
    build: ./backend
    ports:
      - "8001:8001"
    env_file:
      - ./backend/.env
    networks:
      - app-network

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    env_file:
      - ./frontend/.env
    depends_on:
      - backend
    networks:
      - app-network

networks:
  app-network:
    driver: bridge
```

---

## R-004: Layer Caching Optimization Strategies

### Context
Developers will frequently rebuild containers after code changes. Build time should be minimized.

### Research Findings

**Docker Layer Caching Rules**:
1. Each Dockerfile instruction creates a layer
2. If a layer's input changes, it and all subsequent layers rebuild
3. Order instructions from least-changing to most-changing

**Optimization Strategies**:

1. **Separate dependency installation from code copy**:
   ```dockerfile
   # Dependencies change rarely
   COPY package.json package-lock.json ./
   RUN npm ci

   # Code changes frequently
   COPY . .
   ```

2. **Use .dockerignore to exclude unnecessary files**:
   ```
   .git
   node_modules
   .next
   __pycache__
   .venv
   .env
   *.pyc
   ```

3. **Pin base image versions** for reproducibility:
   ```dockerfile
   FROM python:3.11.7-slim  # Specific version
   ```

**Decision**: Implement all three strategies
- Layer ordering in Dockerfiles
- .dockerignore files for both services
- Consider pinned versions (but use latest minor for security patches)

---

## R-005: uv Package Manager in Docker Containers

### Context
The project uses `uv` for local Python dependency management. Should we use it in Docker?

### Research Findings

**uv in Docker**:
| Approach | Build Time | Complexity | Caching |
|----------|------------|------------|---------|
| Install uv, use uv | Faster initial | Medium | Requires uv cache layer |
| Use pip directly | Slower initial | Low | Standard pip cache |

**Considerations**:
- uv requires installation: `pip install uv` or curl install
- uv's speed benefits are most significant on first install
- Docker layer caching makes subsequent builds fast regardless
- pip is pre-installed and well-understood

**Decision**: Use pip for Docker builds
- Simpler Dockerfile
- No additional tool installation
- Layer caching negates uv's speed advantage
- pyproject.toml works with pip via `pip install .`

---

## R-006: Minikube Compatibility Requirements

### Context
Phase IV.B will deploy these images to Minikube. Images must be compatible.

### Research Findings

**Minikube Image Loading Options**:
1. **Build inside Minikube's Docker daemon**:
   ```bash
   eval $(minikube docker-env)
   docker-compose build
   ```

2. **Push to registry, pull in Minikube**:
   - Requires registry setup (out of scope)

3. **Use `minikube image load`**:
   ```bash
   docker-compose build
   minikube image load hackathon-backend:latest
   minikube image load hackathon-frontend:latest
   ```

**Compatibility Requirements**:
- Linux-based images (not Windows containers)
- Standard OCI image format
- No Docker Desktop-specific features
- Reasonable image size (< 1GB each preferred)

**Decision**: Ensure images are Minikube-compatible
- Use Linux-based base images (python:slim, node:alpine)
- Avoid Docker Desktop extensions
- Keep images under 1GB each
- Document loading method in quickstart.md

---

## Summary of Decisions

| Research Item | Decision | Rationale |
|---------------|----------|-----------|
| Backend base image | `python:3.11-slim` | glibc for psycopg2, small size |
| Frontend base image | `node:20-alpine` | Smallest compatible option |
| Compose pattern | `env_file` directive | Secrets separated |
| Layer caching | Dependencies first, code second | Faster rebuilds |
| Package manager | pip (not uv) | Simpler, caching negates speed diff |
| Minikube compat | Linux images, OCI format | Future-proofing for Phase IV.B |

---

## References

- [Docker Python Best Practices](https://docs.docker.com/language/python/)
- [Next.js Docker Deployment](https://nextjs.org/docs/pages/building-your-application/deploying#docker-image)
- [Docker Compose Specification](https://docs.docker.com/compose/compose-file/)
- [Minikube Image Loading](https://minikube.sigs.k8s.io/docs/handbook/pushing/)
