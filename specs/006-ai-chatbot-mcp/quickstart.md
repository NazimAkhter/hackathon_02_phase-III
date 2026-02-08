# Quickstart: Todo AI Chatbot with MCP Architecture

**Feature**: 006-ai-chatbot-mcp
**Audience**: Developers implementing this feature
**Prerequisites**: Phase II authentication and database complete

## Overview

This quickstart guide walks through implementing a stateless AI chatbot that manages todos via natural language commands. Users send messages like "Add task to buy groceries tomorrow" which the AI agent interprets and executes using MCP tools.

## Architecture Summary

```
User → ChatKit UI → POST /api/{user_id}/chat → FastAPI Endpoint
  ↓
JWT Validation (user_id match)
  ↓
Fetch Conversation History (20 messages from PostgreSQL)
  ↓
OpenAI Agent SDK + MCP Tools (add/list/complete/delete/update)
  ↓
Persist Messages (user + assistant) to PostgreSQL
  ↓
Return Response → ChatKit UI displays
```

**Stateless Principle**: Server retains ZERO in-memory state. Every request fetches history from database, processes with AI, persists response, and returns.

## Prerequisites Validation

Before starting, verify Phase II is complete:

```bash
# 1. Check database connection
psql $DATABASE_URL -c "SELECT * FROM users LIMIT 1;"

# 2. Verify authentication works
curl -X POST http://localhost:8000/api/auth/signin \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"testpass"}'
# Should return JWT token

# 3. Verify existing tables
psql $DATABASE_URL -c "\dt"
# Should show: users, tasks, alembic_version
```

## Environment Setup

### 1. Install Dependencies

**Backend**:
```bash
cd backend
pip install openai>=1.0.0  # OpenAI Agents SDK
# Note: Verify MCP SDK availability or use OpenAI function calling directly
echo "openai>=1.0.0" >> requirements.txt
```

**Frontend**:
```bash
cd frontend
npm install @openai/chatkit  # Verify package existence
# If unavailable, use custom UI with shadcn/ui
```

### 2. Configure Environment Variables

Add to `backend/.env`:
```bash
# Existing from Phase II
DATABASE_URL=postgresql://user:pass@host/db
BETTER_AUTH_SECRET=your-secret-key

# NEW for Phase III
OPENAI_API_KEY=sk-your-openai-api-key
CONVERSATION_HISTORY_LIMIT=20
AGENT_MODEL=gpt-3.5-turbo
AGENT_TEMPERATURE=0.7
```

Verify configuration:
```bash
cd backend
python -c "from src.config import settings; print(settings.OPENAI_API_KEY[:10])"
# Should print first 10 chars of API key
```

## Implementation Steps

### Step 1: Database Models (15 minutes)

Create Conversation and Message models:

**File**: `backend/src/models/conversation.py`
```python
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional, List

class Conversation(SQLModel, table=True):
    __tablename__ = "conversations"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True)
    title: Optional[str] = Field(max_length=200, default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    messages: List["Message"] = Relationship(back_populates="conversation")
```

**File**: `backend/src/models/message.py`
```python
from sqlmodel import SQLModel, Field, Column, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
from uuid import UUID, uuid4
from enum import Enum
from typing import Optional

class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"

class Message(SQLModel, table=True):
    __tablename__ = "messages"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    conversation_id: UUID = Field(foreign_key="conversations.id", index=True)
    role: MessageRole = Field(sa_column=SQLEnum(MessageRole))
    content: str = Field(max_length=10000)
    tool_calls: Optional[dict] = Field(default=None, sa_column=Column(JSONB))
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    conversation: Optional["Conversation"] = Relationship(back_populates="messages")
```

**Create Migration**:
```bash
cd backend
alembic revision --autogenerate -m "Add conversations and messages tables"
alembic upgrade head
```

**Verify**:
```bash
psql $DATABASE_URL -c "\d conversations"
psql $DATABASE_URL -c "\d messages"
```

### Step 2: MCP Tools (30 minutes)

