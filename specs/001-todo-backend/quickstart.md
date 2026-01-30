# Quickstart: Todo Application Backend

## Prerequisites

- Python 3.11 or above
- uv package manager
- Neon PostgreSQL account (or local PostgreSQL instance)

## Setup

1. **Clone the repository** (if applicable):
   ```bash
   git clone <repository-url>
   cd <project-directory>
   ```

2. **Initialize the project with uv**:
   ```bash
   uv init
   # This creates pyproject.toml and sets up the project
   ```

3. **Create and activate virtual environment**:
   ```bash
   uv venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

4. **Install dependencies**:
   ```bash
   uv pip install fastapi sqlmodel python-dotenv psycopg2-binary uvicorn
   ```

5. **Set up environment variables**:
   Create a `.env` file in the project root:
   ```env
   DATABASE_URL=postgresql://username:password@localhost:5432/todo_app
   # For Neon: DATABASE_URL=postgresql://username:password@ep-xxx.us-east-1.aws.neon.tech/todo_app?sslmode=require
   APP_ENV=development
   DEBUG=true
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

## Running the Application

1. **Apply database migrations** (the application should auto-create tables on startup):
   ```bash
   uv run python -m src.db.database
   ```

2. **Start the development server**:
   ```bash
   uv run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
   ```

3. **Access the API**:
   - API documentation: http://localhost:8000/docs
   - Alternative docs: http://localhost:8000/redoc

## API Usage Examples

### Create a Task
```bash
curl -X POST "http://localhost:8000/api/user123/tasks" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Buy groceries",
    "description": "Milk, bread, eggs"
  }'
```

### Get All Tasks for a User
```bash
curl -X GET "http://localhost:8000/api/user123/tasks"
```

### Get a Specific Task
```bash
curl -X GET "http://localhost:8000/api/user123/tasks/1"
```

### Update a Task
```bash
curl -X PUT "http://localhost:8000/api/user123/tasks/1" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Buy groceries - urgent",
    "description": "Milk, bread, eggs, fruits",
    "completed": true
  }'
```

### Toggle Task Completion
```bash
curl -X PATCH "http://localhost:8000/api/user123/tasks/1/complete"
```

### Delete a Task
```bash
curl -X DELETE "http://localhost:8000/api/user123/tasks/1"
```

## Development Commands

- **Run tests**: `uv run pytest`
- **Format code**: `uv run black .`
- **Lint code**: `uv run flake8 .`
- **Run with auto-reload**: `uv run uvicorn src.main:app --reload`

## Environment Configuration

The application uses the following environment variables:

- `DATABASE_URL`: PostgreSQL connection string
- `APP_ENV`: Application environment (development, staging, production)
- `DEBUG`: Enable/disable debug mode (true/false)