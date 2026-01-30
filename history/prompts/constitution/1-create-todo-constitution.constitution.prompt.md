---
id: 1
title: Create Todo Constitution
stage: constitution
date: 2026-01-03
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: master
user: claude
command: /sp.constitution
labels: [constitution,spec-driven-development,todo-app]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - .specify/memory/constitution.md
tests:
 - none
---

## Prompt

```text
You are an expert Spec-Driven Development architect.

Create a file named `constitution.md` for the following hackathon project.

The constitution must strictly follow Spec-Kit Plus principles:
- Clear authority hierarchy
- Non-negotiable architectural rules
- Explicit constraints
- No implementation details
- Declarative, not descriptive
- Written as rules, not explanations

━━━━━━━━━━━━━━━━━━━━━━
PROJECT CONTEXT
━━━━━━━━━━━━━━━━━━━━━━

Hackathon Name: Hackathon II – Spec-Driven Development
Phase: Phase II
Project Name: Todo Full-Stack Web Application
Objective: Transform a console-based todo application into a modern, multi-user, full-stack web application using Spec-Driven Development.

━━━━━━━━━━━━━━━━━━━━━━
TECH STACK (MANDATORY)
━━━━━━━━━━━━━━━━━━━━━━

Frontend: Next.js 16+ (App Router)
Backend: Python FastAPI
ORM: SQLModel
Database: Neon Serverless PostgreSQL
Authentication: Better Auth (JWT-based)
Spec-Driven Tooling: Claude Code + Spec-Kit Plus

━━━━━━━━━━━━━━━━━━━━━━
FUNCTIONAL REQUIREMENTS
━━━━━━━━━━━━━━━━━━━━━━

- Implement all 5 Basic Level todo features
- Multi-user task isolation
- RESTful API architecture
- JWT-secured endpoints
- Persistent storage using PostgreSQL
- Responsive frontend UI

━━━━━━━━━━━━━━━━━━━━━━
API CONTRACT (IMMUTABLE)
━━━━━━━━━━━━━━━━━━━━━━

GET    /api/{user_id}/tasks
POST   /api/{user_id}/tasks
GET    /api/{user_id}/tasks/{id}
PUT    /api/{user_id}/tasks/{id}
DELETE /api/{user_id}/tasks/{id}
PATCH  /api/{user_id}/tasks/{id}/complete

━━━━━━━━━━━━━━━━━━━━━━
SECURITY MODEL
━━━━━━━━━━━━━━━━━━━━━━

- All endpoints require JWT authentication
- JWT issued by Better Auth on frontend
- JWT verified by FastAPI backend
- Shared secret via environment variable `BETTER_AUTH_SECRET`
- Backend must reject requests without valid token (401)
- Backend must enforce task ownership at all times

━━━━━━━━━━━━━━━━━━━━━━
WHAT TO PRODUCE
━━━━━━━━━━━━━━━━━━━━━━

Generate a `constitution.md` file that includes:

1. Purpose and Authority
2. Source of Truth hierarchy
3. Non-negotiable architectural rules
4. Authentication & security laws
5. Backend API laws
6. Data ownership & isolation rules
7. Spec-Driven development laws
8. Explicit prohibitions (what is NOT allowed)
9. Amendment policy (how constitution can be changed)

━━━━━━━━━━━━━━━━━━━━━━
STYLE RULES
━━━━━━━━━━━━━━━━━━━━━━

- Use Markdown
- Use headings and bullet points
- Tone must be strict, formal, and absolute
- No examples
- No code
- No implementation steps
- No future tense
- No optional language (avoid "should", use "must")

Output ONLY the contents of `constitution.md`.
```

## Response snapshot

# Todo Full-Stack Web Application Constitution

## Purpose and Authority

This constitution establishes the non-negotiable rules and architectural principles for the Todo Full-Stack Web Application project. This document supersedes all other development practices and guides all implementation decisions.

## Source of Truth Hierarchy

1. API Contract: The immutable API endpoints defined in this constitution are the ultimate authority
2. Authentication & Security Requirements: JWT-based security model is absolute
3. Tech Stack Mandates: Next.js, FastAPI, SQLModel, Neon PostgreSQL, Better Auth are non-negotiable
4. Functional Requirements: Multi-user task isolation and basic todo features are mandatory

## Core Principles

### Frontend Architecture
Frontend must use Next.js 16+ with App Router; All UI components must be responsive and user-friendly; Strict adherence to Next.js best practices for routing, data fetching, and state management.

### Backend Architecture
Backend must use Python FastAPI; All endpoints must follow RESTful principles; FastAPI must implement proper type hints and validation; Error handling must follow standard HTTP status codes.

### Data Management
SQLModel ORM is mandatory for database interactions; Neon Serverless PostgreSQL is the only approved database; All data access must go through proper repository patterns; Database migrations must be version-controlled and reversible.

### Authentication & Security
Better Auth JWT-based authentication is mandatory; All endpoints require valid JWT tokens; Task ownership must be enforced at all times; BETTER_AUTH_SECRET must be configured via environment variable; No direct database access without authentication validation.

### API Contract Compliance
The 6 defined endpoints are immutable: GET /api/{user_id}/tasks, POST /api/{user_id}/tasks, GET /api/{user_id}/tasks/{id}, PUT /api/{user_id}/tasks/{id}, DELETE /api/{user_id}/tasks/{id}, PATCH /api/{user_id}/tasks/{id}/complete; No additional endpoints may be added without constitution amendment; All endpoints must enforce user_id parameter for task isolation.

### Multi-User Isolation
Each user's tasks must be completely isolated; No user may access another user's tasks; User authentication must be validated on every request; Task ownership checks must occur before any database operations.

## Backend API Laws

All API endpoints must require JWT authentication or return 401 Unauthorized; API responses must follow consistent JSON format; Error responses must include appropriate HTTP status codes and descriptive messages; API must validate user_id in path matches authenticated user; Rate limiting must be implemented to prevent abuse.

## Data Ownership & Isolation Rules

Every task record must be associated with a specific user_id; Database queries must always filter by user_id for task access; No cross-user task access is permitted under any circumstances; User deletion must properly cascade delete associated tasks; Task modification requests must verify ownership before processing.

## Spec-Driven Development Laws

All implementation must follow Spec-Driven Development methodology; No code changes without corresponding spec updates; All API changes must be reflected in spec before implementation; Test-driven development is mandatory for all features; All architectural decisions must be documented in ADRs.

## Explicit Prohibitions

No direct database queries outside of SQLModel ORM; No hardcoding of authentication secrets; No sharing of tasks between users; No bypassing JWT authentication on any endpoint; No storing of sensitive data in client-side storage without encryption; No modification of the immutable API contract without constitution amendment.

## Amendment Policy

This constitution may only be amended with explicit approval from project stakeholders; All amendments must be documented with rationale and impact assessment; Version must be incremented according to semantic versioning; All dependent artifacts must be updated to reflect constitutional changes; Amendment process requires review of all affected components.

**Version**: 1.0.0 | **Ratified**: 2026-01-03 | **Last Amended**: 2026-01-03

## Outcome

- ✅ Impact: Created project constitution establishing non-negotiable rules for the Todo Full-Stack Web Application
- 🧪 Tests: none
- 📁 Files: Updated .specify/memory/constitution.md with complete constitution content
- 🔁 Next prompts: Continue with spec creation following Spec-Driven Development methodology
- 🧠 Reflection: Constitution successfully created following Spec-Kit Plus principles with clear authority hierarchy and non-negotiable architectural rules

## Evaluation notes (flywheel)

- Failure modes observed: none
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): N/A