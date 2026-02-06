# Data Model: Kubernetes Resources

**Feature**: 007-k8s-deployment
**Date**: 2026-02-05

---

## Overview

This document defines the Kubernetes resources required for deploying the Todo AI Chatbot application to Minikube. Unlike traditional data models (database schemas), this represents infrastructure-as-code entities.

---

## Namespace

| Attribute | Value | Description |
|-----------|-------|-------------|
| **Name** | `todoai` | Dedicated namespace for application isolation |
| **Purpose** | Resource grouping, RBAC boundary, easy cleanup |

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: todoai
  labels:
    app.kubernetes.io/name: todoai
    app.kubernetes.io/managed-by: kubectl-ai
```

---

## Deployments

### Backend Deployment

| Attribute | Value | Notes |
|-----------|-------|-------|
| Name | `backend` | Matches app label |
| Replicas | 1 | Initial; scalable via values |
| Image | `hackathon-backend:latest` | From Phase IV.A |
| Port | 8001 | FastAPI server |
| Strategy | RollingUpdate | Zero-downtime updates |

**Pod Template Labels**:
- `app: backend`
- `app.kubernetes.io/name: todoai-backend`
- `app.kubernetes.io/component: api`

**Resource Allocation**:
| Resource | Request | Limit |
|----------|---------|-------|
| CPU | 100m | 500m |
| Memory | 256Mi | 512Mi |

### Frontend Deployment

| Attribute | Value | Notes |
|-----------|-------|-------|
| Name | `frontend` | Matches app label |
| Replicas | 1 | Initial; scalable via values |
| Image | `hackathon-frontend:latest` | From Phase IV.A |
| Port | 3000 | Next.js server |
| Strategy | RollingUpdate | Zero-downtime updates |

**Pod Template Labels**:
- `app: frontend`
- `app.kubernetes.io/name: todoai-frontend`
- `app.kubernetes.io/component: web`

**Resource Allocation**:
| Resource | Request | Limit |
|----------|---------|-------|
| CPU | 100m | 500m |
| Memory | 256Mi | 512Mi |

---

## Services

### Backend Service (ClusterIP)

| Attribute | Value | Notes |
|-----------|-------|-------|
| Name | `backend-svc` | DNS name within cluster |
| Type | ClusterIP | Internal access only |
| Port | 8001 | Service port |
| Target Port | 8001 | Container port |
| Selector | `app: backend` | Pod selection |

**DNS Resolution**:
- Within namespace: `backend-svc`
- Cross-namespace: `backend-svc.todoai.svc.cluster.local`

### Frontend Service (NodePort)

| Attribute | Value | Notes |
|-----------|-------|-------|
| Name | `frontend-svc` | DNS name within cluster |
| Type | NodePort | External access |
| Port | 3000 | Service port |
| Target Port | 3000 | Container port |
| NodePort | 30080 | External access port |
| Selector | `app: frontend` | Pod selection |

**Access URL**: `http://<minikube-ip>:30080`

---

## ConfigMaps

### Backend ConfigMap

| Name | `backend-config` |
|------|------------------|

| Key | Value | Purpose |
|-----|-------|---------|
| ENVIRONMENT | development | Runtime mode |
| CORS_ORIGINS | * | Allowed CORS origins |
| LOG_LEVEL | INFO | Logging verbosity |

### Frontend ConfigMap

| Name | `frontend-config` |
|------|-------------------|

| Key | Value | Purpose |
|-----|-------|---------|
| NEXT_PUBLIC_API_URL | http://backend-svc:8001 | Backend API endpoint |
| NEXTAUTH_URL | http://localhost:3000 | Auth callback URL |
| NODE_ENV | development | Node environment |

---

## Secrets

### Backend Secrets

| Name | `backend-secrets` |
|------|-------------------|

| Key | Purpose | Source |
|-----|---------|--------|
| DATABASE_URL | Neon PostgreSQL connection | backend/.env |
| OPENAI_API_KEY | OpenAI API authentication | backend/.env |
| JWT_SECRET_KEY | JWT token signing | backend/.env |

### Frontend Secrets

| Name | `frontend-secrets` |
|------|-------------------|

| Key | Purpose | Source |
|-----|---------|--------|
| BETTER_AUTH_SECRET | Better Auth secret | frontend/.env |
| DATABASE_URL | Database for Better Auth | frontend/.env |

---

## Health Probes

### Backend Probes

| Probe Type | Endpoint | Initial Delay | Period | Timeout | Failures |
|------------|----------|---------------|--------|---------|----------|
| Liveness | GET /docs | 30s | 10s | 5s | 3 |
| Readiness | GET /docs | 10s | 5s | 5s | 3 |

### Frontend Probes

| Probe Type | Endpoint | Initial Delay | Period | Timeout | Failures |
|------------|----------|---------------|--------|---------|----------|
| Liveness | GET / | 30s | 10s | 5s | 3 |
| Readiness | GET / | 10s | 5s | 5s | 3 |

---

## Resource Relationships

```
┌─────────────────────────────────────────────────────────────┐
│                    Namespace: todoai                         │
│                                                              │
│  ┌─────────────────────────────────────────────────────┐    │
│  │              Deployments                             │    │
│  │                                                      │    │
│  │  ┌─────────────┐          ┌─────────────┐           │    │
│  │  │  backend    │          │  frontend   │           │    │
│  │  │  replicas:1 │          │  replicas:1 │           │    │
│  │  └──────┬──────┘          └──────┬──────┘           │    │
│  │         │                        │                   │    │
│  │         │ uses                   │ uses              │    │
│  │         ▼                        ▼                   │    │
│  │  ┌─────────────┐          ┌─────────────┐           │    │
│  │  │backend-     │          │frontend-    │           │    │
│  │  │config       │          │config       │           │    │
│  │  │backend-     │          │frontend-    │           │    │
│  │  │secrets      │          │secrets      │           │    │
│  │  └─────────────┘          └─────────────┘           │    │
│  └─────────────────────────────────────────────────────┘    │
│                                                              │
│  ┌─────────────────────────────────────────────────────┐    │
│  │              Services                                │    │
│  │                                                      │    │
│  │  ┌─────────────┐          ┌─────────────┐           │    │
│  │  │backend-svc  │◄─────────│frontend-svc │           │    │
│  │  │ClusterIP    │  calls   │NodePort     │           │    │
│  │  │:8001        │          │:3000→30080  │           │    │
│  │  └─────────────┘          └─────────────┘           │    │
│  │         │                        ▲                   │    │
│  │         │ selects                │ selects           │    │
│  │         ▼                        │                   │    │
│  │   Pods: app=backend        Pods: app=frontend       │    │
│  └─────────────────────────────────────────────────────┘    │
│                                                              │
└─────────────────────────────────────────────────────────────┘
                              │
                              │ External: DATABASE_URL
                              ▼
                    ┌───────────────────┐
                    │ Neon PostgreSQL   │
                    │ (SaaS - External) │
                    └───────────────────┘
```

---

## Labels and Selectors Convention

All resources use consistent labeling:

```yaml
labels:
  app.kubernetes.io/name: <service-name>      # e.g., todoai-backend
  app.kubernetes.io/instance: <release-name>  # Helm release name
  app.kubernetes.io/component: <component>    # api, web
  app.kubernetes.io/managed-by: Helm
  app: <short-name>                           # backend, frontend (for selectors)
```

---

*Data model generated by /sp.plan command on 2026-02-05*