Implement 5 MCP tools as Python functions:

**File**: `backend/src/mcp/tools/add_task.py`
```python
from uuid import UUID
from datetime import date
from sqlmodel import Session, select
from src.models.task import Task
from src.database import get_session

async def add_task(
    user_id: UUID,
    title: str,
    description: str = None,
    priority: str = None,
    due_date: date = None
) -> dict:
    """Add a new task for user."""
    session = next(get_session())

    task = Task(
        user_id=user_id,
        title=title,
        description=description,
        priority=priority,
        due_date=due_date,
        completed=False
    )

    session.add(task)
    session.commit()
    session.refresh(task)

    return {
        "success": True,
        "data": {
            "task_id": str(task.id),
            "status": "incomplete",
            "title": task.title
        },
        "message": f"Task '{task.title}' created successfully"
    }
```

**Repeat for**: `list_tasks.py`, `complete_task.py`, `delete_task.py`, `update_task.py`

**Test Tools**:
```bash
cd backend
pytest tests/mcp/test_tools.py -v
```

### Step 3: OpenAI Agent Setup (20 minutes)

Configure OpenAI client and system prompt:

**File**: `backend/src/agents/chat_agent.py`
```python
from openai import OpenAI
from src.config import settings
from src.mcp.tools import add_task, list_tasks, complete_task, delete_task, update_task

client = OpenAI(api_key=settings.OPENAI_API_KEY)

SYSTEM_PROMPT = """You are a helpful todo assistant. You help users manage their tasks through natural language commands.

When a user wants to:
- Add a task: Use add_task tool
- View tasks: Use list_tasks tool
- Mark task complete: Use complete_task tool
- Delete a task: Use delete_task tool
- Update a task: Use update_task tool

Always confirm actions with friendly messages like "✅ I've added 'Task name' to your tasks."
If ambiguous, ask clarifying questions before executing tools.
"""

async def process_message(user_id: str, conversation_history: list, new_message: str):
    """Process user message with OpenAI agent and execute MCP tools."""
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(conversation_history)  # Load from database
    messages.append({"role": "user", "content": new_message})

    response = client.chat.completions.create(
        model=settings.AGENT_MODEL,
        messages=messages,
        temperature=settings.AGENT_TEMPERATURE,
        functions=[
            # Define tool schemas here
        ]
    )

    # Execute tool calls if present
    # Return assistant response
    return response
```

### Step 4: Chat Endpoint (25 minutes)

Implement stateless chat endpoint:

**File**: `backend/src/api/chat.py`
```python
from fastapi import APIRouter, Depends, HTTPException
from uuid import UUID
from src.auth.jwt import get_current_user
from src.agents.chat_agent import process_message
from src.models import Conversation, Message

router = APIRouter()

@router.post("/api/{user_id}/chat")
async def chat(
    user_id: UUID,
    request: ChatRequest,
    current_user = Depends(get_current_user)
):
    # 1. Validate user_id matches JWT
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="User ID mismatch")

    # 2. Fetch or create conversation
    if request.conversation_id:
        conversation = fetch_conversation(request.conversation_id)
    else:
        conversation = create_conversation(user_id)

    # 3. Load conversation history (LIMIT 20)
    history = load_messages(conversation.id, limit=20)

    # 4. Persist user message
    user_message = create_message(conversation.id, "user", request.message)

    # 5. Process with AI agent
    response = await process_message(user_id, history, request.message)

    # 6. Persist AI response
    ai_message = create_message(conversation.id, "assistant", response.content, response.tool_calls)

    # 7. Return response
    return {
        "response": response.content,
        "conversation_id": conversation.id,
        "tool_calls": response.tool_calls
    }
```

**Register Route**:
```python
# backend/src/main.py
from src.api.chat import router as chat_router
app.include_router(chat_router)
```

**Test Endpoint**:
```bash
curl -X POST http://localhost:8000/api/{user_id}/chat \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "Add task to buy groceries"}'
```

### Step 5: ChatKit Frontend (30 minutes)

