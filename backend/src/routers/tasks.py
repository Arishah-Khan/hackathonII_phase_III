from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from typing import List
from src.db.database import get_session
from src.services.task_service import TaskService
from src.schemas.task import TaskCreate, TaskUpdate, TaskResponse
from src.dependencies.auth import get_current_user_id

# Create router with prefix that will be prepended by main app with user_id
router = APIRouter()

@router.get("/tasks", response_model=List[TaskResponse], tags=["tasks"])
def list_tasks(session: Session = Depends(get_session), jwt_user_id: str = Depends(get_current_user_id)):
    """
    Get all tasks for the authenticated user.
    The user_id from the path is ignored; the authenticated user's ID is used instead.
    """
    tasks = TaskService.get_tasks_by_user_id(session, jwt_user_id)
    return tasks

@router.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED, tags=["tasks"])
def create_task(task_create: TaskCreate, session: Session = Depends(get_session), jwt_user_id: str = Depends(get_current_user_id)):
    """
    Create a new task for the authenticated user.
    The user_id from the path is ignored; the authenticated user's ID is used instead.
    """
    # Validate required fields during task creation (already handled by Pydantic)
    if not task_create.title or len(task_create.title.strip()) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Title is required"
        )

    task = TaskService.create_task(session, jwt_user_id, task_create)
    return task

@router.get("/tasks/{task_id}", response_model=TaskResponse, tags=["tasks"])
def get_task(task_id: int, session: Session = Depends(get_session), jwt_user_id: str = Depends(get_current_user_id)):
    """
    Get a specific task by ID for the authenticated user.
    The user_id from the path is ignored; the authenticated user's ID is used instead.
    """
    task = TaskService.get_task_by_id(session, jwt_user_id, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found or does not belong to authenticated user"
        )
    return task

@router.put("/tasks/{task_id}", response_model=TaskResponse, tags=["tasks"])
def update_task(task_id: int, task_update: TaskUpdate, session: Session = Depends(get_session), jwt_user_id: str = Depends(get_current_user_id)):
    """
    Update an existing task for the authenticated user.
    The user_id from the path is ignored; the authenticated user's ID is used instead.
    """
    task = TaskService.update_task(session, jwt_user_id, task_id, task_update)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found or does not belong to authenticated user"
        )
    return task

@router.delete("/tasks/{task_id}", tags=["tasks"])
def delete_task(task_id: int, session: Session = Depends(get_session), jwt_user_id: str = Depends(get_current_user_id)):
    """
    Delete a specific task for the authenticated user.
    The user_id from the path is ignored; the authenticated user's ID is used instead.
    """
    success = TaskService.delete_task(session, jwt_user_id, task_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found or does not belong to authenticated user"
        )
    return {"message": "Task deleted successfully"}

@router.patch("/tasks/{task_id}/complete", response_model=TaskResponse, tags=["tasks"])
def toggle_task_completion(task_id: int, session: Session = Depends(get_session), jwt_user_id: str = Depends(get_current_user_id)):
    """
    Toggle the completion status of a task for the authenticated user.
    The user_id from the path is ignored; the authenticated user's ID is used instead.
    """
    task = TaskService.toggle_task_completion(session, jwt_user_id, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found or does not belong to authenticated user"
        )
    return task

@router.post(
    "/tasks/bulk",
    response_model=List[TaskResponse],
    status_code=status.HTTP_201_CREATED,
    tags=["tasks"]
)
def create_tasks_bulk(
    tasks: List[TaskCreate],
    session: Session = Depends(get_session),
    jwt_user_id: str = Depends(get_current_user_id)
):
    """
    Create multiple tasks for the authenticated user (bulk insert).
    The user_id from the path is ignored; the authenticated user's ID is used instead.
    """
    if not tasks or len(tasks) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Task list cannot be empty"
        )

    created_tasks = TaskService.create_tasks_bulk(
        session=session,
        user_id=jwt_user_id,
        tasks=tasks
    )

    return created_tasks
