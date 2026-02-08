"""
MCP tool for marking tasks as complete.

This tool updates a task's completed status to true with ownership
validation and fuzzy matching support.
"""

from typing import Optional
from sqlmodel import Session, select
from difflib import SequenceMatcher

from ...database import get_session
from ...models.task import Task
from .schemas import ToolResponse


def _fuzzy_match_task(title: str, tasks: list) -> tuple[Optional[Task], list]:
    """
    Find best matching task by title using fuzzy matching.

    Args:
        title: Task title to search for
        tasks: List of Task objects to search

    Returns:
        tuple: (best_match_task or None, list of other close matches)
    """
    if not tasks:
        return None, []

    # Calculate similarity scores for all tasks
    matches = []
    for task in tasks:
        similarity = SequenceMatcher(None, title.lower(), task.title.lower()).ratio()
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


async def complete_task(
    user_id: str,
    task_identifier: str
) -> dict:
    """
    Mark a task as complete for the authenticated user.

    This tool finds a task by ID or fuzzy-matched title and updates
    its completed status to true. Includes ownership validation and
    handles edge cases (not found, already completed, ambiguous matches).

    Args:
        user_id: UUID of task owner (from JWT token)
        task_identifier: Task ID (integer) or task title/description for fuzzy matching

    Returns:
        dict: ToolResponse with success status, task data, and message

    Example:
        >>> # By ID
        >>> result = await complete_task(
        ...     user_id="abc-123",
        ...     task_identifier="42"
        ... )

        >>> # By fuzzy-matched title
        >>> result = await complete_task(
        ...     user_id="abc-123",
        ...     task_identifier="buy groceries"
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
            # Not an ID, treat as title for fuzzy matching (T039)
            # Get all user's incomplete tasks
            statement = select(Task).where(
                Task.user_id == user_id,
                Task.completed == False
            )
            tasks = session.exec(statement).all()

            if not tasks:
                # T040: Handle no incomplete tasks
                response = ToolResponse(
                    success=False,
                    data=None,
                    message="You don't have any incomplete tasks to mark as complete."
                )
                return response.model_dump()

            # Fuzzy match by title
            task, other_matches = _fuzzy_match_task(task_identifier, tasks)

            if task and other_matches:
                # Ambiguous - multiple good matches (T039)
                match_titles = [f"'{task.title}'"] + [f"'{t.title}'" for t in other_matches[:2]]
                response = ToolResponse(
                    success=False,
                    data=None,
                    message=f"I found multiple tasks matching '{task_identifier}': {', '.join(match_titles)}. Can you be more specific?"
                )
                return response.model_dump()

        # T040: Handle task not found
        if not task:
            response = ToolResponse(
                success=False,
                data=None,
                message=f"I couldn't find a task matching '{task_identifier}'. Try 'show tasks' to see your list."
            )
            return response.model_dump()

        # T041: Handle already completed task
        if task.completed:
            response = ToolResponse(
                success=False,
                data=None,
                message=f"The task '{task.title}' is already marked as complete! 🎉"
            )
            return response.model_dump()

        # Mark task as complete
        task.completed = True
        session.add(task)
        session.commit()
        session.refresh(task)

        # Build success response
        response = ToolResponse(
            success=True,
            data={
                "task_id": str(task.id),
                "status": "complete",
                "title": task.title
            },
            message=f"✅ Marked '{task.title}' as complete! Great job!"
        )

        return response.model_dump()

    except Exception as e:
        # Rollback on error
        session.rollback()

        # Return error response
        response = ToolResponse(
            success=False,
            data=None,
            message=f"Failed to complete task: {str(e)}"
        )

        return response.model_dump()

    finally:
        session.close()
