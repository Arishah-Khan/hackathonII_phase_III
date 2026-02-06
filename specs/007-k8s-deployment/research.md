# Research: Kubernetes Deployment (Phase IV.B)

**Feature**: 007-k8s-deployment
**Date**: 2026-02-05
**Status**: Complete

---

## Research Questions

1. Helm 3 best practices for Minikube deployments
2. Docker image loading methods for Minikube
3. Kubernetes secret management patterns
4. Liveness/readiness probe design for FastAPI and Next.js
5. Minikube NodePort configuration for external access

---

## 1. Helm 3 Best Practices for Minikube

### Decision

Use Helm 3 API v2 chart structure with two independent charts (`todoai-backend`, `todoai-frontend`) for modular deployment.

### Rationale

- **Independent Scaling**: Backend and frontend can be upgraded/rolled back independently
- **Separation of Concerns**: Each service owns its own configuration and secrets
- **Minikube Compatibility**: Helm 3 is native to Minikube, no Tiller required
- **Standard Patterns**: Following community conventions for discoverability

### Alternatives Considered

| Alternative | Why Rejected |
|-------------|--------------|
| Single umbrella chart | Tightly couples services; harder to iterate |
| Kustomize overlays | Less mature tooling; Helm is hackathon standard |
| Raw YAML manifests | No templating; harder to customize per environment |

### Best Practices Applied

1. **Chart.yaml API version v2** (Helm 3 standard)
2. **values.yaml with sensible defaults** - All values configurable
3. **_helpers.tpl for common labels** - DRY principle
4. **Named templates for reusability** - `{{ include "chart.fullname" . }}`
5. **Resource requests and limits** - Always set for predictable scheduling

---

## 2. Docker Image Loading in Minikube

### Decision

Use `minikube image load <image>` to push locally built images into Minikube's container runtime.

### Rationale

- **Simplicity**: Single command, no Docker daemon switching
- **Reliability**: Works with all Minikube drivers (docker, virtualbox, hyperv)
- **Version Control**: Explicit image loading prevents stale cache issues

### Alternatives Considered

| Alternative | Why Rejected |
|-------------|--------------|
| `eval $(minikube docker-env)` | Requires building in Minikube's Docker; confuses local dev |
| Push to registry | Overkill for local development; adds external dependency |
| `minikube cache add` | Deprecated in favor of `minikube image load` |

### Implementation Pattern

```bash
# Build locally
docker build -t hackathon-backend:latest ./backend
docker build -t hackathon-frontend:latest ./frontend

# Load into Minikube
minikube image load hackathon-backend:latest
minikube image load hackathon-frontend:latest
```

### Critical Configuration

**imagePullPolicy: IfNotPresent** (or `Never`) in values.yaml prevents Kubernetes from attempting to pull from Docker Hub.

---

## 3. Kubernetes Secret Management Patterns

### Decision

Use `kubectl create secret generic` with `--from-literal` flags for manual secret creation. Secrets referenced in Helm templates via `secretKeyRef`.

### Rationale

- **Security**: Secrets never stored in version control
- **Flexibility**: Values sourced from environment or user input
- **Kubernetes Native**: Standard pattern, no external dependencies
- **Audit Trail**: kubectl commands can be logged/documented

### Alternatives Considered

| Alternative | Why Rejected |
|-------------|--------------|
| External Secrets Operator | Overkill for local Minikube |
| Sealed Secrets | Requires cluster-side controller; complexity |
| SOPS/age encryption | Good for production; too complex for hackathon |
| Helm secrets plugin | Additional dependency; less transparent |

### Implementation Pattern

```bash
# Create backend secrets
kubectl create secret generic backend-secrets -n todoai \
  --from-literal=DATABASE_URL='postgresql://...' \
  --from-literal=OPENAI_API_KEY='sk-...' \
  --from-literal=JWT_SECRET_KEY='...'

# Create frontend secrets
kubectl create secret generic frontend-secrets -n todoai \
  --from-literal=BETTER_AUTH_SECRET='...' \
  --from-literal=DATABASE_URL='postgresql://...'
```

### Secret Reference in Deployment

```yaml
env:
  - name: DATABASE_URL
    valueFrom:
      secretKeyRef:
        name: backend-secrets
        key: DATABASE_URL
```

---

## 4. Liveness/Readiness Probe Design

### Decision

- **Backend**: HTTP GET `/docs` (FastAPI Swagger UI)
- **Frontend**: HTTP GET `/` (Next.js root page)

### Rationale

- **FastAPI /docs**: Always available, proves server is running, minimal overhead
- **Next.js /**: Root page is the primary entry point, confirms SSR working

### Probe Configuration

| Parameter | Backend | Frontend | Rationale |
|-----------|---------|----------|-----------|
| initialDelaySeconds | 30 | 30 | Container startup time |
| periodSeconds | 10 | 10 | Balanced frequency |
| timeoutSeconds | 5 | 5 | Reasonable timeout |
| failureThreshold | 3 | 3 | Allow transient failures |
| successThreshold | 1 | 1 | Single success is sufficient |

### Liveness vs Readiness

- **Liveness**: "Is the process alive?" - Restarts pod on failure
- **Readiness**: "Can it handle traffic?" - Removes from service endpoints

For this application, both probes use the same endpoint since:
1. Application is stateless
2. No external dependency warm-up required
3. If it can serve `/docs` or `/`, it's ready

### Alternatives Considered

| Alternative | Why Rejected |
|-------------|--------------|
| Custom /healthz endpoint | Requires code changes; /docs already exists |
| TCP probe | Less informative; HTTP proves app layer works |
| Exec probe | Slower; requires additional tooling in container |

---

## 5. Minikube NodePort Configuration

### Decision

Use fixed NodePort 30080 for frontend service. Access via `minikube service frontend-svc -n todoai`.

### Rationale

- **Consistency**: Fixed port allows documented access instructions
- **Minikube Native**: `minikube service` handles port mapping automatically
- **No Ingress Required**: NodePort is sufficient for local development

### Port Selection

| Port | Service | Rationale |
|------|---------|-----------|
| 30080 | frontend-svc | Easy to remember; 30000+ is NodePort range |
| N/A | backend-svc | ClusterIP only; accessed via DNS within cluster |

### Access Patterns

```bash
# Open frontend in browser
minikube service frontend-svc -n todoai

# Get NodePort URL
minikube service frontend-svc -n todoai --url
# Returns: http://<minikube-ip>:30080
```

### Alternatives Considered

| Alternative | Why Rejected |
|-------------|--------------|
| Ingress Controller | Overkill for local development |
| LoadBalancer | Not supported by Minikube without tunnel |
| Port-forward | Ephemeral; requires active terminal session |
| Auto-assigned NodePort | Inconsistent across restarts |

---

## Summary of Decisions

| Area | Decision | Key Rationale |
|------|----------|---------------|
| Helm Charts | Two independent charts (backend, frontend) | Modular deployment |
| Image Loading | `minikube image load` | Simple, reliable |
| Secrets | `kubectl create secret generic` | Secure, no VCS storage |
| Health Probes | HTTP GET to existing endpoints | No code changes |
| External Access | Fixed NodePort 30080 | Consistent access |

---

## References

- [Helm Best Practices](https://helm.sh/docs/chart_best_practices/)
- [Minikube Handbook](https://minikube.sigs.k8s.io/docs/handbook/)
- [Kubernetes Probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)
- [Kubernetes Secrets](https://kubernetes.io/docs/concepts/configuration/secret/)

---

*Research completed by /sp.plan command on 2026-02-05*
