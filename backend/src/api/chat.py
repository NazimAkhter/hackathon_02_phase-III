"""
Chat API endpoint for AI-powered task management.

This module provides the POST /api/{user_id}/chat endpoint that enables
users to manage tasks through natural language conversation.
"""

import logging
import json
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from uuid import uuid4

from ..database import get_session
from ..auth.dependencies import get_current_user
from ..models.conversation import Conversation
from ..models.message import Message, MessageRole
from ..agents.chat_agent import process_message
from ..config import settings


# Create logger for this module
logger = logging.getLogger(__name__)


# Create router (no prefix - path will be /api/{user_id}/chat)
router = APIRouter(
    tags=["Chat"],
)


# Request/Response schemas
class ChatRequest(BaseModel):
    """Request schema for chat endpoint."""
    message: str
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Response schema for chat endpoint."""
    response: str
    conversation_id: str
    tool_calls: List[Dict[str, Any]]


@router.post(
    "/{user_id}/chat",
    response_model=ChatResponse,
    status_code=status.HTTP_200_OK,
    summary="Send message to AI chatbot",
    description="Send a natural language message to the AI agent for task management"
)
async def chat(
    user_id: str,
    request: ChatRequest,
    session: Session = Depends(get_session),
    current_user = Depends(get_current_user)
):
    """
    Chat endpoint implementing stateless conversation cycle.

    Stateless Cycle:
    1. Validate JWT user_id matches URL user_id
    2. Fetch or create conversation
    3. Load conversation history from database (last 20 messages)
    4. Persist user message to database
    5. Process message with AI agent (invokes MCP tools)
    6. Persist AI response to database
    7. Return response (server retains zero in-memory state)

    Args:
        user_id: UUID of authenticated user from URL path
        request: ChatRequest with message and optional conversation_id
        session: Database session (injected)
        current_user: Authenticated user from JWT (injected)

    Returns:
        ChatResponse with AI response, conversation_id, and tool_calls

    Raises:
        HTTPException 403: If user_id doesn't match JWT token
        HTTPException 400: If message is empty or invalid
        HTTPException 500: If AI processing fails
    """
    # Log incoming chat request
    logger.info(
        f"Chat request: user_id={user_id}, "
        f"message_length={len(request.message)}, "
        f"conversation_id={request.conversation_id or 'new'}"
    )

    # Validate user_id matches authenticated user (current_user is already a string)
    logger.debug(f"Validating user_id: JWT user={current_user}, URL user={user_id}")

    if current_user != user_id:
        logger.warning(
            f"User ID mismatch: JWT user={current_user}, URL user={user_id}"
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User ID mismatch. You can only access your own conversations."
        )

    logger.debug("User ID validation passed")

    # Validate message content
    if not request.message or not request.message.strip():
        logger.warning(f"Empty message received from user_id={user_id}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message content is required and must be a non-empty string."
        )

    # Fetch or create conversation
    if request.conversation_id:
        logger.debug(f"Fetching existing conversation: {request.conversation_id}")

        # Fetch existing conversation
        conversation = session.get(Conversation, request.conversation_id)

        if not conversation:
            logger.warning(
                f"Conversation not found: {request.conversation_id} "
                f"for user_id={user_id}"
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found"
            )

        # Verify conversation belongs to user
        if conversation.user_id != user_id:
            logger.warning(
                f"Unauthorized conversation access: conversation_id={request.conversation_id}, "
                f"owner={conversation.user_id}, requester={user_id}"
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to access this conversation"
            )

        logger.info(f"Using existing conversation: {conversation.id}")

    else:
        logger.debug(f"Creating new conversation for user_id={user_id}")

        # Create new conversation
        conversation = Conversation(
            id=str(uuid4()),
            user_id=user_id,
            title="New Conversation",  # Will be updated from first message
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        session.add(conversation)
        session.commit()
        session.refresh(conversation)

        logger.info(f"Created new conversation: {conversation.id}")

    # Load conversation history (last 20 messages ordered by created_at ASC)
    logger.debug(
        f"Loading conversation history: conversation_id={conversation.id}, "
        f"limit={settings.CONVERSATION_HISTORY_LIMIT}"
    )

    statement = (
        select(Message)
        .where(Message.conversation_id == conversation.id)
        .order_by(Message.created_at.asc())
        .limit(settings.CONVERSATION_HISTORY_LIMIT)
    )
    messages = session.exec(statement).all()

    logger.info(
        f"Loaded conversation history: conversation_id={conversation.id}, "
        f"message_count={len(messages)}"
    )

    # Format history for AI agent
    conversation_history = [
        {
            "role": msg.role,  # Already a string in database
            "content": msg.content
        }
        for msg in messages
    ]

    # Persist user message BEFORE AI processing
    logger.debug(f"Persisting user message to database")

    user_message = Message(
        id=str(uuid4()),
        conversation_id=conversation.id,
        role=MessageRole.USER.value,  # Use .value to get lowercase string
        content=request.message.strip(),
        created_at=datetime.utcnow()
    )
    session.add(user_message)
    session.commit()

    logger.info(
        f"User message persisted: message_id={user_message.id}, "
        f"conversation_id={conversation.id}"
    )

    try:
        # Process with AI agent (stateless - all state from database)
        logger.debug("Processing message with AI agent")

        ai_response = await process_message(
            user_id=user_id,
            conversation_history=conversation_history,
            new_message=request.message.strip()
        )

        logger.info(
            f"AI processing complete: tool_calls={len(ai_response.get('tool_calls', []))}"
        )

        # Persist AI response AFTER processing
        logger.debug("Persisting AI response to database")

        # Serialize tool_calls to JSON-compatible format (convert dates to strings)
        tool_calls = ai_response.get("tool_calls")
        if tool_calls:
            tool_calls = json.loads(json.dumps(tool_calls, default=str))

        assistant_message = Message(
            id=str(uuid4()),
            conversation_id=conversation.id,
            role=MessageRole.ASSISTANT.value,  # Use .value to get lowercase string
            content=ai_response["content"],
            tool_calls=tool_calls,  # Store tool calls as JSONB (dates converted to strings)
            created_at=datetime.utcnow()
        )
        session.add(assistant_message)

        # Update conversation timestamp
        conversation.updated_at = datetime.utcnow()
        session.add(conversation)

        session.commit()

        logger.info(
            f"AI response persisted: message_id={assistant_message.id}, "
            f"conversation_id={conversation.id}"
        )

        # Return response (server forgets everything - stateless)
        return ChatResponse(
            response=ai_response["content"],
            conversation_id=conversation.id,
            tool_calls=ai_response.get("tool_calls", [])
        )

    except ValueError as e:
        # User-facing errors from AI agent (authentication, rate limit, validation)
        error_message = str(e)

        # Categorize error type for logging
        if "authentication" in error_message.lower():
            error_category = "AI_AUTH"
            logger.error(f"[{error_category}] AI authentication error: {e}")
        elif "rate limit" in error_message.lower() or "busy" in error_message.lower():
            error_category = "AI_RATE_LIMIT"
            logger.warning(f"[{error_category}] AI rate limit error: {e}")
        elif "empty" in error_message.lower() or "malformed" in error_message.lower():
            error_category = "AI_VALIDATION"
            logger.error(f"[{error_category}] AI validation error: {e}")
        else:
            error_category = "AI_SERVICE"
            logger.error(f"[{error_category}] AI service error: {e}")

        session.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)  # Already user-friendly from agent
        )

    except Exception as e:
        # Unexpected internal errors - categorize for logging
        error_type = type(e).__name__

        # Categorize error
        if "database" in str(e).lower() or "sql" in str(e).lower():
            error_category = "DATABASE"
        elif "network" in str(e).lower() or "connection" in str(e).lower():
            error_category = "NETWORK"
        elif "permission" in str(e).lower() or "forbidden" in str(e).lower():
            error_category = "PERMISSION"
        else:
            error_category = "SERVER"

        logger.error(
            f"[{error_category}] Unexpected error in chat endpoint: "
            f"type={error_type}, message={e}",
            exc_info=True
        )
        session.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="I'm having trouble processing your request right now. Please try again in a moment."
        )
