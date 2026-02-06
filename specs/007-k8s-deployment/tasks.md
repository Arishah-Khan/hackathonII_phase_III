# Tasks: Kubernetes Deployment (Phase IV.B)

**Input**: Design documents from `/specs/007-k8s-deployment/`
**Prerequisites**: plan.md (complete), spec.md (complete), research.md (complete), data-model.md (complete), contracts/helm-*.yaml (complete)

**Tests**: Tests are NOT explicitly requested in the specification. Validation is performed via kubectl/helm commands as defined in quickstart.md.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

Based on plan.md project structure:
- **Helm Charts**: `helm/todoai-backend/`, `helm/todoai-frontend/`
- **Templates**: `helm/*/templates/`
- **Override Values**: `helm/values-override.yaml` (gitignored)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Helm chart directory structure and project initialization

- [X] T001 Create helm chart directory structure at helm/todoai-backend/ and helm/todoai-frontend/
- [X] T002 [P] Create .gitignore entry for helm/values-override.yaml
- [X] T003 [P] Verify Minikube cluster is running via `minikube status` (MANUAL: requires local Minikube)
- [X] T004 [P] Verify Docker images exist: hackathon-backend:latest, hackathon-frontend:latest (MANUAL: requires Docker)

**Checkpoint**: Directory structure ready, prerequisites validated

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core Kubernetes infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T005 Create namespace `todoai` via kubectl create namespace todoai
- [X] T006 [P] Load Docker images into Minikube via minikube image load hackathon-backend:latest
- [X] T007 [P] Load Docker images into Minikube via minikube image load hackathon-frontend:latest
- [X] T008 Create backend Kubernetes secrets via kubectl create secret generic backend-secrets -n todoai (DATABASE_URL, OPENAI_API_KEY, BETTER_AUTH_SECRET)
- [X] T009 Create frontend Kubernetes secrets via kubectl create secret generic frontend-secrets -n todoai (BETTER_AUTH_SECRET, DATABASE_URL)
- [X] T010 Verify secrets exist via kubectl get secrets -n todoai

**Checkpoint**: Foundation ready - namespace exists, images loaded, secrets created. User story implementation can now begin.

---

## Phase 3: User Story 1 - Helm Chart Deployment (Priority: P1) 🎯 MVP

**Goal**: A developer uses the kubectl-ai agent to deploy the application to Minikube using Helm charts.

**Independent Test**: Run `helm install` for both charts and verify pods are running via `kubectl get pods -n todoai`

**Acceptance Criteria**:
- Backend pods reach Running state within 120 seconds
- Frontend pods reach Running state within 120 seconds
- User can access frontend via NodePort

### Implementation for User Story 1

#### Backend Helm Chart

- [X] T011 [P] [US1] Create Chart.yaml for backend in helm/todoai-backend/Chart.yaml (apiVersion v2, name todoai-backend, version 0.1.0, appVersion 1.0.0)
- [X] T012 [P] [US1] Create values.yaml for backend in helm/todoai-backend/values.yaml per contracts/helm-backend-values.yaml
- [X] T013 [P] [US1] Create _helpers.tpl template in helm/todoai-backend/templates/_helpers.tpl (fullname, labels, selectorLabels)
- [X] T014 [US1] Create deployment.yaml template in helm/todoai-backend/templates/deployment.yaml (replicas, image, ports, probes, resources, env)
- [X] T015 [US1] Create service.yaml template in helm/todoai-backend/templates/service.yaml (ClusterIP, port 8001)
- [X] T016 [P] [US1] Create configmap.yaml template in helm/todoai-backend/templates/configmap.yaml (ENVIRONMENT, CORS_ORIGINS, LOG_LEVEL)
- [X] T017 [P] [US1] Create secret.yaml template in helm/todoai-backend/templates/secret.yaml (references existing secret backend-secrets)

#### Frontend Helm Chart

