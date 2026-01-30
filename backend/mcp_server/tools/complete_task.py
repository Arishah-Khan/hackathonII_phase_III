"""
MCP Tool: complete_task

Marks a task as completed.
"""

from datetime import datetime
from sqlmodel import select
from mcp_server.server import mcp
from src.db.database import get_db_session
from src.models.task import Task


@mcp.tool()
def complete_task(user_id: str, task_id: int) -> dict:
    """Mark a task as completed.

    Args:
        user_id: The ID of the user who owns the task.
        task_id: The ID of the task to mark as completed.

    Returns:
        A dictionary containing:
        - task_id: The ID of the completed task
        - status: Always "completed" after this operation
        - title: The title of the completed task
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

            # Mark as completed (idempotent - already completed stays completed)
            task.completed = True
            task.updated_at = datetime.utcnow()

            # Flush to persist changes
            session.add(task)
            session.flush()

            # Return response
            return {
                "task_id": task.id,
                "status": "completed",
                "title": task.title
            }

    except Exception as e:
        return {
            "error": "database_error",
            "message": f"Failed to complete task: {str(e)}"
        }
