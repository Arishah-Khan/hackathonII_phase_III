# Implementation Plan: Docker Containerization (Phase IV.A)

**Branch**: `006-docker-containerization` | **Date**: 2026-02-05 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/006-docker-containerization/spec.md`

## Summary

Containerize the existing FastAPI backend and Next.js frontend applications using Docker, enabling single-command local development via Docker Compose. This phase creates Dockerfiles optimized for layer caching and a docker-compose.yml for multi-service orchestration. All work will be executed by the Docker AI Agent (Gordon) without modifying application source code.

## Technical Context

**Language/Version**: Python 3.11+ (backend), Node.js 20 (frontend), Docker 24+
**Primary Dependencies**: Docker, Docker Compose v2, uv (Python package manager), npm
**Storage**: N/A (Neon PostgreSQL is external SaaS - no local database container)
**Testing**: Manual validation via docker-compose commands and curl health checks
**Target Platform**: Docker Desktop (Windows/Mac), Minikube-compatible images
**Project Type**: Web application (frontend + backend)
**Performance Goals**: Container startup < 120 seconds, incremental rebuild < 90 seconds
**Constraints**: Combined image size < 2GB, no application code modifications allowed
**Scale/Scope**: 2 services (frontend, backend), local development only (no production hardening)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| Frontend must use Next.js with App Router | ✅ PASS | Existing frontend unchanged; containerized as-is |
| Backend must use Python FastAPI | ✅ PASS | Existing backend unchanged; containerized as-is |
| SQLModel ORM mandatory | ✅ PASS | No changes to data layer |
| Neon PostgreSQL only approved database | ✅ PASS | External DB; no containerization needed |
| Better Auth JWT authentication | ✅ PASS | Auth config via environment variables |
| API Contract Compliance | ✅ PASS | No API changes; containers expose same endpoints |
| No direct database queries outside SQLModel | ✅ PASS | No code changes |
| No hardcoding authentication secrets | ✅ PASS | Secrets via env_file directive |
| Spec-Driven Development | ✅ PASS | Full spec created before implementation |

**Gate Result**: PASS - All constitution principles satisfied. Proceeding to Phase 0.

## Project Structure

### Documentation (this feature)

```text
specs/006-docker-containerization/
├── spec.md              # Feature specification (complete)
├── plan.md              # This file
├── research.md          # Phase 0 output - Docker best practices research
├── data-model.md        # Phase 1 output - Docker artifact definitions
├── quickstart.md        # Phase 1 output - Developer quick start guide
├── contracts/           # Phase 1 output - Docker Compose schema
│   └── docker-compose.schema.md
└── tasks.md             # Phase 2 output (created by /sp.tasks)
```

### Source Code (repository root)

```text
# Web application structure (existing - NO MODIFICATIONS)
backend/
├── src/                 # FastAPI application code
├── ai_agents/           # OpenAI Agents SDK integration
├── mcp_server/          # MCP server implementation
├── pyproject.toml       # Python dependencies
├── .env                 # Environment variables (gitignored)
├── .env.example         # NEW: Template for required env vars
└── Dockerfile           # NEW: Backend container definition

frontend/
├── app/                 # Next.js app router
├── components/          # React components
├── package.json         # Node.js dependencies
├── .env                 # Environment variables (gitignored)
├── .env.example         # NEW: Template for required env vars
└── Dockerfile           # NEW: Frontend container definition