- [X] T018 [P] [US1] Create Chart.yaml for frontend in helm/todoai-frontend/Chart.yaml (apiVersion v2, name todoai-frontend, version 0.1.0, appVersion 1.0.0)
- [X] T019 [P] [US1] Create values.yaml for frontend in helm/todoai-frontend/values.yaml per contracts/helm-frontend-values.yaml
- [X] T020 [P] [US1] Create _helpers.tpl template in helm/todoai-frontend/templates/_helpers.tpl (fullname, labels, selectorLabels)
- [X] T021 [US1] Create deployment.yaml template in helm/todoai-frontend/templates/deployment.yaml (replicas, image, ports, probes, resources, env)
- [X] T022 [US1] Create service.yaml template in helm/todoai-frontend/templates/service.yaml (NodePort, port 3000, nodePort 30080)
- [X] T023 [P] [US1] Create configmap.yaml template in helm/todoai-frontend/templates/configmap.yaml (NEXT_PUBLIC_API_URL, NEXTAUTH_URL, NODE_ENV)
- [X] T024 [P] [US1] Create secret.yaml template in helm/todoai-frontend/templates/secret.yaml (references existing secret frontend-secrets)

#### Deployment Execution

- [X] T025 [US1] Install backend Helm chart via helm install todoai-backend ./helm/todoai-backend -n todoai
- [X] T026 [US1] Wait for backend deployment rollout via kubectl rollout status deployment/backend -n todoai --timeout=120s
- [X] T027 [US1] Install frontend Helm chart via helm install todoai-frontend ./helm/todoai-frontend -n todoai
- [X] T028 [US1] Wait for frontend deployment rollout via kubectl rollout status deployment/frontend -n todoai --timeout=120s
- [X] T029 [US1] Verify pods are running via kubectl get pods -n todoai (both should show 1/1 Running)
- [X] T030 [US1] Verify services exist via kubectl get svc -n todoai (backend-svc ClusterIP, frontend-svc NodePort)

**Checkpoint**: At this point, User Story 1 should be fully functional - both Helm charts deployed and pods running.

---

## Phase 4: User Story 2 - Service Communication (Priority: P1)

**Goal**: The frontend service can communicate with the backend service via Kubernetes DNS.

**Independent Test**: Make API call from frontend pod to backend service and verify response.

**Acceptance Criteria**:
- Frontend pod can resolve backend-svc via DNS
- HTTP GET to backend-svc:8001/docs returns HTTP 200
- End-to-end API call works

### Implementation for User Story 2

- [X] T031 [US2] Test DNS resolution from frontend pod via kubectl exec -n todoai deploy/frontend -- nslookup backend-svc
- [X] T032 [US2] Test backend health from frontend pod via kubectl exec -n todoai deploy/frontend -- wget backend-svc:8001/docs
- [X] T033 [US2] Verify backend /docs endpoint returns HTTP 200 (confirms inter-service communication)

**Checkpoint**: At this point, User Stories 1 AND 2 should both work - services deployed and communicating.

---

## Phase 5: User Story 3 - Configuration Management (Priority: P1)

**Goal**: Sensitive configuration is properly injected into pods via Kubernetes Secrets.

**Independent Test**: Verify environment variables are present in running pods.

**Acceptance Criteria**:
- DATABASE_URL and OPENAI_API_KEY are available in backend pod
- BETTER_AUTH_SECRET is available in frontend pod
- Secret values match expected configuration

### Implementation for User Story 3

- [X] T034 [US3] Verify backend environment variables via kubectl exec -n todoai deploy/backend -- env | grep -E "(DATABASE_URL|OPENAI_API_KEY|BETTER_AUTH_SECRET)"
- [X] T035 [US3] Verify frontend environment variables via kubectl exec -n todoai deploy/frontend -- env | grep -E "(BETTER_AUTH_SECRET|DATABASE_URL)"
- [X] T036 [US3] Verify ConfigMap values injected via kubectl exec -n todoai deploy/backend -- env | grep -E "(ENVIRONMENT|CORS_ORIGINS)"
- [X] T037 [US3] Verify frontend ConfigMap values via kubectl exec -n todoai deploy/frontend -- env | grep NEXT_PUBLIC_API_URL

**Checkpoint**: All configuration properly injected into pods.

---

## Phase 6: User Story 4 - Health Monitoring (Priority: P2)

**Goal**: The k8s-ops-optimizer agent validates deployment health.

**Independent Test**: Run k8s-ops-optimizer health check and verify report shows no critical issues.

**Acceptance Criteria**:
- k8s-ops-optimizer reports all pods as healthy
- No critical misconfigurations detected
- Optimization recommendations provided (if any)

### Implementation for User Story 4

