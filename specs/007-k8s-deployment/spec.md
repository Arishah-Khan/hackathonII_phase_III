# Feature Specification: Kubernetes Deployment (Phase IV.B)

**Feature Branch**: `007-k8s-deployment`
**Created**: 2026-02-05
**Status**: Draft
**Phase**: IV.B (follows Phase IV.A - Containerization)
**Input**: Kubernetes deployment specification for Todo AI Chatbot on Minikube using SpecKit Plus, kubectl-ai, and Helm

---

## Overview

This specification defines the Kubernetes deployment strategy for the existing Todo AI Chatbot application on a local Minikube cluster using Helm charts. Phase IV.A (Docker Containerization) is complete, providing production-ready Docker images for both frontend and backend services. This phase focuses exclusively on designing the Kubernetes deployment architecture using an agent-driven approach.

**Key Principle**: This is a specification-only phase. All implementation will be performed by the `kubectl-ai` agent (Kubernetes deployment) and `k8s-ops-optimizer` agent (cluster health and optimization) in subsequent phases, following the spec-driven development methodology.

---

## Scope

### In Scope

- **Helm Chart Design**: Define chart structure for frontend and backend services
- **Kubernetes Resource Definitions**: Specify Deployments, Services, ConfigMaps, and Secrets (conceptually)
- **Namespace Strategy**: Define namespace organization for the application
- **Service Networking Model**: Specify how services communicate within the cluster
- **External Access Model**: Define how users access the frontend (NodePort for Minikube)
- **Configuration Injection**: Specify environment variable and secret injection patterns
- **Health Check Design**: Define liveness and readiness probe strategies
- **Replica and Scaling Strategy**: Specify initial replica counts and scaling considerations
- **Agent Responsibilities**: Explicitly define kubectl-ai and k8s-ops-optimizer agent roles

### Out of Scope (Non-Goals)

1. **No Helm YAML Implementation**: This phase defines requirements only; Helm templates are Phase IV.C
2. **No kubectl Commands**: All commands will be executed by agents in implementation phase
3. **No Actual Deployment**: No resources are deployed to Minikube in this phase
4. **No Docker Work**: Containerization is complete (Phase IV.A)
5. **No Application Code Changes**: The application remains unchanged
6. **No Ingress Controller Setup**: Minikube NodePort is sufficient for local development
7. **No Horizontal Pod Autoscaler (HPA)**: Manual scaling is sufficient for hackathon scope
8. **No Persistent Volume Claims**: Application is stateless; database is external (Neon PostgreSQL)
9. **No CI/CD Pipeline**: Automated deployments are out of scope
10. **No Multi-Cluster or Production Deployment**: Target is single Minikube cluster

---

## Assumptions

### Environment Assumptions

