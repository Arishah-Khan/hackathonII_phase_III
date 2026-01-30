from typing import List, Optional
from sqlmodel import Session, select
from src.models.task import Task, TaskBase
from src.schemas.task import TaskCreate, TaskUpdate, TaskResponse
from datetime import datetime, timedelta

class TaskService:
    """
    Service class for handling task-related business logic and CRUD operations.
    """

    @staticmethod
    def create_task(session: Session, user_id: str, task_create: TaskCreate) -> TaskResponse:
        """
        Create a new task for a user.
        """
        task = Task(
            user_id=user_id,
            title=task_create.title,
            description=task_create.description,
            completed=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        session.add(task)
        session.commit()
        session.refresh(task)

        return TaskResponse(
            id=task.id,
            user_id=task.user_id,
            title=task.title,
            description=task.description,
            completed=task.completed,
            created_at=task.created_at,
            updated_at=task.updated_at
        )

    @staticmethod
    def get_tasks_by_user_id(session: Session, user_id: str) -> List[TaskResponse]:
        """
        Get all tasks for a specific user.
        """
        statement = select(Task).where(Task.user_id == user_id)
        tasks = session.exec(statement).all()

        return [
            TaskResponse(
                id=task.id,
                user_id=task.user_id,
                title=task.title,
                description=task.description,
                completed=task.completed,
                created_at=task.created_at,
                updated_at=task.updated_at
            )
            for task in tasks
        ]

    @staticmethod
    def get_task_by_id(session: Session, user_id: str, task_id: int) -> Optional[TaskResponse]:
        """
        Get a specific task by user_id and task_id.
        """
        statement = select(Task).where(Task.user_id == user_id, Task.id == task_id)
        task = session.exec(statement).first()

        if task:
            return TaskResponse(
                id=task.id,
                user_id=task.user_id,
                title=task.title,
                description=task.description,
                completed=task.completed,
                created_at=task.created_at,
                updated_at=task.updated_at
            )
        return None

    @staticmethod
    def update_task(session: Session, user_id: str, task_id: int, task_update: TaskUpdate) -> Optional[TaskResponse]:
        """
        Update an existing task.
        """
        statement = select(Task).where(Task.user_id == user_id, Task.id == task_id)
        task = session.exec(statement).first()

        if not task:
            return None

        # Update fields if provided
        if task_update.title is not None:
            task.title = task_update.title
        if task_update.description is not None:
            task.description = task_update.description
        if task_update.completed is not None:
            task.completed = task_update.completed

        task.updated_at = datetime.utcnow()
        session.add(task)
        session.commit()
        session.refresh(task)

        return TaskResponse(
            id=task.id,
            user_id=task.user_id,
            title=task.title,
            description=task.description,
            completed=task.completed,
            created_at=task.created_at,
            updated_at=task.updated_at
        )

    @staticmethod
    def toggle_task_completion(session: Session, user_id: str, task_id: int) -> Optional[TaskResponse]:
        """
        Toggle the completion status of a task.
        """
        statement = select(Task).where(Task.user_id == user_id, Task.id == task_id)
        task = session.exec(statement).first()

        if not task:
            return None

        task.completed = not task.completed
        task.updated_at = datetime.utcnow()
        session.add(task)
        session.commit()
        session.refresh(task)

        return TaskResponse(
            id=task.id,
            user_id=task.user_id,
            title=task.title,
            description=task.description,
            completed=task.completed,
            created_at=task.created_at,
            updated_at=task.updated_at
        )

    @staticmethod
    def delete_task(session: Session, user_id: str, task_id: int) -> bool:
        """
        Delete a task by user_id and task_id.
        """
        statement = select(Task).where(Task.user_id == user_id, Task.id == task_id)
        task = session.exec(statement).first()

        if not task:
            return False

        session.delete(task)
        session.commit()
        return True

    @staticmethod
    def create_tasks_bulk(session: Session, user_id: str, tasks: List[TaskCreate]) -> List[TaskResponse]:
        """
        Create multiple tasks for a user (bulk insert).
        """
        created_tasks = []
        task_objects = []

        # Create all task objects first
        for task_create in tasks:
            task_obj = Task(
                user_id=user_id,
                title=task_create.title,
                description=task_create.description,
                completed=False,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            session.add(task_obj)
            task_objects.append(task_obj)

        # Commit all at once
        session.commit()

        # Refresh each task to get the assigned IDs
        for task_obj in task_objects:
            session.refresh(task_obj)
            created_tasks.append(TaskResponse(
                id=task_obj.id,
                user_id=task_obj.user_id,
                title=task_obj.title,
                description=task_obj.description,
                completed=task_obj.completed,
                created_at=task_obj.created_at,
                updated_at=task_obj.updated_at
            ))

        return created_tasks