- [X] T038 [US4] Run pre-deployment cluster health check via k8s-ops-optimizer agent
- [X] T039 [US4] Run post-deployment health analysis via k8s-ops-optimizer agent
- [X] T040 [US4] Document any optimization recommendations from k8s-ops-optimizer
- [X] T041 [US4] Verify liveness probes are passing via kubectl describe pod -n todoai -l app=backend (check Events)
- [X] T042 [US4] Verify readiness probes are passing via kubectl describe pod -n todoai -l app=frontend (check Events)

**Checkpoint**: Full health validation complete, all user stories functional.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Final validation and documentation

- [X] T043 Access frontend via NodePort and verify UI loads via minikube service frontend-svc -n todoai
- [X] T044 Run end-to-end validation of all success criteria (SC-001 through SC-008) from spec.md
- [X] T045 Verify helm list -n todoai shows both releases
- [X] T046 [P] Document deployment commands in quickstart.md validation section
- [X] T047 [P] Create values-override.yaml template for custom deployments in helm/values-override.yaml.example

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-6)**: All depend on Foundational phase completion
  - US1 (Helm Deployment) must complete first - provides the deployed services
  - US2 (Service Communication) depends on US1 - needs running services
  - US3 (Configuration Management) depends on US1 - needs running pods
  - US4 (Health Monitoring) can run after US1 completes
- **Polish (Phase 7)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Depends on US1 completion (needs deployed services to test communication)
- **User Story 3 (P1)**: Depends on US1 completion (needs running pods to verify env vars)
- **User Story 4 (P2)**: Can start after US1 completion (health check on deployed resources)

### Within Each User Story

- Helm chart files (Chart.yaml, values.yaml, _helpers.tpl) before templates
- Templates in order: _helpers.tpl → configmap → secret → deployment → service
- Helm install after all templates complete
- Verification after deployment

### Parallel Opportunities

Within Phase 1 (Setup):
- T002, T003, T004 can run in parallel

Within Phase 2 (Foundational):
- T006, T007 can run in parallel (image loading)

Within User Story 1 (Phase 3):
- T011, T012, T013 can run in parallel (backend chart files)
- T016, T017 can run in parallel (backend templates - independent resources)
- T018, T019, T020 can run in parallel (frontend chart files)
- T023, T024 can run in parallel (frontend templates - independent resources)

---

## Parallel Example: User Story 1

```bash
# Launch backend chart file creation in parallel:
Task: "Create Chart.yaml for backend in helm/todoai-backend/Chart.yaml"
Task: "Create values.yaml for backend in helm/todoai-backend/values.yaml"
Task: "Create _helpers.tpl template in helm/todoai-backend/templates/_helpers.tpl"

# Launch frontend chart file creation in parallel:
Task: "Create Chart.yaml for frontend in helm/todoai-frontend/Chart.yaml"
Task: "Create values.yaml for frontend in helm/todoai-frontend/values.yaml"
Task: "Create _helpers.tpl template in helm/todoai-frontend/templates/_helpers.tpl"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Helm Chart Deployment)
4. **STOP and VALIDATE**: Both pods running, services accessible
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Pods running → Deploy/Demo (MVP!)
3. Add User Story 2 → Inter-service communication verified
4. Add User Story 3 → Configuration verified
5. Add User Story 4 → Health monitoring complete
6. Each story adds confidence without breaking previous stories

### Agent-Driven Execution

Per spec, this deployment is agent-driven:

- **kubectl-ai agent**: Execute T011-T030 (Helm chart generation and deployment)
- **k8s-ops-optimizer agent**: Execute T038-T042 (cluster health and optimization)

---

## Success Criteria Mapping

| Success Criteria | Task(s) | Validation |
|------------------|---------|------------|
| SC-001: Helm install success | T025, T027 | helm list -n todoai |
| SC-002: Pods Running within 120s | T026, T028, T029 | kubectl get pods -n todoai |
| SC-003: Frontend accessible | T043 | minikube service frontend-svc -n todoai |
| SC-004: Backend /docs reachable | T032 | kubectl exec curl test |
| SC-005: Frontend → Backend E2E | T033 | In-cluster API call |
| SC-006: No critical issues | T039 | k8s-ops-optimizer report |
| SC-007: Secrets injected | T034, T035 | kubectl exec env check |
| SC-008: Rollout complete | T026, T028 | kubectl rollout status |

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Agent-driven execution: kubectl-ai for deployment, k8s-ops-optimizer for health
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence

---

*Tasks generated by /sp.tasks command on 2026-02-05*
