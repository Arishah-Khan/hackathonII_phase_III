"""
MCP Tool: add_task

Creates a new task for a user.
"""

from datetime import datetime
from mcp_server.server import mcp
from src.db.database import get_db_session
from src.models.task import Task


@mcp.tool()
def add_task(user_id: str, title: str, description: str | None = None) -> dict:
    """Create a new task for a user.

    Args:
        user_id: The ID of the user who owns the task.
        title: The title of the task (required, 1-255 characters).
        description: Optional description of the task (max 1000 characters).

    Returns:
        A dictionary containing:
        - task_id: The unique identifier of the created task
        - status: Always "pending" for newly created tasks
        - title: The title of the created task
    """
    # Input validation
    if not user_id or not user_id.strip():
        return {
            "error": "validation_error",
            "message": "user_id is required and cannot be empty"
        }

    if not title or not title.strip():
        return {
            "error": "validation_error",
            "message": "title is required and cannot be empty"
        }

    title = title.strip()
    if len(title) < 1 or len(title) > 255:
        return {
            "error": "validation_error",
            "message": "title must be between 1 and 255 characters"
        }

    if description is not None:
        description = description.strip() if description.strip() else None
        if description and len(description) > 1000:
            return {
                "error": "validation_error",
                "message": "description must not exceed 1000 characters"
            }

    try:
        with get_db_session() as session:
            # Create new task
            task = Task(
                user_id=user_id.strip(),
                title=title,
                description=description,
                completed=False,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )
            session.add(task)
            session.flush()  # Flush to get the task ID

            # Return response
            return {
                "task_id": task.id,
                "status": "pending",
                "title": task.title
            }

    except Exception as e:
        return {
            "error": "database_error",
            "message": f"Failed to create task: {str(e)}"
        }
