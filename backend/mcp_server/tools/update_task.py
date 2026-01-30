"""
MCP Tool: update_task

Updates the title and/or description of an existing task.
"""

from datetime import datetime
from sqlmodel import select
from mcp_server.server import mcp
from src.db.database import get_db_session
from src.models.task import Task


@mcp.tool()
def update_task(
    user_id: str,
    task_id: int,
    title: str | None = None,
    description: str | None = None
) -> dict:
    """Update the title and/or description of an existing task.

    Args:
        user_id: The ID of the user who owns the task.
        task_id: The ID of the task to update.
        title: New title for the task (1-255 characters). Optional.
        description: New description for the task (max 1000 characters). Optional.

    Returns:
        A dictionary containing:
        - task_id: The ID of the updated task
        - status: Current status of the task ("pending" or "completed")
        - title: The (possibly updated) title
    """
    # Input validation
    if not user_id or not user_id.strip():
        return {
            "error": "validation_error",
            "message": "user_id is required and cannot be empty"
        }

    user_id = user_id.strip()

    if task_id is None or task_id < 1:
        return {
            "error": "validation_error",
            "message": "task_id must be a positive integer"
        }

    # Validate title if provided
    if title is not None:
        title = title.strip() if title.strip() else None
        if title and (len(title) < 1 or len(title) > 255):
            return {
                "error": "validation_error",
                "message": "title must be between 1 and 255 characters"
            }

    # Validate description if provided
    if description is not None:
        description = description.strip() if description.strip() else None
        if description and len(description) > 1000:
            return {
                "error": "validation_error",
                "message": "description must not exceed 1000 characters"
            }

    try:
        with get_db_session() as session:
            # Find task by user_id AND task_id (ownership validation)
            query = select(Task).where(
                Task.user_id == user_id,
                Task.id == task_id
            )
            task = session.exec(query).first()

            if not task:
                return {
                    "error": "not_found",
                    "message": f"Task with id {task_id} not found for user"
                }

            # Update fields if provided
            if title is not None:
                task.title = title
            if description is not None:
                task.description = description

            # Update timestamp
            task.updated_at = datetime.utcnow()

            # Flush to persist changes
            session.add(task)
            session.flush()

            # Return response
            return {
                "task_id": task.id,
                "status": "completed" if task.completed else "pending",
                "title": task.title
            }

    except Exception as e:
        return {
            "error": "database_error",
            "message": f"Failed to update task: {str(e)}"
        }
