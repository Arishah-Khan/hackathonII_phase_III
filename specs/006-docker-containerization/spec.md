# Feature Specification: Docker Containerization (Phase IV.A)

**Feature Branch**: `006-docker-containerization`
**Created**: 2026-02-05
**Status**: Draft
**Input**: User description: "Phase IV.A Containerization Specification for frontend and backend services using SpecKit Plus and Docker Agent (Gordon)"

---

## Overview

This specification defines the containerization strategy for the existing hackathon application, comprising a FastAPI backend (with OpenAI Agents SDK, MCP Server, and Neon PostgreSQL connectivity) and a Next.js frontend (with Better Auth integration). The goal is to prepare both services for container-based deployment without modifying any application source code.

**Key Principle**: This phase is specification-only. All implementation will be performed by the Docker AI Agent (Gordon) in subsequent phases, following the spec-driven development methodology.

---

## Scope

### In Scope

- **Backend Containerization**: Define requirements for containerizing the FastAPI application with all its dependencies (OpenAI Agents SDK, MCP server, database drivers)
- **Frontend Containerization**: Define requirements for containerizing the Next.js application with production build optimization
- **Environment Variable Strategy**: Specify how `.env` files and secrets will be injected into containers
- **Port Exposure Strategy**: Define which ports each container exposes for local development
- **Image Naming Conventions**: Establish consistent naming and tagging standards
- **Docker Compose Orchestration**: Specify multi-container local development setup
- **Validation Criteria**: Define how to verify successful containerization

### Out of Scope (Deferred to Later Phases)

- Kubernetes manifests and deployments (Phase IV.B)
- Helm chart creation (Phase IV.B)
- CI/CD pipeline integration
- Production hardening (non-root users, security scanning)
- Container registry setup (DockerHub, GCR, ACR)
- Load balancing and scaling configurations
- Database containerization (Neon PostgreSQL is external SaaS)

---

## Non-Goals

1. **No Application Code Modifications**: The Dockerfiles must work with the existing codebase as-is
2. **No Production Optimization**: This phase targets local development with Docker Desktop and Minikube compatibility
3. **No Manual Docker Commands**: All containerization work will be agent-driven
4. **No Kubernetes Configuration**: K8s resources are explicitly deferred to Phase IV.B
5. **No Database Container**: The application uses Neon PostgreSQL (external), not a local database container

---

## Architecture Assumptions

### Existing Application Stack

| Component | Technology | Port | Notes |
|-----------|------------|------|-------|
| Backend API | FastAPI + Uvicorn | 8001 | Python 3.11+, uses `uv` for dependency management |
| MCP Server | FastMCP | 8000 | Part of backend, may run as subprocess |
| AI Agents | OpenAI Agents SDK | N/A | Library integrated into backend |
| Frontend | Next.js 14.2.35 | 3000 | TypeScript, uses npm |
| Database | Neon PostgreSQL | N/A | External SaaS (connection string in env) |
| Auth | Better Auth | N/A | Integrated into frontend |

### Directory Structure

```
hackathon2_phase4/
├── backend/
│   ├── src/                 # FastAPI application
│   ├── ai_agents/           # OpenAI Agents SDK integration
│   ├── mcp_server/          # MCP server implementation
│   ├── pyproject.toml       # Python dependencies (uv)
│   └── .env                 # Environment variables
├── frontend/
│   ├── app/                 # Next.js app router
│   ├── components/          # React components
│   ├── package.json         # Node.js dependencies
│   └── .env                 # Environment variables
└── specs/
    └── 006-docker-containerization/
        └── spec.md          # This specification
```

### External Dependencies

- **Neon PostgreSQL**: Database connection via `DATABASE_URL` environment variable
- **OpenAI API**: API key via `OPENAI_API_KEY` environment variable
- **Network**: Containers must communicate with external services and each other

---

## Docker Agent Responsibilities

The **Docker AI Agent (Gordon)** will be responsible for executing this specification. Gordon's responsibilities include:

### Primary Tasks

1. **Dockerfile Generation**
   - Create optimized Dockerfiles for both frontend and backend
   - Use multi-stage builds where beneficial
   - Follow Docker best practices for layer caching

2. **Image Optimization**
   - Select appropriate base images (slim/alpine variants where possible)
   - Minimize image size without sacrificing functionality
   - Ensure reproducible builds with pinned versions

3. **Docker Compose Configuration**
   - Create `docker-compose.yml` for local development
   - Configure service networking and dependencies
   - Set up volume mounts for development workflows

4. **Validation Execution**
   - Build images and verify they start correctly
   - Validate environment variable injection
   - Confirm services can communicate

### Constraints on Gordon

- **MUST NOT** modify any application source code (Python, TypeScript, configs)
- **MUST** follow Docker best practices for security and efficiency
- **MUST** target Docker Desktop + Minikube compatibility
- **MUST** document any assumptions or decisions made during implementation

---

## Container Design

### Backend Container

**Base Image**: Python 3.11 slim variant (e.g., `python:3.11-slim`)

