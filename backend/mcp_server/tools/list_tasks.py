"""
MCP Tool: list_tasks

Retrieves tasks for a user with optional status filter.
"""

from sqlmodel import select
from mcp_server.server import mcp
from src.db.database import get_db_session
from src.models.task import Task


@mcp.tool()
def list_tasks(user_id: str, status: str = "all") -> dict:
    """Retrieve tasks for a user with optional status filter.

    Args:
        user_id: The ID of the user whose tasks to retrieve.
        status: Filter tasks by status. Options: "all", "pending", "completed". Default: "all".

    Returns:
        A dictionary containing:
        - tasks: Array of task objects with task_id, status, and title
        - count: Number of tasks returned
    """
    # Input validation
    if not user_id or not user_id.strip():
        return {
            "error": "validation_error",
            "message": "user_id is required and cannot be empty"
        }

    user_id = user_id.strip()

    # Validate status filter
    valid_statuses = ["all", "pending", "completed"]
    if status not in valid_statuses:
        return {
            "error": "validation_error",
            "message": f"Invalid status filter. Must be one of: {', '.join(valid_statuses)}"
        }

    try:
        with get_db_session() as session:
            # Build query with user_id filter
            query = select(Task).where(Task.user_id == user_id)

            # Apply status filter
            if status == "pending":
                query = query.where(Task.completed == False)  # noqa: E712
            elif status == "completed":
                query = query.where(Task.completed == True)  # noqa: E712
            # "all" means no additional filter

            # Execute query
            tasks = session.exec(query).all()

            # Build response
            task_list = [
                {
                    "task_id": task.id,
                    "status": "completed" if task.completed else "pending",
                    "title": task.title
                }
                for task in tasks
            ]

            return {
                "tasks": task_list,
                "count": len(task_list)
            }

    except Exception as e:
        return {
            "error": "database_error",
            "message": f"Failed to retrieve tasks: {str(e)}"
        }
