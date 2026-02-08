"""
MCP tools for task management operations.

This module contains individual tool implementations that the AI agent
can invoke to perform CRUD operations on user tasks.

Available tools:
- add_task: Create a new task
- list_tasks: Retrieve user's tasks with optional filters
- complete_task: Mark a task as complete
- update_task: Modify task fields
- delete_task: Remove a task

All tools enforce user_id isolation - users can only access their own tasks.
"""

__all__ = [
    "add_task",
    "list_tasks",
    "complete_task",
    "update_task",
    "delete_task",
]