1. **Minikube is installed and running** on the development machine
2. **Docker images exist** from Phase IV.A (`hackathon-backend:latest`, `hackathon-frontend:latest`)
3. **Minikube can access Docker images** (either via `minikube image load` or building in Minikube's Docker daemon)
4. **Neon PostgreSQL** is accessible from within Minikube pods (external network access)
5. **OpenAI API** is accessible from within Minikube pods
6. **kubectl** is configured to communicate with the Minikube cluster
7. **Helm 3** is installed on the development machine

### Application Assumptions

| Component | Image | Port | Type |
| --------- | ----- | ---- | ---- |
| Backend | `hackathon-backend:latest` | 8001 | Stateless API |
| Frontend | `hackathon-frontend:latest` | 3000 | Stateless Web UI |
| MCP Server | Embedded in backend | N/A | Internal subprocess |
| Database | Neon PostgreSQL (external) | N/A | SaaS |

### Agent Availability

- **kubectl-ai**: Available for Helm chart generation and Kubernetes resource creation
- **k8s-ops-optimizer**: Available for cluster health analysis and optimization recommendations

---

## High-Level Kubernetes Architecture

### Architecture Diagram (Conceptual)

```
┌─────────────────────────────────────────────────────────────────┐
│                        Minikube Cluster                          │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                 Namespace: todoai                        │    │
│  │                                                          │    │
│  │  ┌──────────────────┐       ┌──────────────────┐        │    │
│  │  │   frontend       │       │   backend        │        │    │
│  │  │   Deployment     │       │   Deployment     │        │    │
│  │  │   (replicas: 1)  │       │   (replicas: 1)  │        │    │
│  │  │                  │       │                  │        │    │
│  │  │  ┌────────────┐  │       │  ┌────────────┐  │        │    │
│  │  │  │ Pod        │  │       │  │ Pod        │  │        │    │
│  │  │  │ Port: 3000 │  │       │  │ Port: 8001 │  │        │    │
│  │  │  └────────────┘  │       │  └────────────┘  │        │    │
│  │  └──────────────────┘       └──────────────────┘        │    │
│  │           │                          │                   │    │
│  │           ▼                          ▼                   │    │
│  │  ┌──────────────────┐       ┌──────────────────┐        │    │
│  │  │ frontend-svc     │       │ backend-svc      │        │    │
│  │  │ (NodePort)       │◄──────│ (ClusterIP)      │        │    │
│  │  │ Port: 30080      │       │ Port: 8001       │        │    │
│  │  └──────────────────┘       └──────────────────┘        │    │
│  │                                      │                   │    │
│  │  ┌──────────────────┐                │                   │    │
│  │  │ ConfigMap        │                │                   │    │
│  │  │ (app-config)     │                │                   │    │
│  │  └──────────────────┘                │                   │    │
│  │                                      │                   │    │
│  │  ┌──────────────────┐                │                   │    │
│  │  │ Secret           │                │                   │    │
│  │  │ (app-secrets)    │                │                   │    │
│  │  └──────────────────┘                │                   │    │
│  │                                      │                   │    │
│  └──────────────────────────────────────│───────────────────┘    │
│                                         │                        │
└─────────────────────────────────────────│────────────────────────┘
                                          │
                                          ▼
                           ┌──────────────────────────┐
                           │  Neon PostgreSQL (SaaS)  │
                           │  (External to Cluster)   │
                           └──────────────────────────┘
```

### Communication Flow

1. **User → Frontend**: User accesses frontend via Minikube NodePort (`minikube service frontend-svc`)
2. **Frontend → Backend**: Frontend calls backend API via ClusterIP service (`http://backend-svc:8001`)
3. **Backend → Neon PostgreSQL**: Backend connects to external database via `DATABASE_URL`
4. **Backend → OpenAI API**: Backend makes external API calls for AI agent functionality

---

## Helm Chart Design

### Chart Structure

The deployment will consist of two independent Helm charts for modularity and independent deployment:

```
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
```

### Chart Metadata Design

**todoai-backend/Chart.yaml**:

| Field | Value |
| ----- | ----- |
| apiVersion | v2 |
| name | todoai-backend |
| description | FastAPI backend with OpenAI Agents SDK and MCP Server |
| version | 0.1.0 |
| appVersion | 1.0.0 |

**todoai-frontend/Chart.yaml**:

| Field | Value |
| ----- | ----- |
| apiVersion | v2 |
| name | todoai-frontend |
| description | Next.js frontend for Todo AI Chatbot |
| version | 0.1.0 |
| appVersion | 1.0.0 |

### Values.yaml Design

**Backend values.yaml structure**:

| Key | Description | Default |
| --- | ----------- | ------- |
| `replicaCount` | Number of pod replicas | 1 |
| `image.repository` | Docker image name | hackathon-backend |
| `image.tag` | Docker image tag | latest |
| `image.pullPolicy` | Image pull policy | IfNotPresent |
| `service.type` | Kubernetes service type | ClusterIP |
| `service.port` | Service port | 8001 |
| `resources.requests.cpu` | CPU request | 100m |
| `resources.requests.memory` | Memory request | 256Mi |
| `resources.limits.cpu` | CPU limit | 500m |
| `resources.limits.memory` | Memory limit | 512Mi |
| `env.ENVIRONMENT` | Runtime environment | development |
| `env.CORS_ORIGINS` | Allowed CORS origins | * |
| `livenessProbe.path` | Liveness probe endpoint | /docs |
| `readinessProbe.path` | Readiness probe endpoint | /docs |

**Frontend values.yaml structure**:

| Key | Description | Default |
| --- | ----------- | ------- |
| `replicaCount` | Number of pod replicas | 1 |
| `image.repository` | Docker image name | hackathon-frontend |
| `image.tag` | Docker image tag | latest |
| `image.pullPolicy` | Image pull policy | IfNotPresent |
| `service.type` | Kubernetes service type | NodePort |
| `service.port` | Service port | 3000 |
| `service.nodePort` | External NodePort | 30080 |
| `resources.requests.cpu` | CPU request | 100m |
| `resources.requests.memory` | Memory request | 256Mi |
| `resources.limits.cpu` | CPU limit | 500m |
| `resources.limits.memory` | Memory limit | 512Mi |
| `env.NEXT_PUBLIC_API_URL` | Backend API URL | http://backend-svc:8001 |
| `livenessProbe.path` | Liveness probe endpoint | / |
| `readinessProbe.path` | Readiness probe endpoint | / |

---

## Service & Networking Model

### Namespace Strategy

**Namespace**: `todoai`

All application resources will be deployed to a dedicated namespace for:
- Resource isolation from other Minikube workloads
- Simplified resource management and cleanup
- Clear ownership boundaries
- Namespace-scoped RBAC (if needed in future)

### Service Definitions

**Backend Service (ClusterIP)**:

| Attribute | Value | Rationale |
| --------- | ----- | --------- |
| Name | `backend-svc` | Clear identification |
| Type | ClusterIP | Internal-only access |
| Port | 8001 | Matches container port |
| Target Port | 8001 | Direct mapping |
| Selector | `app: backend` | Label-based selection |

**Frontend Service (NodePort)**:

| Attribute | Value | Rationale |
| --------- | ----- | --------- |
| Name | `frontend-svc` | Clear identification |
| Type | NodePort | External access for Minikube |
| Port | 3000 | Internal service port |
| Target Port | 3000 | Direct mapping |
| NodePort | 30080 | Fixed port for consistent access |
| Selector | `app: frontend` | Label-based selection |

### MCP Server Exposure

The MCP Server runs as an internal subprocess within the backend container. It does not require separate Kubernetes service exposure because:

1. It is tightly coupled to the backend process
2. No external clients need direct MCP access
3. The AI agents communicate internally via in-process calls

If future requirements need MCP exposed separately, a sidecar container pattern would be considered.

### DNS Resolution

Within the `todoai` namespace:
- Frontend pods resolve backend via `backend-svc` or `backend-svc.todoai.svc.cluster.local`
- This is configured via `NEXT_PUBLIC_API_URL` environment variable

---

## Configuration & Secrets

### Environment Variable Strategy

**ConfigMap (Non-Sensitive)**:

| Service | Variable | Purpose |
| ------- | -------- | ------- |
| Backend | `ENVIRONMENT` | Runtime mode (development) |
| Backend | `CORS_ORIGINS` | Allowed CORS origins |
| Frontend | `NEXT_PUBLIC_API_URL` | Backend service URL |
| Frontend | `NEXTAUTH_URL` | Auth callback URL |

**Secret (Sensitive)**:

| Service | Variable | Purpose |
| ------- | -------- | ------- |
| Backend | `DATABASE_URL` | Neon PostgreSQL connection string |
| Backend | `OPENAI_API_KEY` | OpenAI API authentication |
| Backend | `JWT_SECRET_KEY` | JWT token signing |
| Frontend | `BETTER_AUTH_SECRET` | Better Auth secret |
| Frontend | `DATABASE_URL` | Database for Better Auth |

### Secret Injection Pattern

Secrets will be:
1. Created manually or via `kubectl create secret` before deployment
2. Referenced in Helm templates via `secretKeyRef`
3. Never stored in version control
4. Documented in a `secrets.example.yaml` template

### Configuration Injection in Pods

```yaml
# Conceptual - actual YAML generated by kubectl-ai
envFrom:
  - configMapRef:
      name: backend-config
  - secretRef:
      name: backend-secrets
```

---

## Health Checks (Conceptual)

### Backend Health Probes

**Liveness Probe**:
- **Purpose**: Detect if the backend process is alive and responsive
- **Endpoint**: `GET /docs` (FastAPI Swagger)
- **Initial Delay**: 30 seconds
- **Period**: 10 seconds
- **Failure Threshold**: 3

**Readiness Probe**:
- **Purpose**: Detect if backend is ready to serve traffic
- **Endpoint**: `GET /docs`
- **Initial Delay**: 10 seconds
- **Period**: 5 seconds
- **Failure Threshold**: 3

### Frontend Health Probes

**Liveness Probe**:
- **Purpose**: Detect if the frontend process is alive
- **Endpoint**: `GET /`
- **Initial Delay**: 30 seconds
- **Period**: 10 seconds
- **Failure Threshold**: 3

**Readiness Probe**:
- **Purpose**: Detect if frontend is ready to serve traffic
- **Endpoint**: `GET /`
- **Initial Delay**: 10 seconds
- **Period**: 5 seconds
- **Failure Threshold**: 3

---

## Replica and Scaling Strategy

### Initial Configuration

| Service | Replicas | Rationale |
| ------- | -------- | --------- |
| Backend | 1 | Sufficient for local development/demo |
| Frontend | 1 | Sufficient for local development/demo |

### Manual Scaling

For the hackathon demonstration, manual scaling via `kubectl scale` or Helm values override is sufficient:

```bash
# Example command (to be executed by kubectl-ai agent)
helm upgrade todoai-backend ./helm/todoai-backend --set replicaCount=2
```

### Future Scaling Considerations (Out of Scope)

- Horizontal Pod Autoscaler (HPA) based on CPU/memory
- Custom metrics-based scaling
- KEDA for event-driven scaling

---

## Agent Responsibilities

### kubectl-ai Agent (Kubernetes Deployment Agent)

**Primary Role**: Generate and apply Kubernetes/Helm resources

**Responsibilities**:

1. **Helm Chart Generation**
   - Create Chart.yaml files for both services
   - Generate values.yaml with configurable defaults
   - Create Deployment templates with proper selectors, probes, and resource limits
   - Create Service templates with correct types and ports
   - Create ConfigMap and Secret templates

2. **Resource Definition**
   - Define Deployment specs with proper pod templates
   - Configure liveness and readiness probes
   - Set resource requests and limits
   - Configure environment variable injection

3. **Deployment Execution**
   - Create namespace if not exists
   - Install/upgrade Helm releases
   - Verify pod status and service endpoints

4. **Rollout Management**
   - Monitor deployment rollout status
   - Execute rollback if deployment fails
   - Verify service accessibility post-deployment

**Tools Used**: kubectl, helm, kubectl-ai

### k8s-ops-optimizer Agent (Cluster Health & Optimization)

**Primary Role**: Cluster health analysis and optimization recommendations

**Responsibilities**:

1. **Cluster Health Validation**
   - Verify Minikube cluster is healthy before deployment
   - Check node resource availability
   - Validate DNS and networking functionality

2. **Post-Deployment Validation**
   - Verify all pods are Running and Ready
   - Check service endpoints are responding
   - Validate inter-service communication

3. **Misconfiguration Detection**
   - Identify resource constraint issues
   - Detect networking misconfigurations
   - Flag security concerns (if any)

4. **Optimization Recommendations**
   - Suggest resource request/limit adjustments based on actual usage
   - Recommend scaling strategies
   - Identify cost/performance optimization opportunities

**Tools Used**: kubectl, k8s-ops-optimizer (kagent)

### Agent Workflow

```
┌─────────────────────────────────────────────────────────────────┐
│                     Deployment Workflow                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  1. Pre-Deployment                                               │
│     ├── k8s-ops-optimizer: Validate cluster health              │
│     └── kubectl-ai: Generate Helm charts from spec              │
│                                                                  │
│  2. Deployment                                                   │
│     ├── kubectl-ai: Create namespace                            │
│     ├── kubectl-ai: Create secrets (manual values)              │
│     ├── kubectl-ai: helm install backend                        │
│     └── kubectl-ai: helm install frontend                       │
│                                                                  │
│  3. Post-Deployment                                              │
│     ├── kubectl-ai: Verify pod status                           │
│     ├── kubectl-ai: Test service endpoints                      │
│     └── k8s-ops-optimizer: Full health analysis                 │
│                                                                  │
│  4. Optimization (Optional)                                      │
│     └── k8s-ops-optimizer: Provide recommendations              │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## User Scenarios & Testing

### User Story 1 - Helm Chart Deployment (Priority: P1)

A developer uses the kubectl-ai agent to deploy the application to Minikube using Helm charts.

**Why this priority**: This is the core functionality. Without successful Helm deployment, the phase has no value.

**Independent Test**: Run `helm install` for both charts and verify pods are running.

**Acceptance Scenarios**:

1. **Given** Minikube is running and Helm charts exist, **When** kubectl-ai executes `helm install todoai-backend`, **Then** backend pods reach Running state within 120 seconds
2. **Given** backend is deployed, **When** kubectl-ai executes `helm install todoai-frontend`, **Then** frontend pods reach Running state within 120 seconds
3. **Given** both services are deployed, **When** user accesses frontend via NodePort, **Then** the UI loads successfully

---

### User Story 2 - Service Communication (Priority: P1)

The frontend service can communicate with the backend service via Kubernetes DNS.

**Why this priority**: Inter-service communication is essential for application functionality.

**Independent Test**: Make API call from frontend pod to backend service and verify response.

**Acceptance Scenarios**:

1. **Given** both services are deployed, **When** frontend makes request to `http://backend-svc:8001/docs`, **Then** it receives HTTP 200 response
2. **Given** services are deployed, **When** user performs AI chat action in frontend, **Then** the request reaches backend and returns valid response

---

### User Story 3 - Configuration Management (Priority: P1)

Sensitive configuration is properly injected into pods via Kubernetes Secrets.

**Why this priority**: Without proper secret injection, the application cannot connect to external services.

**Independent Test**: Verify environment variables are present in running pods.

**Acceptance Scenarios**:

1. **Given** Kubernetes Secrets are created, **When** pods start, **Then** `DATABASE_URL` and `OPENAI_API_KEY` are available as environment variables
2. **Given** a secret value is updated, **When** pods are restarted, **Then** they receive the new value

---

### User Story 4 - Health Monitoring (Priority: P2)

The k8s-ops-optimizer agent validates deployment health.

**Why this priority**: Health monitoring ensures reliability but is not blocking for initial deployment.

**Independent Test**: Run k8s-ops-optimizer health check and verify report.

**Acceptance Scenarios**:

1. **Given** services are deployed, **When** k8s-ops-optimizer runs health check, **Then** it reports all pods as healthy
2. **Given** a pod fails, **When** k8s-ops-optimizer runs analysis, **Then** it identifies the failure reason

---

### Edge Cases

- What happens when backend pod fails to start due to missing secrets?
  - Pod enters CrashLoopBackOff; k8s-ops-optimizer identifies missing secret reference
- What happens when frontend cannot resolve backend DNS?
  - Frontend API calls fail; logs show DNS resolution error; k8s-ops-optimizer flags networking issue
- What happens when Neon PostgreSQL is unreachable from cluster?
  - Backend health checks fail; readiness probe prevents traffic routing
- What happens when NodePort is already in use?
  - Service creation fails; kubectl-ai reports port conflict; user selects alternative port

---

## Requirements

### Functional Requirements

- **FR-001**: System MUST deploy backend to Kubernetes using Helm chart
- **FR-002**: System MUST deploy frontend to Kubernetes using Helm chart
- **FR-003**: Backend service MUST be accessible within cluster via ClusterIP
- **FR-004**: Frontend service MUST be accessible externally via NodePort
- **FR-005**: Environment variables MUST be injected from ConfigMaps and Secrets
- **FR-006**: Pods MUST have liveness and readiness probes configured
- **FR-007**: kubectl-ai MUST generate all Helm templates from this specification
- **FR-008**: k8s-ops-optimizer MUST validate deployment health post-installation
- **FR-009**: All resources MUST be deployed to a dedicated namespace (`todoai`)
- **FR-010**: Frontend MUST resolve backend via Kubernetes DNS (`backend-svc`)

### Key Entities

- **Helm Chart**: Package containing Kubernetes resource templates and default values
- **Deployment**: Kubernetes workload resource managing pod replicas
- **Service**: Kubernetes networking resource providing stable endpoint
- **ConfigMap**: Kubernetes resource for non-sensitive configuration
- **Secret**: Kubernetes resource for sensitive configuration
- **Namespace**: Kubernetes resource for logical isolation

---

## Success Criteria

### Measurable Outcomes

- **SC-001**: Helm charts install without errors (`helm install` returns success)
- **SC-002**: All pods reach Running and Ready state within 120 seconds
- **SC-003**: Frontend is accessible via `minikube service frontend-svc` and returns HTTP 200
- **SC-004**: Backend `/docs` endpoint is reachable from within cluster and returns HTTP 200
- **SC-005**: Frontend can successfully call backend API (end-to-end test)
- **SC-006**: k8s-ops-optimizer reports no critical issues after deployment
- **SC-007**: Secrets are properly injected (verified via `kubectl exec ... env`)
- **SC-008**: Deployment rollout completes without manual intervention

### Validation Checklist

| Check | Method | Expected Result |
| ----- | ------ | --------------- |
| Namespace exists | `kubectl get ns todoai` | Namespace found |
| Backend Helm installed | `helm list -n todoai` | Release present |
| Frontend Helm installed | `helm list -n todoai` | Release present |
| Backend pods running | `kubectl get pods -n todoai -l app=backend` | 1/1 Running |
| Frontend pods running | `kubectl get pods -n todoai -l app=frontend` | 1/1 Running |
| Backend service exists | `kubectl get svc backend-svc -n todoai` | ClusterIP service |
| Frontend service exists | `kubectl get svc frontend-svc -n todoai` | NodePort service |
| Frontend accessible | `minikube service frontend-svc -n todoai --url` | Returns URL |
| Backend health | `kubectl exec -n todoai ... -- curl backend-svc:8001/docs` | HTTP 200 |
| k8s-ops-optimizer report | Run agent health analysis | No critical issues |

---

## Risks & Mitigations

### Risk 1: Docker Image Not Available in Minikube

**Risk**: Minikube cannot pull locally built Docker images.

**Impact**: High - Pods will fail to start with ImagePullBackOff.

**Mitigation**:
- Use `minikube image load hackathon-backend:latest` to load images into Minikube
- Alternative: Build images inside Minikube's Docker daemon with `eval $(minikube docker-env)`
- Set `imagePullPolicy: IfNotPresent` or `Never` in Helm values

### Risk 2: Secret Misconfiguration

**Risk**: Secrets not created or incorrectly formatted.

**Impact**: High - Backend cannot connect to database or OpenAI API.

**Mitigation**:
- Provide clear documentation for secret creation commands
- kubectl-ai validates secret existence before deployment
- k8s-ops-optimizer checks for missing secret references

### Risk 3: Resource Constraints in Minikube

**Risk**: Minikube has insufficient resources for both services.

**Impact**: Medium - Pods may be evicted or fail to schedule.

**Mitigation**:
- Set conservative resource requests (100m CPU, 256Mi memory)
- k8s-ops-optimizer checks node capacity before deployment
- Recommend `minikube start --cpus=4 --memory=4096`

### Risk 4: Network Connectivity to External Services

**Risk**: Pods cannot reach Neon PostgreSQL or OpenAI API.

**Impact**: High - Backend functionality impaired.

**Mitigation**:
- Verify Minikube network configuration allows external egress
- Test connectivity from a debug pod before deployment
- k8s-ops-optimizer includes network connectivity checks

---

## Handoff to Next Phase (Phase IV.C — Ops & Scaling)

### Deliverables from Phase IV.B

Upon completion of Phase IV.B, the following artifacts will be ready:

1. **Helm Charts**
   - `helm/todoai-backend/` - Complete backend chart
   - `helm/todoai-frontend/` - Complete frontend chart

2. **Deployment Documentation**
   - Secret creation commands documented
   - Helm install/upgrade commands documented
   - Validation commands documented

3. **Running Deployment**
   - Backend and frontend deployed to Minikube
   - Services accessible and functional
   - k8s-ops-optimizer health report passed

### Preconditions for Phase IV.C

- All success criteria (SC-001 through SC-008) must pass
- k8s-ops-optimizer confirms healthy deployment
- End-to-end user flow validated (frontend → backend → database)

### Phase IV.C Focus Areas

Phase IV.C (Ops & Scaling) will address:

1. **Horizontal Pod Autoscaler (HPA)** configuration
2. **Resource tuning** based on k8s-ops-optimizer recommendations
3. **Observability stack** (logs, metrics, traces)
4. **Operational runbooks** for common scenarios
5. **Performance testing** under load

---

## Agent Execution Statement

**This specification will be implemented by two AI agents:**

### kubectl-ai Agent

kubectl-ai will:
1. Read this specification
2. Generate Helm chart templates for both services
3. Create values.yaml files with configurable defaults
4. Deploy charts to Minikube cluster
5. Validate deployment status and service accessibility
6. Document any decisions or deviations

### k8s-ops-optimizer Agent

k8s-ops-optimizer will:
1. Validate cluster health before deployment
2. Run post-deployment health analysis
3. Identify any misconfigurations or issues
4. Provide optimization recommendations
5. Generate health report for validation

**All Kubernetes operations will be agent-driven. No manual kubectl commands will be executed by humans. This follows the agentic, spec-driven development workflow required by the hackathon.**

---

## Appendix: Command Reference (For Agent Use)

The following commands are provided as reference for the kubectl-ai agent. Humans should not execute these directly.

```bash
# Namespace creation
kubectl create namespace todoai

# Secret creation (example - values from .env)
kubectl create secret generic backend-secrets -n todoai \
  --from-literal=DATABASE_URL='...' \
  --from-literal=OPENAI_API_KEY='...' \
  --from-literal=JWT_SECRET_KEY='...'

# Image loading into Minikube
minikube image load hackathon-backend:latest
minikube image load hackathon-frontend:latest

# Helm installation
helm install todoai-backend ./helm/todoai-backend -n todoai
helm install todoai-frontend ./helm/todoai-frontend -n todoai

# Service access
minikube service frontend-svc -n todoai

# Health verification
kubectl get pods -n todoai
kubectl get svc -n todoai
```

---

*Specification prepared for hackathon evaluation of: Spec-Driven Development, Agentic Infrastructure Automation, and Cloud-Native Design Maturity.*
