"""
MCP tool for deleting tasks.

This tool removes tasks from the database with ownership validation,
fuzzy matching, and safety checks for ambiguous commands.
"""

from typing import Optional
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


async def delete_task(
    user_id: str,
    task_identifier: str,
    confirm: bool = False
) -> dict:
    """
    Delete a task for the authenticated user.

    This tool permanently removes a task from the database. Supports
    fuzzy matching by title and requires implicit confirmation for
    ambiguous matches.

    Args:
        user_id: UUID of task owner (from JWT token)
        task_identifier: Task ID (as string) or task title for fuzzy matching
        confirm: Internal flag for handling ambiguous matches (not exposed to AI)

    Returns:
        dict: ToolResponse with success status, deleted task data, and message

    Example:
        >>> result = await delete_task(
        ...     user_id="abc-123",
        ...     task_identifier="buy groceries"
        ... )
        >>> print(result["message"])
        ✅ Deleted task 'buy groceries'

        >>> # By ID
        >>> result = await delete_task(
        ...     user_id="abc-123",
        ...     task_identifier="42"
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
                # T054: Handle no tasks
                response = ToolResponse(
                    success=False,
                    data=None,
                    message="You don't have any tasks to delete."
                )
                return response.model_dump()

            # Fuzzy match by title
            task, other_matches = _fuzzy_match_task(task_identifier, tasks)

            # T053: Handle ambiguous matches - ask for confirmation
            if task and other_matches:
                # Multiple good matches - ask user to be more specific
                match_titles = [f"'{task.title}'"] + [f"'{t.title}'" for t in other_matches[:2]]
                response = ToolResponse(
                    success=False,
                    data=None,
                    message=f"I found multiple tasks matching '{task_identifier}': {', '.join(match_titles)}. Which one would you like to delete? Please be more specific."
                )
                return response.model_dump()

        # T054: Handle task not found
        if not task:
            response = ToolResponse(
                success=False,
                data=None,
                message=f"I couldn't find a task matching '{task_identifier}'. Try 'show tasks' to see your list."
            )
            return response.model_dump()

        # Store task info before deletion (for response message)
        task_title = task.title
        task_id_str = str(task.id)

        # Delete the task
        session.delete(task)
        session.commit()

        # Build success response
        response = ToolResponse(
            success=True,
            data={
                "task_id": task_id_str,
                "title": task_title
            },
            message=f"✅ Deleted task '{task_title}'"
        )

        return response.model_dump()

    except Exception as e:
        # Rollback on error
        session.rollback()

        # Return error response
        response = ToolResponse(
            success=False,
            data=None,
            message=f"Failed to delete task: {str(e)}"
        )

        return response.model_dump()

    finally:
        session.close()
