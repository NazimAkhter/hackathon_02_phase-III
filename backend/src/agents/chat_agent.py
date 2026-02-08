"""
OpenAI chat agent for task management.

This module configures the Agent with MCP tools and provides the message
processing function for the chat API endpoint.
"""

from typing import List, Dict, Any

from ..config import settings
from ..mcp.tools.add_task import add_task
from ..mcp.tools.list_tasks import list_tasks
from ..mcp.tools.complete_task import complete_task
from ..mcp.tools.update_task import update_task
from ..mcp.tools.delete_task import delete_task
from .prompts import DEFAULT_PROMPT
from .agent import Agent


# Initialize Agent with OpenAI configuration from settings
agent = Agent(
    api_key=settings.OPENAI_API_KEY,
    model=settings.AGENT_MODEL,
    temperature=settings.AGENT_TEMPERATURE
)


# Define tool schemas for OpenAI function calling
TOOL_SCHEMAS = {
    "add_task": {
        "type": "function",
        "function": {
            "name": "add_task",
            "description": "Create a new task for the user",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Task title or description (required)"
                    },
                    "description": {
                        "type": "string",
                        "description": "Optional detailed description of the task"
                    },
                    "priority": {
                        "type": "string",
                        "enum": ["low", "medium", "high"],
                        "description": "Optional priority level (low, medium, or high)"
                    },
                    "due_date": {
                        "type": "string",
                        "format": "date",
                        "description": "Optional due date in YYYY-MM-DD format"
                    }
                },
                "required": ["title"]
            }
        }
    },
    "list_tasks": {
        "type": "function",
        "function": {
            "name": "list_tasks",
            "description": "Retrieve user's tasks with optional filters",
            "parameters": {
                "type": "object",
                "properties": {
                    "completed": {
                        "type": "boolean",
                        "description": "Filter by completion status (true for completed, false for incomplete, omit for all)"
                    },
                    "priority": {
                        "type": "string",
                        "enum": ["low", "medium", "high"],
                        "description": "Filter by priority level"
                    }
                },
                "required": []
            }
        }
    },
    "complete_task": {
        "type": "function",
        "function": {
            "name": "complete_task",
            "description": "Mark a task as complete by task ID or title. Supports fuzzy matching by task title.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_identifier": {
                        "type": "string",
                        "description": "Task ID (as string) or task title/description for fuzzy matching. Examples: '42' or 'buy groceries'"
                    }
                },
                "required": ["task_identifier"]
            }
        }
    },
    "update_task": {
        "type": "function",
        "function": {
            "name": "update_task",
            "description": "Update task fields (title, description, priority, due_date). Only specified fields are modified (partial update). Supports fuzzy matching by task title.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_identifier": {
                        "type": "string",
                        "description": "Task ID (as string) or task title for fuzzy matching. Examples: '42' or 'buy groceries'"
                    },
                    "title": {
                        "type": "string",
                        "description": "New task title (optional, only updates if provided)"
                    },
                    "description": {
                        "type": "string",
                        "description": "New detailed description (optional, only updates if provided)"
                    },
                    "priority": {
                        "type": "string",
                        "enum": ["low", "medium", "high"],
                        "description": "New priority level (optional, only updates if provided)"
                    },
                    "due_date": {
                        "type": "string",
                        "format": "date",
                        "description": "New due date in YYYY-MM-DD format (optional, only updates if provided)"
                    }
                },
                "required": ["task_identifier"]
            }
        }
    },
    "delete_task": {
        "type": "function",
        "function": {
            "name": "delete_task",
            "description": "Permanently delete a task by task ID or title. Use with caution - deletion cannot be undone. Supports fuzzy matching by task title.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_identifier": {
                        "type": "string",
                        "description": "Task ID (as string) or task title for fuzzy matching. Examples: '42' or 'buy groceries'"
                    }
                },
                "required": ["task_identifier"]
            }
        }
    }
}

# Register all MCP tools with the agent
agent.register_tool("add_task", add_task, TOOL_SCHEMAS["add_task"])
agent.register_tool("list_tasks", list_tasks, TOOL_SCHEMAS["list_tasks"])
agent.register_tool("complete_task", complete_task, TOOL_SCHEMAS["complete_task"])
agent.register_tool("update_task", update_task, TOOL_SCHEMAS["update_task"])
agent.register_tool("delete_task", delete_task, TOOL_SCHEMAS["delete_task"])


async def process_message(
    user_id: str,
    conversation_history: List[Dict[str, str]],
    new_message: str
) -> Dict[str, Any]:
    """
    Process user message with OpenAI agent and execute MCP tools.

    This function delegates to the Agent class which handles:
    1. Prepare messages (system prompt + history + new message)
    2. Call OpenAI API with function calling enabled
    3. Execute any tool calls requested by the AI
    4. Get final AI response with tool results

    Args:
        user_id: UUID of authenticated user (for tool calls)
        conversation_history: List of previous messages [{"role": "user/assistant", "content": "..."}]
        new_message: New user message to process

    Returns:
        dict: {
            "content": str,           # AI response text
            "tool_calls": list,       # List of tool invocations made
            "role": "assistant"
        }

    Example:
        >>> result = await process_message(
        ...     user_id="abc-123",
        ...     conversation_history=[],
        ...     new_message="Add task to buy groceries"
        ... )
        >>> print(result["content"])
        ✅ I've added 'buy groceries' to your tasks.
    """
    # Delegate to Agent class for processing
    return await agent.process_message(
        system_prompt=DEFAULT_PROMPT,
        conversation_history=conversation_history,
        new_message=new_message,
        user_id=user_id
    )