**Purpose**: Run the FastAPI application with all backend dependencies including OpenAI Agents SDK and MCP server integration.

**Dockerfile Responsibilities**:

| Aspect | Requirement |
|--------|-------------|
| Dependency Installation | Install Python packages from `pyproject.toml` using `uv` or `pip` |
| Working Directory | Set to `/app` |
| Port Exposure | Expose port `8001` for the FastAPI server |
| Entry Point | Run `uvicorn src.main:app --host 0.0.0.0 --port 8001` |
| Environment | Accept environment variables for database, API keys, and configuration |
| Caching | Leverage Docker layer caching for dependencies |

**Required Environment Variables**:

| Variable | Purpose | Sensitivity |
|----------|---------|-------------|
| `DATABASE_URL` | Neon PostgreSQL connection string | Secret |
| `OPENAI_API_KEY` | OpenAI API authentication | Secret |
| `JWT_SECRET_KEY` | JWT token signing | Secret |
| `ENVIRONMENT` | Runtime environment (development/production) | Config |
| `CORS_ORIGINS` | Allowed CORS origins | Config |

### Frontend Container

**Base Image**: Node.js 20 alpine variant (e.g., `node:20-alpine`)

**Purpose**: Build and serve the Next.js application with production optimizations.

**Dockerfile Responsibilities**:

| Aspect | Requirement |
|--------|-------------|
| Dependency Installation | Install Node.js packages from `package.json` using npm |
| Build Step | Run `npm run build` for production-optimized Next.js build |
| Working Directory | Set to `/app` |
| Port Exposure | Expose port `3000` for the Next.js server |
| Entry Point | Run `npm run start` for production or `npm run dev` for development |
| Environment | Accept build-time and runtime environment variables |
| Caching | Leverage Docker layer caching for `node_modules` |

**Required Environment Variables**:

| Variable | Purpose | Sensitivity |
|----------|---------|-------------|
| `NEXT_PUBLIC_API_URL` | Backend API URL for client-side calls | Config |
| `BETTER_AUTH_SECRET` | Better Auth secret key | Secret |
| `DATABASE_URL` | Database connection (for Better Auth) | Secret |
| `NEXTAUTH_URL` | Auth callback URL | Config |

---

## Configuration & Environment Variables

### Environment Variable Strategy

1. **Development Mode**:
   - Use `.env` files in each service directory
   - Docker Compose reads from `.env` and passes to containers
   - Sensitive values remain in local `.env` files (gitignored)

2. **Container Injection**:
   - Pass environment variables via Docker Compose `environment` or `env_file` directive
   - No secrets baked into images
   - Support runtime override of all configuration

3. **Secret Handling**:
   - Secrets are never written to Dockerfiles or committed to version control
   - Use Docker Compose `env_file` directive to inject secrets at runtime
   - Document required secrets in `.env.example` files

### Port Exposure Strategy

| Service | Container Port | Host Port | Protocol |
|---------|---------------|-----------|----------|
| Backend API | 8001 | 8001 | HTTP |
| Frontend | 3000 | 3000 | HTTP |

**Rationale**: Use identical host and container ports for simplicity in local development. Kubernetes ingress will handle port mapping in Phase IV.B.

### Image Naming and Tagging Conventions

| Service | Image Name | Tag Pattern | Example |
|---------|------------|-------------|---------|
| Backend | `hackathon-backend` | `<version>`, `latest`, `dev` | `hackathon-backend:v1.0.0` |
| Frontend | `hackathon-frontend` | `<version>`, `latest`, `dev` | `hackathon-frontend:v1.0.0` |

**Tagging Rules**:
- `latest`: Most recent stable build
- `dev`: Development/testing builds
- `v<major>.<minor>.<patch>`: Semantic versioning for releases

---

## User Scenarios & Testing

### User Story 1 - Developer Local Setup (Priority: P1)

A developer clones the repository and wants to run the entire application stack locally using Docker.

**Why this priority**: This is the foundational use case. Without this, containerization has no value.

**Independent Test**: Can be fully tested by running `docker-compose up` and verifying both services respond on their respective ports.

**Acceptance Scenarios**:

1. **Given** Docker Desktop is installed and running, **When** the developer runs `docker-compose up`, **Then** both frontend and backend containers start successfully within 120 seconds
2. **Given** containers are running, **When** the developer accesses `http://localhost:3000`, **Then** the frontend UI loads and is functional
3. **Given** containers are running, **When** the developer accesses `http://localhost:8001/docs`, **Then** the FastAPI Swagger documentation loads

---

### User Story 2 - Environment Configuration (Priority: P1)

A developer needs to configure environment variables for different deployment scenarios.

**Why this priority**: Critical for both local development and future Kubernetes deployment.

**Independent Test**: Modify `.env` values and verify containers pick up changes on restart.

**Acceptance Scenarios**:

1. **Given** a valid `.env` file exists, **When** containers start, **Then** all environment variables are correctly injected into the containers
2. **Given** an invalid `DATABASE_URL`, **When** the backend container starts, **Then** it logs a clear error message about database connectivity

---

