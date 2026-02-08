"""
AI agents module for chatbot functionality.

This module contains the Agent class abstraction over OpenAI, along with
agent configuration and message processing logic. The agent uses function
calling to invoke MCP tools for task operations.
"""

from .agent import Agent

__all__ = ["Agent", "chat_agent", "prompts"]