Create chat interface:

**File**: `frontend/app/chat/page.tsx`
```typescript
'use client';

import { ChatKit } from '@openai/chatkit';
import { useChat } from '@/hooks/useChat';

export default function ChatPage() {
  const { messages, sendMessage, isLoading } = useChat();

  return (
    <div className="h-screen p-4">
      <ChatKit
        messages={messages}
        onSend={sendMessage}
        isLoading={isLoading}
      />
    </div>
  );
}
```

**File**: `frontend/hooks/useChat.ts`
```typescript
import { useState, useEffect } from 'react';

export function useChat() {
  const [messages, setMessages] = useState([]);
  const [conversationId, setConversationId] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  async function sendMessage(message: string) {
    setIsLoading(true);

    const response = await fetch(`/api/${userId}/chat`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${getToken()}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ message, conversation_id: conversationId })
    });

    const data = await response.json();
    setConversationId(data.conversation_id);
    setMessages([...messages, { role: 'user', content: message }, { role: 'assistant', content: data.response }]);
    setIsLoading(false);
  }

  return { messages, sendMessage, isLoading };
}
```

### Step 6: Testing (20 minutes)

Run comprehensive test suite:

**Unit Tests**:
```bash
cd backend
pytest tests/mcp/test_tools.py -v  # Test each MCP tool
pytest tests/agents/test_chat_agent.py -v  # Test agent responses
```

**Integration Tests**:
```bash
pytest tests/api/test_chat.py -v  # Test chat endpoint
pytest tests/integration/test_stateless.py -v  # Test server restart
```

**Manual Testing**:
1. Start backend: `uvicorn src.main:app --reload`
2. Start frontend: `npm run dev`
3. Navigate to http://localhost:3000/chat
4. Test natural language commands:
   - "Add task to buy groceries tomorrow"
   - "Show me my tasks"
   - "Mark groceries as complete"
   - "Delete groceries task"
5. Restart server and verify conversation continues

## Validation Checklist

- [ ] Database migration creates conversations and messages tables
- [ ] All 5 MCP tools execute successfully with user_id isolation
- [ ] Chat endpoint validates JWT and user_id match (403 on mismatch)
- [ ] Conversation history loads from database (stateless)
- [ ] AI agent invokes correct tools based on natural language
- [ ] Messages persist to database after each request
- [ ] ChatKit UI displays conversation thread
- [ ] Server restart doesn't lose conversation context
- [ ] 90% NL command accuracy (test 10 variations)
- [ ] Response time <3s for 95% of requests

## Common Issues

**Issue**: OpenAI API rate limit exceeded
**Solution**: Implement exponential backoff retry logic

**Issue**: Context window overflow
**Solution**: Reduce CONVERSATION_HISTORY_LIMIT to 10 or validate message length

**Issue**: ChatKit package not found
**Solution**: Build custom chat UI with shadcn/ui components

**Issue**: MCP SDK unavailable
**Solution**: Use OpenAI function calling directly (skip MCP SDK)

**Issue**: Database connection pool exhausted
**Solution**: Increase pool size in `database.py` or reduce concurrent requests

## Next Steps

After completing this quickstart:

1. Run `/sp.tasks` to generate implementation task breakdown
2. Implement tasks in priority order (P1 → P2 → P3)
3. Create ADR for MCP integration decision: `/sp.adr "MCP Tool Architecture"`
4. Monitor production metrics (accuracy, latency, cost)
5. Iterate on system prompt if accuracy <90%

## Resources

- [OpenAI Agents SDK Documentation](https://platform.openai.com/docs/guides/agents)
- [MCP Protocol Specification](https://modelcontextprotocol.io)
- [ChatKit Component Library](https://platform.openai.com/docs/chatkit) (verify availability)
- [SQLModel Documentation](https://sqlmodel.tiangolo.com)
- [FastAPI Documentation](https://fastapi.tiangolo.com)

---

**Estimated Time**: 2-3 hours for complete implementation following this guide.
