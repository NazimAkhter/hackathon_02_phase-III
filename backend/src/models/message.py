"""
Message model for conversation history.

This model represents individual messages within a conversation
(user messages, AI responses, and system messages).
"""

from sqlmodel import SQLModel, Field, Relationship, Column
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy import Enum as SQLEnum
from datetime import datetime
from typing import Optional, Dict, Any
from enum import Enum
from uuid import uuid4
from pydantic import ConfigDict


class MessageRole(str, Enum):
    """
    Enum for message roles in conversation.

    Values:
        USER: Message from user
        ASSISTANT: Message from AI agent
        SYSTEM: System message (instructions, context)
    """
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class Message(SQLModel, table=True):
    """
    Message model representing a single conversation message.

    Each message belongs to exactly one conversation and has a role
    (user, assistant, or system). AI assistant messages can include
    tool_calls metadata for audit trail.

    Attributes:
        id: UUID identifier (primary key)
        conversation_id: UUID of parent conversation (foreign key to conversations.id)
        role: Message role enum (user, assistant, system)
        content: Message text content (max 10,000 characters)
        tool_calls: JSONB array of MCP tool invocations (nullable, assistant messages only)
        created_at: Message creation timestamp (immutable)
    """

    __tablename__ = "messages"

    # Primary Key - UUID
    id: str = Field(
        default_factory=lambda: str(uuid4()),
        primary_key=True,
        description="UUID identifier for message"
    )

    # Foreign Key to Conversation
    conversation_id: str = Field(
        foreign_key="conversations.id",
        index=True,
        description="UUID of parent conversation"
    )

    # Message Data
    # Store role as string to avoid SQLAlchemy enum serialization issues
    role: str = Field(
        description="Message role: user, assistant, or system"
    )

    content: str = Field(
        max_length=10000,
        description="Message text content (max 10,000 characters)"
    )

    tool_calls: Optional[Dict[str, Any]] = Field(
        default=None,
        sa_column=Column(JSONB),
        description="JSONB array of MCP tool invocations (assistant messages only)"
    )

    # Timestamp
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Message creation timestamp (immutable)"
    )

    # Relationships
    # conversation: Optional["Conversation"] = Relationship(back_populates="messages")

    # Removed validate_assignment due to SQLModel + Pydantic v2 incompatibility
    # model_config = ConfigDict(validate_assignment=True)
