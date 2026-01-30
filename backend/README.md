# Todo Application Backend with JWT Authentication

A FastAPI-based backend application for managing user tasks with JWT-based authentication. Users can only access their own tasks through secure API endpoints.

## Features

- JWT-based authentication using NextAuth
- User isolation - users can only access their own tasks
- Secure API endpoints requiring valid JWT tokens
- Create, read, update, and delete tasks
- RESTful API design
- Automatic database table creation on startup

## Tech Stack

- **Framework**: FastAPI
- **ORM**: SQLModel
- **Database**: PostgreSQL (with Neon support)
- **Authentication**: NextAuth with JWT tokens
- **Package Manager**: uv
- **API Documentation**: Automatic with Swagger UI and ReDoc

## Prerequisites

- Python 3.11 or above
- uv package manager
- PostgreSQL database (local or Neon)
- Better Auth secret key for JWT signing

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd todo-backend
   ```

2. Navigate to the backend directory:
   ```bash
   cd backend
   ```

3. Create and activate a virtual environment:
   ```bash
   uv venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

4. Install dependencies:
   ```bash
   uv pip install -e .
   ```

## Configuration

Create a `.env` file in the backend root directory with the following variables:

```env
BETTER_AUTH_SECRET=your-super-secret-key-here-that-is-at-least-32-characters-long
DATABASE_URL=postgresql://username:password@localhost:5432/todo_app
# For Neon: DATABASE_URL=postgresql://username:password@ep-xxx.us-east-1.aws.neon.tech/todo_app?sslmode=require
APP_ENV=development
DEBUG=true
```

The `BETTER_AUTH_SECRET` is used for signing and verifying JWT tokens. Make sure it's at least 32 characters long.

## Running the Application

1. Start the development server:
   ```bash
   uv run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
   ```

2. Access the API at `http://localhost:8000`
3. API documentation is available at `http://localhost:8000/docs` and `http://localhost:8000/redoc`

## API Usage

All API endpoints require a valid JWT token in the Authorization header. The JWT token is obtained through the NextAuth authentication flow on the frontend.

### Authentication Header
```bash
-H "Authorization: Bearer <jwt_token_here>"
```

### Create a Task
```bash
curl -X POST "http://localhost:8000/api/me/tasks" \
  -H "Authorization: Bearer <jwt_token_here>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Buy groceries",
    "description": "Milk, bread, eggs"
  }'
```

### Get All Tasks for a User
```bash
curl -X GET "http://localhost:8000/api/me/tasks" \
  -H "Authorization: Bearer <jwt_token_here>"
```

### Get a Specific Task
```bash
curl -X GET "http://localhost:8000/api/me/tasks/1" \
  -H "Authorization: Bearer <jwt_token_here>"
```

### Update a Task
```bash
curl -X PUT "http://localhost:8000/api/me/tasks/1" \
  -H "Authorization: Bearer <jwt_token_here>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Buy groceries - urgent",
    "description": "Milk, bread, eggs, fruits",
    "completed": true
  }'
```

### Toggle Task Completion
```bash
curl -X PATCH "http://localhost:8000/api/me/tasks/1/complete" \
  -H "Authorization: Bearer <jwt_token_here>"
```

### Delete a Task
```bash
curl -X DELETE "http://localhost:8000/api/me/tasks/1" \
  -H "Authorization: Bearer <jwt_token_here>"
```

## Project Structure

```
backend/
├── src/
│   ├── main.py              # Application entry point
│   ├── routers/
│   │   └── tasks.py         # Task-related API endpoints
│   ├── models/
│   │   └── task.py          # Task database model
│   ├── schemas/
│   │   └── task.py          # Pydantic schemas for validation
│   ├── db/
│   │   └── database.py      # Database connection and session management
│   └── services/
│       └── task_service.py  # Business logic for task operations
├── tests/
├── .env                     # Environment variables
├── .gitignore
├── pyproject.toml          # Project dependencies and metadata
└── README.md
```

## Development

- **Run tests**: `uv run pytest`
- **Format code**: `uv run black .`
- **Lint code**: `uv run flake8 .`
- **Run with auto-reload**: `uv run uvicorn src.main:app --reload`