### User Story 3 - Build and Rebuild Workflow (Priority: P2)

A developer makes code changes and needs to rebuild containers efficiently.

**Why this priority**: Essential for development workflow but not blocking initial setup.

**Independent Test**: Modify a source file, run `docker-compose build`, verify only changed layers rebuild.

**Acceptance Scenarios**:

1. **Given** an existing built image, **When** only Python source code changes, **Then** rebuild completes in under 60 seconds due to layer caching
2. **Given** an existing built image, **When** only Next.js source code changes, **Then** rebuild completes in under 90 seconds due to layer caching

---

### Edge Cases

- What happens when the Neon PostgreSQL database is unreachable?
  - Backend should start but log connection errors; health check should fail
- What happens when OPENAI_API_KEY is invalid or missing?
  - Backend should start but AI agent features should return appropriate error responses
- What happens when frontend cannot reach backend?
  - Frontend should display user-friendly error messages; API calls should timeout gracefully

---

## Requirements

### Functional Requirements

- **FR-001**: System MUST provide a Dockerfile for the backend service that builds successfully
- **FR-002**: System MUST provide a Dockerfile for the frontend service that builds successfully
- **FR-003**: System MUST provide a `docker-compose.yml` that orchestrates both services
- **FR-004**: Backend container MUST expose port 8001 and accept HTTP requests
- **FR-005**: Frontend container MUST expose port 3000 and serve the Next.js application
- **FR-006**: Containers MUST accept environment variables for all configuration and secrets
- **FR-007**: Backend container MUST be able to connect to external Neon PostgreSQL database
- **FR-008**: Frontend container MUST be able to communicate with backend container
- **FR-009**: Docker Compose MUST support `docker-compose up` for single-command startup
- **FR-010**: Images MUST be buildable with `docker-compose build` without errors

### Key Entities

- **Docker Image**: Immutable artifact containing application code and dependencies
- **Container**: Running instance of a Docker image with injected configuration
- **Docker Compose Service**: Named configuration for a container within the compose file

---

## Validation & Success Criteria

### Measurable Outcomes

- **SC-001**: Both containers start successfully with `docker-compose up` within 120 seconds
- **SC-002**: Frontend container serves HTTP responses on port 3000
- **SC-003**: Backend container serves HTTP responses on port 8001 (including `/docs` endpoint)
- **SC-004**: Environment variables are correctly passed to both containers (verifiable via logs)
- **SC-005**: Backend can execute database queries against Neon PostgreSQL
- **SC-006**: Frontend can make API calls to backend and receive responses
- **SC-007**: Combined image size for both containers is under 2GB
- **SC-008**: Incremental rebuilds (source changes only) complete in under 90 seconds

### Validation Checklist

| Check | Command/Method | Expected Result |
|-------|----------------|-----------------|
| Images build | `docker-compose build` | Exit code 0 |
| Containers start | `docker-compose up -d` | Both services healthy |
| Backend health | `curl http://localhost:8001/docs` | HTTP 200 |
| Frontend health | `curl http://localhost:3000` | HTTP 200 |
| Env vars injected | `docker-compose exec backend env` | Variables present |
| DB connectivity | Backend logs | No connection errors |
| Inter-service comm | Frontend API call | Successful response |

---

## Handoff to Next Phase (Phase IV.B)

Upon successful completion of Phase IV.A, the following artifacts will be ready for Phase IV.B (Kubernetes Deployment):

### Deliverables for Phase IV.B

1. **Backend Dockerfile** (`backend/Dockerfile`)
2. **Frontend Dockerfile** (`frontend/Dockerfile`)
3. **Docker Compose file** (`docker-compose.yml`)
4. **Environment example files** (`backend/.env.example`, `frontend/.env.example`)
5. **Built and tested Docker images** (local registry or tagged)

### Preconditions for Phase IV.B

- All validation criteria (SC-001 through SC-008) must pass
- Docker images must be compatible with Minikube's Docker daemon
- No application source code modifications were required
- Documentation of any agent decisions or assumptions

### Kubernetes Preparation Notes

- Images will need to be built inside Minikube's Docker environment OR pushed to a registry
- ConfigMaps and Secrets will replace Docker Compose environment handling
- Service and Ingress resources will replace Docker Compose networking
- The kubectl-ai agent will handle K8s manifest generation based on these Docker artifacts

---

## Agent Execution Statement

**This specification will be implemented by the Docker AI Agent (Gordon).**

Gordon will:
1. Read this specification
2. Generate optimized Dockerfiles for both services
3. Create a Docker Compose configuration for local development
4. Build and validate images against the success criteria
5. Document any decisions or deviations from the specification

No manual Docker commands will be executed. All containerization work follows the agentic, spec-driven development workflow.

---

## Assumptions

1. **Docker Desktop** is installed and running on the development machine
2. **Neon PostgreSQL** database is accessible from the container network
3. **OpenAI API** is reachable for AI agent functionality
4. The existing **`.env` files** contain valid credentials for all services
5. The application **runs correctly** in its current non-containerized state
6. **No application code changes** are required to support containerization
