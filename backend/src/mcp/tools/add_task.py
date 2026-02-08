"""
MCP tool for adding a new task.

This tool creates a new task for the authenticated user with
natural language input parsing for due dates and priorities.
"""

from datetime import date
from typing import Optional
from sqlmodel import Session

from ...database import get_session
from ...models.task import Task
from .schemas import ToolResponse


async def add_task(
    user_id: str,
    title: str,
    description: Optional[str] = None,
    priority: Optional[str] = None,
    due_date: Optional[date] = None
) -> dict:
    """
    Add a new task for the authenticated user.

    This tool creates a task with the provided details. The AI agent
    extracts parameters from natural language user input.

    Args:
        user_id: UUID of task owner (from JWT token)
        title: Task title/description (required)
        description: Optional detailed description
        priority: Optional priority level (low, medium, high)
        due_date: Optional due date

    Returns:
        dict: ToolResponse with success status, task data, and message

    Example:
        >>> result = await add_task(
        ...     user_id="abc-123",
        ...     title="buy groceries",
        ...     due_date=date(2026, 1, 30)
        ... )
        >>> print(result["message"])
        Task 'buy groceries' created successfully
    """
    # Get database session
    session = next(get_session())

    try:
        # Create task instance
        task = Task(
            user_id=user_id,
            title=title,
            description=description,
            priority=priority,
            due_date=due_date,
            completed=False
        )

        # Persist to database
        session.add(task)
        session.commit()
        session.refresh(task)

        # Build success response
        response = ToolResponse(
            success=True,
            data={
                "task_id": str(task.id),
                "status": "incomplete",
                "title": task.title
            },
            message=f"Task '{task.title}' created successfully"
        )

        return response.model_dump()

    except Exception as e:
        # Rollback on error
        session.rollback()

        # Return error response
        response = ToolResponse(
            success=False,
            data=None,
            message=f"Failed to create task: {str(e)}"
        )

        return response.model_dump()

    finally:
        session.close()
