# Data Model: Todo Application Backend

## Task Entity

**Entity Name**: Task

**Fields**:
- `id`: Primary Key (UUID or Integer, auto-generated)
- `user_id`: String or UUID (foreign key reference to user, indexed for performance)
- `title`: String (required, max length 255)
- `description`: Optional String (nullable, max length 1000)
- `completed`: Boolean (default False)
- `created_at`: DateTime (auto-populated on creation)
- `updated_at`: DateTime (auto-populated on update)

**Validation Rules**:
- `title` is required and must be between 1-255 characters
- `description` is optional and limited to 1000 characters if provided
- `completed` defaults to False if not specified
- `user_id` must exist in the system (referential integrity)
- `created_at` and `updated_at` are automatically managed by the system

**Relationships**:
- One user to many tasks (user_id foreign key references users table conceptually)
- Each task belongs to exactly one user

**State Transitions**:
- New task: `completed = False` by default
- Task completion: `completed` changes from `False` to `True`
- Task reversion: `completed` changes from `True` to `False`
- Task deletion: record is removed from database

## User Conceptual Entity

**Entity Name**: User (Conceptual - referenced by user_id)

**Fields**:
- `user_id`: String or UUID (unique identifier for grouping tasks)

**Relationships**:
- One user to many tasks
- User is identified by user_id in the path parameters of API endpoints

## Database Schema

**Table Name**: tasks

**Indexes**:
- Primary key on `id`
- Index on `user_id` for efficient querying by user
- Composite index on `(user_id, completed)` for efficient filtering

**Constraints**:
- NOT NULL constraints on `id`, `user_id`, `title`, `completed`, `created_at`, `updated_at`
- CHECK constraint on `completed` to ensure BOOLEAN values
- Foreign key constraint conceptually linking `user_id` to users table (if implemented)

## Data Access Patterns

**Queries**:
- Retrieve all tasks for a user: `SELECT * FROM tasks WHERE user_id = ?`
- Retrieve specific task: `SELECT * FROM tasks WHERE user_id = ? AND id = ?`
- Update task: `UPDATE tasks SET title = ?, description = ?, completed = ?, updated_at = ? WHERE user_id = ? AND id = ?`
- Delete task: `DELETE FROM tasks WHERE user_id = ? AND id = ?`
- Create task: `INSERT INTO tasks (user_id, title, description, completed, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)`