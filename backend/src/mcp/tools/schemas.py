"""
Pydantic schemas for MCP tool responses.

These schemas define the structure of responses returned by MCP tools
to ensure consistency and type safety across all tool invocations.
"""

from pydantic import BaseModel, Field
from typing import Any, Dict, Optional


class ToolResponse(BaseModel):
    """
    Standard response format for all MCP tool invocations.

    All MCP tools return this consistent structure to the AI agent,
    making it easy to parse results and provide user feedback.

    Attributes:
        success: Whether the tool operation succeeded (true) or failed (false)
        data: Tool-specific result data (varies by tool)
        message: Human-readable confirmation or error message
    """

    success: bool = Field(
        ...,
        description="Whether the tool operation succeeded"
    )

    data: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Tool-specific result data (format depends on tool)"
    )

    message: str = Field(
        ...,
        description="Human-readable confirmation or error message for AI to relay to user"
    )

    class Config:
        """Pydantic configuration."""
        json_schema_extra = {
            "examples": [
                {
                    "success": True,
                    "data": {
                        "task_id": "abc-123",
                        "status": "incomplete",
                        "title": "buy groceries"
                    },
                    "message": "Task 'buy groceries' created successfully"
                },
                {
                    "success": False,
                    "data": None,
                    "message": "Task not found or you don't have permission to access it"
                }
            ]
        }


class TaskData(BaseModel):
    """
    Task data structure returned by MCP tools.

    This is the standard format for task_id, status, and title
    returned in ToolResponse.data for task-related operations.
    """

    task_id: str = Field(
        ...,
        description="Task identifier (UUID or integer as string)"
    )

    status: str = Field(
        ...,
        description="Task completion status: 'incomplete' or 'complete'"
    )

    title: str = Field(
        ...,
        description="Task title/description"
    )

    class Config:
        """Pydantic configuration."""
        json_schema_extra = {
            "example": {
                "task_id": "123",
                "status": "incomplete",
                "title": "buy groceries"
            }
        }
