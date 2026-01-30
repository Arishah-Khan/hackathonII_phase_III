---
id: 1
title: "Todo Application Backend Specification"
stage: spec
date: 2026-01-06
surface: agent
model: claude-sonnet-4-5-20250929
feature: todo-backend
branch: 001-todo-backend
user: claude
command: "/sp.specify write specification for Todo Application Backend"
labels: ["specification", "backend", "todo", "fastapi"]
links:
  spec: "specs/001-todo-backend/spec.md"
  ticket: null
  adr: null
  pr: null
files:
  - "specs/001-todo-backend/spec.md"
  - "specs/001-todo-backend/checklists/requirements.md"
  - "history/prompts/001-todo-backend/001-todo-backend.spec.prompt.md"
tests: []
---

# Todo Application Backend Specification - Prompt History Record

## Prompt Text

```
write specification for


You are a **SpecKit Plus Specification Generator** working with **Claude Code**.

Your task is to **write a complete backend specification (NOT code)** for a **Todo Application Backend**.

The specification must be detailed, structured, and compatible with **SpecKit Plus**.

---

## 1. Project Initialization & Tooling

* The project must be initialized using **uv**
* Include:

  * `uv init`
  * Virtual environment creation and activation
  * Python version **3.11 or above**
* Define dependency management using **uv**

---

## 2. Agent & Skills Selection (Mandatory)

While writing the specification, explicitly select and reference:

### Agents from:

* `@.claude/agents


### Skills from:

* `@.claude/skills/
t`

---

## 3. Framework & Architecture

* Backend framework: **FastAPI**
* Architecture style:

  * Modular
  * Scalable
  * Clean separation of concerns (routers, models, schemas, db, services)
* No authentication is required

---

## 4. Environment Configuration

* Create a `.env` file
* Define variables:

  * `DATABASE_URL` (Neon PostgreSQL)
  * `APP_ENV`
  * `DEBUG`
* Use `python-dotenv` to load environment variables

---

## 5. Database Design

* Database: **Neon PostgreSQL**
* ORM: **SQLModel**
* Database connection must be defined using SQLModel engine
* Tables must be created automatically on application startup

### Table: `tasks`

Fields:

* `id` (Primary Key, UUID or Integer)
* `user_id` (String or UUID)
* `title` (String, required)
* `description` (Optional String)
* `completed` (Boolean, default False)
* `created_at` (DateTime)
* `updated_at` (DateTime)

---

## 6. API Endpoints Specification

All endpoints must follow REST standards and use JSON.

### Tasks API

* **GET**

  ```
  /api/{user_id}/tasks
  ```

  List all tasks for a user

* **POST**

  ```
  /api/{user_id}/tasks
  ```

  Create a new task

* **GET**

  ```
  /api/{user_id}/tasks/{id}
  ```

  Get task details

* **PUT**

  ```
  /api/{user_id}/tasks/{id}
  ```

  Update a task

* **DELETE**

  ```
  /api/{user_id}/tasks/{id}
  ```

  Delete a task

* **PATCH**

  ```
  /api/{user_id}/tasks/{id}/complete
  ```

  Toggle task completion

---

## 7. Request & Response Schemas

* Define Pydantic schemas for:

  * Create task
  * Update task
  * Task response
* Include validation rules
* Include example payloads

---

## 8. Error Handling

* Define standard error responses:

  * 404 (Task not found)
  * 400 (Invalid request)
* Consistent error response structure

---

## 9. Folder Structure

The specification must define a recommended folder structure including:

* `main.py`
* `routers/`
* `models/`
* `schemas/`
* `db/`
* `services/`
* `.env`
* `pyproject.toml`

---

## 10. Deliverables

The final output must include:

* Full backend specification
* Architecture overview
* Database schema
* API contract
* Environment setup
* uv commands
* Startup flow

---

❗ **Do NOT generate implementation code**
❗ **Only generate a SpecKit Plus compatible backend specification**

---
```

## Response Text

Created a complete backend specification for a Todo Application Backend with:

- User stories prioritized by importance (P1-P2)
- Functional requirements (FR-001 through FR-027) covering all technical requirements
- Key entities including Task, User, and Environment Configuration
- Success criteria (SC-001 through SC-007) with measurable outcomes
- All technical requirements from the prompt including FastAPI, SQLModel, Neon PostgreSQL, uv, API endpoints, etc.
- Proper folder structure and architecture considerations
- Environment configuration requirements
- Error handling and validation requirements
- Complete checklist validation

The specification is fully compatible with SpecKit Plus and follows all the requirements specified in the prompt.

## Outcome

Successfully generated a comprehensive backend specification for the Todo Application Backend that meets all the requirements from the feature description. The specification includes all technical requirements, API endpoints, database schema, environment configuration, and architectural considerations as requested.