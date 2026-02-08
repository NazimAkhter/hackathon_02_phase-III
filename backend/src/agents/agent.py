"""
Agent class for OpenAI-powered chatbot functionality.

This module provides an Agent abstraction that encapsulates the OpenAI client
and manages tool registration, execution, and conversation processing.
"""

import logging
from openai import OpenAI, AuthenticationError, RateLimitError, APIError
from typing import List, Dict, Any, Optional, Callable, Awaitable
from datetime import date
import json
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_sleep_log
)


# Create logger for this module
logger = logging.getLogger(__name__)


class Agent:
    """
    OpenAI-powered agent with tool calling capabilities.

    This class provides a clean abstraction over the OpenAI API for building
    conversational agents with function calling (MCP tools).

    Features:
    - Tool registration with automatic schema management
    - Message processing with conversation history
    - Automatic tool execution and response generation
    - Structured response format with tool call metadata

    Example:
        >>> agent = Agent(
        ...     api_key="sk-...",
        ...     model="gpt-3.5-turbo",
        ...     temperature=0.7
        ... )
        >>> agent.register_tool("add_task", add_task_handler, tool_schema)
        >>> response = await agent.process_message(
        ...     system_prompt="You are a helpful assistant",
        ...     conversation_history=[],
        ...     new_message="Add task to buy groceries",
        ...     user_id="user-123"
        ... )
    """

    def __init__(
        self,
        api_key: str,
        model: str = "gpt-3.5-turbo",
        temperature: float = 0.7
    ):
        """
        Initialize the Agent with OpenAI configuration.

        Args:
            api_key: OpenAI API key
            model: OpenAI model to use (default: gpt-3.5-turbo)
            temperature: Response randomness 0-1 (default: 0.7)
        """
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.temperature = temperature
        self.tools: List[Dict[str, Any]] = []
        self.tool_handlers: Dict[str, Callable] = {}

    def register_tool(
        self,
        name: str,
        handler: Callable[..., Awaitable[Dict[str, Any]]],
        schema: Dict[str, Any]
    ) -> None:
        """
        Register a tool (MCP function) with the agent.

        Tools are functions the AI can call to perform actions. Each tool
        needs a handler function and an OpenAI-compatible JSON schema.

        Args:
            name: Tool name (must match schema function name)
            handler: Async function that executes the tool
            schema: OpenAI function calling schema (type, function with name, description, parameters)

        Example:
            >>> async def add_task_handler(user_id: str, title: str, **kwargs):
            ...     return {"success": True, "data": {...}}
            >>>
            >>> schema = {
            ...     "type": "function",
            ...     "function": {
            ...         "name": "add_task",
            ...         "description": "Create a new task",
            ...         "parameters": {...}
            ...     }
            ... }
            >>> agent.register_tool("add_task", add_task_handler, schema)
        """
        self.tools.append(schema)
        self.tool_handlers[name] = handler

    @retry(
        retry=retry_if_exception_type((RateLimitError, APIError)),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        reraise=True
    )
    def _call_openai_with_retry(
        self,
        messages: List[Dict[str, Any]],
        tools: Optional[List[Dict[str, Any]]] = None
    ):
        """
        Call OpenAI API with automatic retry on transient failures.

        This method uses exponential backoff to retry on:
        - RateLimitError: API rate limit exceeded (429)
        - APIError: OpenAI server-side errors (500, 503, etc.)

        Does NOT retry on:
        - AuthenticationError: Invalid API key (permanent failure)
        - ValueError: Validation errors (permanent failure)

        Retry configuration:
        - Max attempts: 3 (initial + 2 retries)
        - Backoff: exponential (1s, 2s, 4s, max 10s)
        - Logging: warns before each retry attempt

        Args:
            messages: Message array for OpenAI API
            tools: Optional tool schemas for function calling

        Returns:
            OpenAI ChatCompletion response object

        Raises:
            AuthenticationError: Invalid API key (no retry)
            RateLimitError: Rate limit exceeded after all retries
            APIError: API error after all retries
        """
        return self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
            tools=tools if tools else None,
            tool_choice="auto" if tools else None
        )

    async def process_message(
        self,
        system_prompt: str,
        conversation_history: List[Dict[str, str]],
        new_message: str,
        user_id: str
    ) -> Dict[str, Any]:
        """
        Process a user message through the AI agent with tool calling.

        This method orchestrates the complete conversation cycle:
        1. Build message array with system prompt, history, and new message
        2. Call OpenAI API with registered tools
        3. Execute any tool calls requested by the AI
        4. Get final AI response incorporating tool results

        Args:
            system_prompt: System instructions for the AI
            conversation_history: Previous messages [{"role": "user/assistant", "content": "..."}]
            new_message: New user message to process
            user_id: User ID to pass to tool handlers

        Returns:
            dict: {
                "content": str,           # AI response text
                "tool_calls": list,       # List of tool invocations with results
                "role": "assistant"
            }

        Raises:
            ValueError: User-facing errors (authentication, rate limit, validation)
            Exception: Unexpected errors

        Example:
            >>> response = await agent.process_message(
            ...     system_prompt="You are a helpful assistant",
            ...     conversation_history=[
            ...         {"role": "user", "content": "Hello"},
            ...         {"role": "assistant", "content": "Hi! How can I help?"}
            ...     ],
            ...     new_message="Add task to buy groceries",
            ...     user_id="user-123"
            ... )
            >>> print(response["content"])
            ✅ I've added 'buy groceries' to your tasks.
        """
        # Build messages array
        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(conversation_history)
        messages.append({"role": "user", "content": new_message})

        # Log OpenAI API call
        logger.info(
            f"Calling OpenAI API: model={self.model}, "
            f"messages={len(messages)}, user_id={user_id}"
        )

        try:
            # Call OpenAI API with registered tools (with automatic retry)
            response = self._call_openai_with_retry(
                messages=messages,
                tools=self.tools if self.tools else None
            )

            # Validate response
            if not response or not response.choices:
                logger.error("OpenAI returned empty response")
                raise ValueError(
                    "AI service returned an empty response. Please try again."
                )

            # Get AI response
            assistant_message = response.choices[0].message

            # Validate assistant message
            if not assistant_message:
                logger.error("OpenAI response missing assistant message")
                raise ValueError(
                    "AI service returned malformed response. Please try again."
                )

            # Log successful API call
            logger.info(
                f"OpenAI API success: choices={len(response.choices)}, "
                f"tool_calls={len(assistant_message.tool_calls or [])}"
            )

            # Check if AI wants to call tools
            if assistant_message.tool_calls:
                # Process tool calls
                tool_calls_metadata = await self._execute_tool_calls(
                    assistant_message.tool_calls,
                    user_id
                )

                # Build messages for second API call with tool results
                messages.append({
                    "role": "assistant",
                    "content": assistant_message.content,
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        }
                        for tc in assistant_message.tool_calls
                    ]
                })

                # Add tool results as tool messages
                for tool_call, tool_metadata in zip(assistant_message.tool_calls, tool_calls_metadata):
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(tool_metadata["result"])
                    })

                # Log second API call
                logger.info(
                    f"Calling OpenAI API (with tool results): "
                    f"model={self.model}, messages={len(messages)}"
                )

                # Get final response with tool results (with automatic retry)
                final_response = self._call_openai_with_retry(
                    messages=messages,
                    tools=None
                )

                # Validate final response
                if not final_response or not final_response.choices:
                    logger.error("OpenAI returned empty final response")
                    raise ValueError(
                        "AI service returned an empty response. Please try again."
                    )

                final_message = final_response.choices[0].message

                # Validate final message has content
                if not final_message or not final_message.content:
                    logger.error("OpenAI final response missing content")
                    raise ValueError(
                        "AI service returned incomplete response. Please try again."
                    )

                logger.info("OpenAI API final response success")

                return {
                    "content": final_message.content,
                    "tool_calls": tool_calls_metadata,
                    "role": "assistant"
                }

            else:
                # No tool calls - return AI response directly
                # Validate content exists
                if assistant_message.content is None:
                    logger.warning("OpenAI response has no content and no tool calls")
                    raise ValueError(
                        "AI service returned empty response. Please try again."
                    )

                return {
                    "content": assistant_message.content or "",
                    "tool_calls": [],
                    "role": "assistant"
                }

        except AuthenticationError as e:
            # OpenAI API key is invalid or missing
            logger.error(f"OpenAI authentication failed: {e}")
            raise ValueError(
                "AI service authentication failed. Please check API key configuration."
            )

        except RateLimitError as e:
            # OpenAI rate limit exceeded
            logger.warning(f"OpenAI rate limit exceeded: {e}")
            raise ValueError(
                "AI service is temporarily busy due to high demand. "
                "Please try again in a moment."
            )

        except APIError as e:
            # OpenAI API error (server-side issue)
            logger.error(f"OpenAI API error: {e}")
            raise ValueError(
                f"AI service error: {str(e)}. Please try again."
            )

        except Exception as e:
            # Unexpected error
            logger.error(f"Unexpected error in AI agent: {e}", exc_info=True)
            raise ValueError(
                "An unexpected error occurred while processing your message. "
                "Please try again."
            )

    async def _execute_tool_calls(
        self,
        tool_calls: List[Any],
        user_id: str
    ) -> List[Dict[str, Any]]:
        """
        Execute tool calls requested by the AI.

        This internal method processes each tool call by:
        1. Extracting function name and arguments
        2. Finding the registered handler
        3. Executing the handler with parsed arguments
        4. Collecting results for return to AI

        Args:
            tool_calls: List of tool call objects from OpenAI response
            user_id: User ID to pass to tool handlers

        Returns:
            List of tool call metadata with results:
            [
                {
                    "tool": str,           # Function name
                    "parameters": dict,    # Function arguments
                    "result": dict         # Handler return value
                },
                ...
            ]
        """
        tool_calls_metadata = []

        for tool_call in tool_calls:
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)

            # Get tool handler
            handler = self.tool_handlers.get(function_name)

            if handler:
                # Parse date strings if present
                if "due_date" in function_args and function_args["due_date"]:
                    try:
                        function_args["due_date"] = date.fromisoformat(function_args["due_date"])
                    except (ValueError, TypeError):
                        # Invalid date format - pass as-is and let handler handle error
                        pass

                # Execute tool handler
                tool_result = await handler(user_id=user_id, **function_args)
            else:
                # Unknown tool
                tool_result = {
                    "success": False,
                    "data": None,
                    "message": f"Unknown tool: {function_name}"
                }

            # Store metadata
            tool_calls_metadata.append({
                "tool": function_name,
                "parameters": function_args,
                "result": tool_result
            })

        return tool_calls_metadata
