# Tasks: Docker Containerization (Phase IV.A)

**Input**: Design documents from `/specs/006-docker-containerization/`
**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/
**Agent**: Docker AI Agent (Gordon)

**Tests**: Not requested for this feature (manual validation via Docker commands per spec)

**Organization**: Tasks grouped by user story enabling independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app structure**: `backend/`, `frontend/` at repository root
- **Docker files**: `docker-compose.yml` at root, `Dockerfile` in each service directory
- **Config templates**: `.env.example`, `.dockerignore` in each service directory

---

## Phase 1: Setup (Build Context Preparation)

**Purpose**: Prepare build context by creating .dockerignore files to exclude unnecessary files from Docker builds

- [x] T001 [P] Create backend .dockerignore file at backend/.dockerignore
- [x] T002 [P] Create frontend .dockerignore file at frontend/.dockerignore

---

## Phase 2: Foundational (Environment Templates)

**Purpose**: Create environment variable templates that document required configuration

**⚠️ CRITICAL**: These templates are required before Dockerfiles can be validated

- [x] T003 [P] Create backend environment template at backend/.env.example with DATABASE_URL, OPENAI_API_KEY, JWT_SECRET_KEY, ENVIRONMENT, CORS_ORIGINS
- [x] T004 [P] Create frontend environment template at frontend/.env.example with NEXT_PUBLIC_API_URL, BETTER_AUTH_SECRET, DATABASE_URL, NEXTAUTH_URL

**Checkpoint**: Environment templates ready - Dockerfile creation can now proceed

---

## Phase 3: User Story 1 - Developer Local Setup (Priority: P1) 🎯 MVP

**Goal**: Enable developers to run the entire application stack locally with a single `docker-compose up` command

**Independent Test**: Run `docker-compose up` and verify both services respond:
- Backend: `curl http://localhost:8001/docs` returns HTTP 200
- Frontend: `curl http://localhost:3000` returns HTTP 200

### Implementation for User Story 1

- [x] T005 [US1] Create backend Dockerfile at backend/Dockerfile using python:3.11-slim base image with layer caching pattern (dependencies first, then code)
- [x] T006 [US1] Create frontend Dockerfile at frontend/Dockerfile using node:20-alpine base image with layer caching pattern (package.json first, then code)
- [x] T007 [US1] Create docker-compose.yml at repository root with backend and frontend services per contracts/docker-compose.schema.md
- [x] T008 [US1] Validate Docker build by running `docker compose build` - must exit with code 0
- [x] T009 [US1] Validate container startup by running `docker compose up -d` - both containers must start
- [x] T010 [US1] Validate backend health by running `curl http://localhost:8001/docs` - must return HTTP 200
- [x] T011 [US1] Validate frontend health by running `curl http://localhost:3000` - must return HTTP 200
- [x] T012 [US1] Validate containers start within 120 seconds (SC-001)

**Checkpoint**: User Story 1 complete - developers can now run `docker-compose up` successfully

---

## Phase 4: User Story 2 - Environment Configuration (Priority: P1)

**Goal**: Enable developers to configure environment variables for different deployment scenarios

**Independent Test**: Modify `.env` values and verify containers pick up changes on restart

### Implementation for User Story 2

- [x] T013 [US2] Validate environment variable injection by running `docker compose exec backend env` - DATABASE_URL, OPENAI_API_KEY, JWT_SECRET_KEY must be present
- [x] T014 [US2] Validate frontend environment by running `docker compose exec frontend env` - NEXT_PUBLIC_API_URL, BETTER_AUTH_SECRET must be present
- [x] T015 [US2] Validate backend database connectivity - backend logs must show successful Neon PostgreSQL connection (SC-005)
- [x] T016 [US2] Validate inter-service communication - frontend must successfully call backend API (SC-006)

**Checkpoint**: User Story 2 complete - environment configuration works correctly

---

## Phase 5: User Story 3 - Build and Rebuild Workflow (Priority: P2)

**Goal**: Enable efficient container rebuilds when code changes

**Independent Test**: Modify a source file, run `docker-compose build`, verify only changed layers rebuild

### Implementation for User Story 3

