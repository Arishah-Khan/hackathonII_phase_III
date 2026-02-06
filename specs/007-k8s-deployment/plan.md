# Implementation Plan: Kubernetes Deployment (Phase IV.B)

**Branch**: `007-k8s-deployment` | **Date**: 2026-02-05 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/007-k8s-deployment/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Deploy the existing Todo AI Chatbot application to a local Minikube cluster using Helm charts. Phase IV.A (Docker containerization) is complete with production-ready Docker images (`hackathon-backend:latest`, `hackathon-frontend:latest`). This phase defines Helm chart structure, Kubernetes resource specifications, and agent-driven deployment workflow. Implementation will be executed by `kubectl-ai` (Helm chart generation and deployment) and `k8s-ops-optimizer` (cluster health and optimization) agents.

## Technical Context

**Language/Version**: N/A (Infrastructure as Code - YAML/Helm templates)
**Primary Dependencies**: Kubernetes (Minikube), Helm 3, kubectl, Docker 24+
**Storage**: N/A (Neon PostgreSQL is external SaaS - no local database container)
**Testing**: kubectl get/describe, helm test, curl health checks
**Target Platform**: Local Minikube cluster (Kubernetes)
**Project Type**: Infrastructure/Helm charts
**Performance Goals**: Pods ready within 120 seconds, HTTP 200 from health endpoints
**Constraints**: Single Minikube cluster, manual scaling only, NodePort for external access
**Scale/Scope**: 2 services (frontend, backend), 1 replica each, single namespace

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Requirement | Status | Notes |
|-----------|-------------|--------|-------|
| Tech Stack | Next.js, FastAPI, SQLModel, Neon PostgreSQL, Better Auth | ✅ PASS | Existing application unchanged; K8s deployment only |
| Authentication | JWT-based authentication mandatory | ✅ PASS | Secrets injected via K8s Secrets (BETTER_AUTH_SECRET, JWT_SECRET_KEY) |
| API Contract | 6 defined endpoints immutable | ✅ PASS | No API changes; deployment infrastructure only |
| Data Isolation | User task isolation enforced | ✅ PASS | Application behavior unchanged |
| Security | No hardcoded secrets | ✅ PASS | Secrets via ConfigMaps/Secrets; .env never committed |

**Gate Status**: ✅ PASS - No constitutional violations. Proceeding to Phase 0.

## Project Structure

### Documentation (this feature)

```text
specs/007-k8s-deployment/
├── spec.md              # Feature specification (complete)
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
│   ├── helm-backend-values.yaml    # Backend Helm values contract
│   └── helm-frontend-values.yaml   # Frontend Helm values contract
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
helm/
├── todoai-backend/
│   ├── Chart.yaml              # Chart metadata
│   ├── values.yaml             # Default configuration values
│   └── templates/
│       ├── deployment.yaml     # Backend Deployment
│       ├── service.yaml        # Backend Service (ClusterIP)
│       ├── configmap.yaml      # Non-sensitive configuration
│       ├── secret.yaml         # Sensitive configuration (template only)
│       └── _helpers.tpl        # Template helpers
│
├── todoai-frontend/
│   ├── Chart.yaml              # Chart metadata
│   ├── values.yaml             # Default configuration values
│   └── templates/
│       ├── deployment.yaml     # Frontend Deployment
│       ├── service.yaml        # Frontend Service (NodePort)
│       ├── configmap.yaml      # Non-sensitive configuration
│       ├── secret.yaml         # Sensitive configuration (template only)
│       └── _helpers.tpl        # Template helpers
│
└── values-override.yaml        # Environment-specific overrides (gitignored)

backend/                        # Existing - unchanged
├── Dockerfile                  # From Phase IV.A
├── src/
├── ai_agents/
└── mcp_server/

frontend/                       # Existing - unchanged
├── Dockerfile                  # From Phase IV.A
├── app/
└── components/
```

**Structure Decision**: Helm charts in `helm/` directory at repository root. Two independent charts (`todoai-backend`, `todoai-frontend`) for modular deployment. Existing backend/frontend directories unchanged.

## Complexity Tracking

> **No violations to justify** - Phase IV.B adds infrastructure only, no application code changes.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| N/A | N/A | N/A |

---

## Phase 0: Research

### Research Questions

Based on Technical Context analysis, the following items require research:

1. **Helm 3 Best Practices for Minikube** - Chart structure, values.yaml patterns
2. **Docker Image Loading in Minikube** - Methods to make local images available
3. **Kubernetes Secret Management** - Pattern for injecting secrets without committing values
4. **Liveness/Readiness Probe Design** - FastAPI and Next.js specific considerations
5. **Minikube NodePort Configuration** - Accessing services externally

### Research Dispatch

Research has been consolidated in `research.md`. Key findings:

