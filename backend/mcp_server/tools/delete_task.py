"""
MCP Tool: delete_task

Permanently deletes a task.
"""

from sqlmodel import select
from mcp_server.server import mcp
from src.db.database import get_db_session
from src.models.task import Task


@mcp.tool()
def delete_task(user_id: str, task_id: int) -> dict:
    """Permanently delete a task.

    Args:
        user_id: The ID of the user who owns the task.
        task_id: The ID of the task to delete.

    Returns:
        A dictionary containing:
        - task_id: The ID of the deleted task
        - status: Status of the task before deletion
        - title: Title of the deleted task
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

            # Capture task details before deletion for response
            response = {
                "task_id": task.id,
                "status": "completed" if task.completed else "pending",
                "title": task.title
            }

            # Delete the task
            session.delete(task)
            session.flush()

            return response

    except Exception as e:
        return {
            "error": "database_error",
            "message": f"Failed to delete task: {str(e)}"
        }