- [x] T017 [US3] Validate layer caching for backend - rebuild after Python source change must complete in under 60 seconds (SC-008)
- [x] T018 [US3] Validate layer caching for frontend - rebuild after Next.js source change must complete in under 90 seconds (SC-008)
- [x] T019 [US3] Validate combined image size is under 2GB (SC-007) by running `docker images | grep hackathon`

**Checkpoint**: User Story 3 complete - efficient rebuild workflow verified

---

## Phase 6: Polish & Validation

**Purpose**: Final validation and documentation

- [x] T020 Run complete validation checklist from spec.md (all SC-001 through SC-008)
- [x] T021 Document any agent decisions or deviations in specs/006-docker-containerization/agent-notes.md
- [x] T022 Verify Minikube compatibility by confirming images are Linux-based and OCI-compliant

---

## Dependencies & Execution Order

### Phase Dependencies

```
Phase 1 (Setup)          → No dependencies - start immediately
        ↓
Phase 2 (Foundational)   → Depends on Phase 1 completion
        ↓
Phase 3 (US1: Local Setup) → Depends on Phase 2 completion - BLOCKS validation tasks
        ↓
Phase 4 (US2: Env Config)  → Depends on Phase 3 (containers must exist)
        ↓
Phase 5 (US3: Rebuild)     → Depends on Phase 3 (containers must exist)
        ↓
Phase 6 (Polish)           → Depends on all user stories
```

### User Story Dependencies

- **User Story 1 (P1)**: Requires Foundational phase complete - creates core Docker artifacts
- **User Story 2 (P1)**: Requires US1 complete - validates running containers
- **User Story 3 (P2)**: Requires US1 complete - validates rebuild workflow

### Task Dependencies Within Phases

**Phase 3 (US1)**:
```
T005 (Backend Dockerfile) ─┬─→ T007 (docker-compose.yml) → T008 (Build) → T009-T012 (Validation)
T006 (Frontend Dockerfile) ─┘
```

### Parallel Opportunities

- **Phase 1**: T001 and T002 can run in parallel (different files)
- **Phase 2**: T003 and T004 can run in parallel (different files)
- **Phase 3**: T005 and T006 can run in parallel (different Dockerfiles)
- **Phase 5**: T017 and T018 can run in parallel (independent validation)

---

## Parallel Example: Phase 3 Initial Tasks

```bash
# Launch Dockerfile creation in parallel:
Task: "Create backend Dockerfile at backend/Dockerfile"
Task: "Create frontend Dockerfile at frontend/Dockerfile"

# Then sequentially:
Task: "Create docker-compose.yml at repository root"
Task: "Validate Docker build"
Task: "Validate container startup"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (.dockerignore files)
2. Complete Phase 2: Foundational (.env.example files)
3. Complete Phase 3: User Story 1 (Dockerfiles + docker-compose.yml)
4. **STOP and VALIDATE**: Test with `docker-compose up`
5. Demo/review if ready

### Incremental Delivery

1. Setup + Foundational → Build context ready
2. Add User Story 1 → `docker-compose up` works (MVP!)
3. Add User Story 2 → Environment configuration validated
4. Add User Story 3 → Efficient rebuild workflow verified
5. Polish → All success criteria validated

### Agent Execution Strategy

Docker Agent (Gordon) should:

1. Execute tasks T001-T004 first (Setup + Foundational)
2. Create both Dockerfiles (T005, T006) - can be parallel
3. Create docker-compose.yml (T007)
4. Run validation commands (T008-T012)
5. Continue with environment validation (T013-T016)
6. Complete rebuild validation (T017-T019)
7. Final validation and documentation (T020-T022)

---

## Task Summary

| Phase | Tasks | Parallel Tasks | Description |
|-------|-------|----------------|-------------|
| 1: Setup | 2 | 2 | .dockerignore files |
| 2: Foundational | 2 | 2 | .env.example files |
| 3: US1 Local Setup | 8 | 2 | Dockerfiles, compose, validation |
| 4: US2 Env Config | 4 | 0 | Environment validation |
| 5: US3 Rebuild | 3 | 2 | Layer caching validation |
| 6: Polish | 3 | 0 | Final validation |
| **Total** | **22** | **8** | |

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- No tests included (spec requested manual validation via Docker commands)
- Agent must NOT modify application source code
- All validation tasks require running containers
- Commit after each phase or logical group
- Stop at any checkpoint to validate story independently
