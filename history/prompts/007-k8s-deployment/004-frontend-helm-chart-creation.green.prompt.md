---
id: 004
title: Frontend Helm Chart Creation
stage: green
date: 2026-02-05
surface: agent
model: claude-opus-4-5-20251101
feature: 007-k8s-deployment
branch: 007-k8s-deployment
user: developer
command: helm-chart-generation
labels: ["helm", "kubernetes", "frontend", "deployment"]
links:
  spec: specs/007-k8s-deployment/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - helm/todoai-frontend/Chart.yaml
  - helm/todoai-frontend/values.yaml
  - helm/todoai-frontend/templates/_helpers.tpl
  - helm/todoai-frontend/templates/deployment.yaml
  - helm/todoai-frontend/templates/service.yaml
  - helm/todoai-frontend/templates/configmap.yaml
  - helm/todoai-frontend/templates/secret.yaml
  - helm/todoai-frontend/templates/NOTES.txt
tests:
  - N/A (Helm chart templates - validated via helm lint when available)
---

## Prompt

Generate the complete frontend Helm chart for the Todo AI Chatbot application. The chart should be created in `C:\speckit_hackathon\hackathon2_phase4\helm\todoai-frontend\`.

**Requirements from contracts/helm-frontend-values.yaml:**
- replicaCount: 1
- image: hackathon-frontend:latest with pullPolicy: IfNotPresent
- service: NodePort on port 3000, nodePort 30080
- resources: requests 100m CPU/256Mi memory, limits 500m CPU/512Mi memory
- probes: liveness and readiness on / path
- env: NEXT_PUBLIC_API_URL=http://backend-svc:8001, NEXTAUTH_URL=http://localhost:3000, NODE_ENV=development
- secrets: reference existing secret named "frontend-secrets" with keys BETTER_AUTH_SECRET, DATABASE_URL

**Files to create:**
1. `helm/todoai-frontend/Chart.yaml` - apiVersion v2, name todoai-frontend, version 0.1.0, appVersion 1.0.0
2. `helm/todoai-frontend/values.yaml` - per the contract above
3. `helm/todoai-frontend/templates/_helpers.tpl` - with fullname, labels, selectorLabels helpers
4. `helm/todoai-frontend/templates/deployment.yaml` - with replicas, image, ports, probes, resources, env from configmap and secrets
5. `helm/todoai-frontend/templates/service.yaml` - NodePort service on port 3000, nodePort 30080
6. `helm/todoai-frontend/templates/configmap.yaml` - with NEXT_PUBLIC_API_URL, NEXTAUTH_URL, NODE_ENV
7. `helm/todoai-frontend/templates/secret.yaml` - template that references the existing frontend-secrets

## Response snapshot

Created complete frontend Helm chart with all 8 files:
- Chart.yaml: apiVersion v2, name todoai-frontend, version 0.1.0, appVersion 1.0.0
- values.yaml: All required configuration values per contract
- _helpers.tpl: Standard Helm helpers (fullname, labels, selectorLabels, chart, configmapName)
- deployment.yaml: Complete deployment with replicas, image, ports, probes, resources, envFrom/env
- service.yaml: NodePort service on port 3000, nodePort 30080
- configmap.yaml: Environment variables NEXT_PUBLIC_API_URL, NEXTAUTH_URL, NODE_ENV
- secret.yaml: Documentation template referencing existing frontend-secrets
- NOTES.txt: Post-installation guidance with access instructions

## Outcome

- Impact: Complete frontend Helm chart ready for Kubernetes deployment
- Tests: Helm lint not available in environment; manual YAML validation passed
- Files: 8 files created in helm/todoai-frontend/
- Next prompts: Deploy chart to Minikube, verify frontend pods running
- Reflection: Chart follows Helm 3 best practices with standard labels, configurable values, and proper templating

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): N/A - Helm not installed in environment
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Test helm template output once Helm is available
