"""
Conversation model for AI chatbot sessions.

This model represents chat sessions between users and the AI agent.
Each conversation belongs to exactly one user and contains multiple messages.
"""

from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from typing import Optional, List
from uuid import uuid4
from pydantic import ConfigDict


class Conversation(SQLModel, table=True):
    """
    Conversation model representing a chat session.

    Each conversation belongs to exactly one user and contains an ordered
    history of messages (user messages and AI responses).

    Attributes:
        id: UUID identifier (primary key)
        user_id: UUID of conversation owner (foreign key to users.id)
        title: Conversation title (auto-generated from first message, max 200 chars)
        created_at: Conversation creation timestamp (auto-set)
        updated_at: Last modification timestamp (auto-updated)
    """

    __tablename__ = "conversations"

    # Primary Key - UUID
    id: str = Field(
        default_factory=lambda: str(uuid4()),
        primary_key=True,
        description="UUID identifier for conversation"
    )

    # Foreign Key to User
    user_id: str = Field(
        foreign_key="users.id",
        index=True,
        description="UUID of conversation owner from JWT token"
    )

    # Conversation Metadata
    title: Optional[str] = Field(
        default=None,
        max_length=200,
        description="Conversation title (auto-generated from first message or 'New Conversation')"
    )

    # Timestamps
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Conversation creation timestamp"
    )

    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Last modification timestamp"
    )

    # Relationships
    # messages: List["Message"] = Relationship(back_populates="conversation")

    # Removed validate_assignment due to SQLModel + Pydantic v2 incompatibility
    # model_config = ConfigDict(validate_assignment=True)