# Root level (NEW files)
docker-compose.yml       # Multi-service orchestration
.dockerignore            # Build context exclusions (if needed)
```

**Structure Decision**: Using existing web application structure. Only adding Docker-specific files (Dockerfiles, docker-compose.yml, .env.example templates). No modifications to existing source code directories.

## Complexity Tracking

> No violations to justify - this feature adds only Docker configuration files without modifying existing application architecture or code.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| N/A | N/A | N/A |

---

## Phase 0: Research Summary

### R-001: Python/FastAPI Containerization Best Practices

**Decision**: Use `python:3.11-slim` base image with multi-stage build consideration

**Rationale**:
- Slim variant reduces image size by ~900MB vs full image
- Python 3.11 matches project's pyproject.toml requirement
- Multi-stage builds can separate dependency installation from runtime

**Alternatives Considered**:
- `python:3.11-alpine`: Rejected due to potential issues with psycopg2-binary requiring glibc
- `python:3.11`: Rejected due to unnecessary image bloat (~1GB larger)

### R-002: Next.js Containerization Best Practices

**Decision**: Use `node:20-alpine` base image with multi-stage build for production

**Rationale**:
- Alpine variant minimizes image size
- Node 20 LTS provides stability and security updates
- Multi-stage build separates build dependencies from runtime

**Alternatives Considered**:
- `node:20-slim`: Viable but Alpine is smaller
- Single-stage build: Rejected as it includes dev dependencies in final image

### R-003: Docker Compose v2 Configuration Patterns

**Decision**: Use Docker Compose v2 syntax with `env_file` directive

**Rationale**:
- Compose v2 is current standard (v1 deprecated)
- `env_file` keeps secrets out of compose file
- Named networks enable service discovery

**Alternatives Considered**:
- Inline `environment` block: Rejected as it risks secret leakage
- External secrets management: Out of scope for local development

### R-004: Layer Caching Optimization

**Decision**: Copy dependency files first, then source code

**Rationale**:
- Dependency files change less frequently than source
- Caching dependencies layer speeds up rebuilds
- Standard Docker best practice

**Pattern**:
```dockerfile
# Backend pattern
COPY pyproject.toml ./
RUN pip install ...
COPY src/ ./src/

# Frontend pattern
COPY package*.json ./
RUN npm ci
COPY . .
```

### R-005: uv Package Manager in Docker

**Decision**: Use pip for Docker builds, not uv

**Rationale**:
- uv requires additional installation step in container
- pip is pre-installed in Python images
- uv's speed benefits less relevant in cached Docker builds

**Alternatives Considered**:
- Install uv in container: Adds complexity without significant benefit for builds

---

## Phase 1: Design Artifacts

### Artifact Overview

| Artifact | Purpose | Location |
|----------|---------|----------|
| data-model.md | Docker artifact definitions | specs/006-docker-containerization/ |
| docker-compose.schema.md | Service configuration contract | specs/006-docker-containerization/contracts/ |
| quickstart.md | Developer guide | specs/006-docker-containerization/ |

### Generated Files (Implementation Phase)

| File | Location | Purpose |
|------|----------|---------|
| Dockerfile | backend/ | Backend container definition |
| Dockerfile | frontend/ | Frontend container definition |
| docker-compose.yml | root | Multi-service orchestration |
| .env.example | backend/ | Backend environment template |
| .env.example | frontend/ | Frontend environment template |
| .dockerignore | backend/ | Build context exclusions |
| .dockerignore | frontend/ | Build context exclusions |

---

## Implementation Tasks (High-Level)

These will be detailed in `/sp.tasks`:

1. **Create Backend Dockerfile** - Multi-stage build with layer caching
2. **Create Frontend Dockerfile** - Multi-stage build with Next.js optimization
3. **Create docker-compose.yml** - Service definitions and networking
4. **Create .env.example files** - Environment variable templates
5. **Create .dockerignore files** - Exclude unnecessary files from build context
6. **Validate Build** - Run docker-compose build
7. **Validate Startup** - Run docker-compose up and verify health
8. **Validate Inter-Service Communication** - Test frontend→backend connectivity

---

## Agent Assignment

**Primary Agent**: Docker AI Agent (Gordon)

Gordon will execute all tasks following this plan. Gordon's constraints:
- No application source code modifications
- Follow Docker best practices
- Target Docker Desktop + Minikube compatibility
- Document all decisions

---

## Post-Design Constitution Re-Check

| Principle | Status | Notes |
|-----------|--------|-------|
| No direct database queries outside SQLModel | ✅ PASS | No code changes |
| No hardcoding authentication secrets | ✅ PASS | Using env_file |
| Spec-Driven Development | ✅ PASS | Plan complete before implementation |

**Final Gate Result**: PASS - Ready for task generation via `/sp.tasks`
