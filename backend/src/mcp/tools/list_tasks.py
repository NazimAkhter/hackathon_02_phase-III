"""
MCP tool for listing user's tasks.

This tool retrieves tasks for the authenticated user with
optional filters for completion status and priority.
"""

from typing import Optional, List
from sqlmodel import Session, select

from ...database import get_session
from ...models.task import Task
from .schemas import ToolResponse


async def list_tasks(
    user_id: str,
    completed: Optional[bool] = None,
    priority: Optional[str] = None
) -> dict:
    """
    List tasks for the authenticated user with optional filters.

    This tool retrieves tasks filtered by user_id with optional
    filters for completion status and priority level.

    Args:
        user_id: UUID of task owner (from JWT token)
        completed: Optional filter for completed status (True/False/None for all)
        priority: Optional filter for priority level (low, medium, high)

    Returns:
        dict: ToolResponse with success status, array of tasks, and message

    Example:
        >>> result = await list_tasks(
        ...     user_id="abc-123",
        ...     completed=False
        ... )
        >>> print(len(result["data"]))
        3
    """
    # Get database session
    session = next(get_session())

    try:
        # Build query with user_id filter
        statement = select(Task).where(Task.user_id == user_id)

        # Apply optional completed filter
        if completed is not None:
            statement = statement.where(Task.completed == completed)

        # Apply optional priority filter
        if priority is not None:
            statement = statement.where(Task.priority == priority)

        # Order by creation date (newest first)
        statement = statement.order_by(Task.created_at.desc())

        # Execute query
        tasks = session.exec(statement).all()

        # Build task summaries for response
        task_list = [
            {
                "task_id": str(task.id),
                "status": "complete" if task.completed else "incomplete",
                "title": task.title,
                "priority": task.priority,
                "due_date": task.due_date.isoformat() if task.due_date else None
            }
            for task in tasks
        ]

        # Build message based on filters
        if completed is False:
            status_text = "incomplete"
        elif completed is True:
            status_text = "completed"
        else:
            status_text = ""

        priority_text = f" with {priority} priority" if priority else ""
        count = len(task_list)

        if count == 0:
            message = f"You don't have any {status_text}{priority_text} tasks yet."
        else:
            message = f"Retrieved {count} {status_text}{priority_text} task{'s' if count != 1 else ''}"

        # Build success response
        response = ToolResponse(
            success=True,
            data={"tasks": task_list, "count": count},  # Wrap list in dict
            message=message
        )

        return response.model_dump()

    except Exception as e:
        # Return error response
        response = ToolResponse(
            success=False,
            data=None,
            message=f"Failed to retrieve tasks: {str(e)}"
        )

        return response.model_dump()

    finally:
        session.close()
