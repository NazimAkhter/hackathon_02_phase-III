"""
MCP tool for updating task fields.

This tool modifies task fields (title, description, priority, due_date)
with partial update support and fuzzy matching.
"""

from typing import Optional
from datetime import date
from sqlmodel import Session, select
from difflib import SequenceMatcher

from ...database import get_session
from ...models.task import Task
from .schemas import ToolResponse


def _fuzzy_match_task(identifier: str, tasks: list) -> tuple[Optional[Task], list]:
    """
    Find best matching task by title using fuzzy matching.

    Args:
        identifier: Task title to search for
        tasks: List of Task objects to search

    Returns:
        tuple: (best_match_task or None, list of other close matches)
    """
    if not tasks:
        return None, []

    # Calculate similarity scores for all tasks
    matches = []
    for task in tasks:
        similarity = SequenceMatcher(None, identifier.lower(), task.title.lower()).ratio()
        matches.append((task, similarity))

    # Sort by similarity score (highest first)
    matches.sort(key=lambda x: x[1], reverse=True)

    best_match, best_score = matches[0]

    # If best match is very close (>0.7 similarity), return it
    if best_score > 0.7:
        # Also return other good matches (>0.5) for ambiguity detection
        other_matches = [task for task, score in matches[1:] if score > 0.5]
        return best_match, other_matches

    # If best match is moderate (0.4-0.7), it might be ambiguous
    if best_score > 0.4:
        return best_match, [task for task, score in matches[1:] if score > 0.4]

    # No good match found
    return None, []


async def update_task(
    user_id: str,
    task_identifier: str,
    title: Optional[str] = None,
    description: Optional[str] = None,
    priority: Optional[str] = None,
    due_date: Optional[date] = None
) -> dict:
    """
    Update task fields for the authenticated user.

    This tool implements partial updates - only specified fields are modified,
    others remain unchanged. Supports fuzzy matching by task title or exact
    match by task ID.

    Args:
        user_id: UUID of task owner (from JWT token)
        task_identifier: Task ID (as string) or task title for fuzzy matching
        title: New title (optional, only updates if provided)
        description: New description (optional, only updates if provided)
        priority: New priority level (optional: low/medium/high)
        due_date: New due date (optional)

    Returns:
        dict: ToolResponse with success status, updated task data, and message

    Example:
        >>> # Update due date only
        >>> result = await update_task(
        ...     user_id="abc-123",
        ...     task_identifier="buy groceries",
        ...     due_date=date(2026, 2, 1)
        ... )

        >>> # Update multiple fields
        >>> result = await update_task(
        ...     user_id="abc-123",
        ...     task_identifier="42",
        ...     title="Buy groceries and snacks",
        ...     priority="high"
        ... )
    """
    # Get database session
    session = next(get_session())

    try:
        task = None

        # Try to parse as task ID first
        try:
            task_id = int(task_identifier)
            # Query by ID with user_id filter for ownership validation
            statement = select(Task).where(
                Task.id == task_id,
                Task.user_id == user_id
            )
            task = session.exec(statement).first()

        except ValueError:
            # Not an ID, treat as title for fuzzy matching
            # Get all user's tasks
            statement = select(Task).where(Task.user_id == user_id)
            tasks = session.exec(statement).all()

            if not tasks:
                # T049: Handle no tasks
                response = ToolResponse(
                    success=False,
                    data=None,
                    message="You don't have any tasks to update."
                )
                return response.model_dump()

            # Fuzzy match by title
            task, other_matches = _fuzzy_match_task(task_identifier, tasks)

            if task and other_matches:
                # Ambiguous - multiple good matches
                match_titles = [f"'{task.title}'"] + [f"'{t.title}'" for t in other_matches[:2]]
                response = ToolResponse(
                    success=False,
                    data=None,
                    message=f"I found multiple tasks matching '{task_identifier}': {', '.join(match_titles)}. Can you be more specific?"
                )
                return response.model_dump()

        # T049: Handle task not found
        if not task:
            response = ToolResponse(
                success=False,
                data=None,
                message=f"I couldn't find a task matching '{task_identifier}'. Try 'show tasks' to see your list."
            )
            return response.model_dump()

        # T050: Partial update - only modify specified fields
        updated_fields = []

        if title is not None:
            task.title = title
            updated_fields.append("title")

        if description is not None:
            task.description = description
            updated_fields.append("description")

        if priority is not None:
            task.priority = priority
            updated_fields.append("priority")

        if due_date is not None:
            task.due_date = due_date
            updated_fields.append("due date")

        # Check if any fields were actually provided
        if not updated_fields:
            response = ToolResponse(
                success=False,
                data=None,
                message="No fields specified to update. Please tell me what you'd like to change."
            )
            return response.model_dump()

        # Save changes
        session.add(task)
        session.commit()
        session.refresh(task)

        # Build friendly message
        if len(updated_fields) == 1:
            field_text = updated_fields[0]
        elif len(updated_fields) == 2:
            field_text = f"{updated_fields[0]} and {updated_fields[1]}"
        else:
            field_text = ", ".join(updated_fields[:-1]) + f", and {updated_fields[-1]}"

        # Build success response
        response = ToolResponse(
            success=True,
            data={
                "task_id": str(task.id),
                "status": "complete" if task.completed else "incomplete",
                "title": task.title,
                "priority": task.priority,
                "due_date": task.due_date.isoformat() if task.due_date else None
            },
            message=f"✅ Updated {field_text} for '{task.title}'!"
        )

        return response.model_dump()

    except Exception as e:
        # Rollback on error
        session.rollback()

        # Return error response
        response = ToolResponse(
            success=False,
            data=None,
            message=f"Failed to update task: {str(e)}"
        )

        return response.model_dump()

    finally:
        session.close()