- **Helm Chart Structure**: Standard v2 API with `Chart.yaml`, `values.yaml`, `templates/`
- **Image Loading**: Use `minikube image load <image>` or `eval $(minikube docker-env)`
- **Secrets**: `kubectl create secret generic` with `--from-literal` or `--from-env-file`
- **Probes**: HTTP GET to `/docs` (backend), `/` (frontend) with appropriate delays
- **NodePort**: Fixed port 30080 for consistent access via `minikube service`

**Output**: [research.md](./research.md)

---

## Phase 1: Design & Contracts

### Data Model (Kubernetes Resources)

Extracted entities from spec → documented in `data-model.md`:

| Resource Type | Name | Purpose |
|---------------|------|---------|
| Namespace | `todoai` | Resource isolation |
| Deployment | `backend` | Backend pod management |
| Deployment | `frontend` | Frontend pod management |
| Service | `backend-svc` | ClusterIP for internal access |
| Service | `frontend-svc` | NodePort for external access |
| ConfigMap | `backend-config` | Non-sensitive backend env vars |
| ConfigMap | `frontend-config` | Non-sensitive frontend env vars |
| Secret | `backend-secrets` | Sensitive backend credentials |
| Secret | `frontend-secrets` | Sensitive frontend credentials |

**Output**: [data-model.md](./data-model.md)

### API Contracts (Helm Values)

Helm values.yaml files serve as the contract for configurable deployment parameters:

**Backend Values Contract** (`contracts/helm-backend-values.yaml`):
- `replicaCount`: 1
- `image.repository`: hackathon-backend
- `image.tag`: latest
- `image.pullPolicy`: IfNotPresent
- `service.type`: ClusterIP
- `service.port`: 8001
- `resources.requests`: 100m CPU, 256Mi memory
- `resources.limits`: 500m CPU, 512Mi memory
- `probes.liveness.path`: /docs
- `probes.readiness.path`: /docs

**Frontend Values Contract** (`contracts/helm-frontend-values.yaml`):
- `replicaCount`: 1
- `image.repository`: hackathon-frontend
- `image.tag`: latest
- `image.pullPolicy`: IfNotPresent
- `service.type`: NodePort
- `service.port`: 3000
- `service.nodePort`: 30080
- `resources.requests`: 100m CPU, 256Mi memory
- `resources.limits`: 500m CPU, 512Mi memory
- `probes.liveness.path`: /
- `probes.readiness.path`: /

**Output**: [contracts/](./contracts/)

### Quickstart

Deployment quickstart guide for kubectl-ai agent:

1. Verify Minikube cluster health
2. Create namespace `todoai`
3. Load Docker images into Minikube
4. Create Kubernetes secrets
5. Install backend Helm chart
6. Install frontend Helm chart
7. Verify pod and service status
8. Access frontend via NodePort

**Output**: [quickstart.md](./quickstart.md)

---

## Agent Responsibilities Summary

### kubectl-ai Agent

| Responsibility | Artifacts |
|----------------|-----------|
| Generate Helm charts | `helm/todoai-backend/`, `helm/todoai-frontend/` |
| Create namespace | `kubectl create namespace todoai` |
| Deploy backend | `helm install todoai-backend` |
| Deploy frontend | `helm install todoai-frontend` |
| Verify deployment | `kubectl get pods/svc -n todoai` |

### k8s-ops-optimizer Agent

| Responsibility | Timing |
|----------------|--------|
| Pre-deployment cluster health | Before helm install |
| Post-deployment validation | After all pods Running |
| Optimization recommendations | After validation complete |

---

## Constitution Re-Check (Post Phase 1)

| Principle | Requirement | Status |
|-----------|-------------|--------|
| Tech Stack | Next.js, FastAPI, SQLModel, Neon PostgreSQL, Better Auth | ✅ PASS |
| Authentication | JWT-based authentication mandatory | ✅ PASS |
| API Contract | 6 defined endpoints immutable | ✅ PASS |
| Data Isolation | User task isolation enforced | ✅ PASS |
| Security | No hardcoded secrets | ✅ PASS |

**Gate Status**: ✅ PASS - Ready for Phase 2 task generation.

---

## Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Docker images not available in Minikube | High | Use `minikube image load` with `imagePullPolicy: IfNotPresent` |
| Secret misconfiguration | High | Document secret creation; validate before deployment |
| Resource constraints | Medium | Conservative requests (100m CPU, 256Mi memory) |
| Network connectivity to external services | High | Test from debug pod; verify egress allowed |

---

## Next Steps

1. Run `/sp.tasks` to generate implementation tasks
2. Execute tasks via `kubectl-ai` agent for Helm chart creation
3. Execute cluster validation via `k8s-ops-optimizer` agent
4. Verify success criteria (SC-001 through SC-008) from spec

---

*Plan generated by `/sp.plan` command on 2026-02-05*
