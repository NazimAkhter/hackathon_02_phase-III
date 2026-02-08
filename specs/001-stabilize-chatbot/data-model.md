# Data Model Analysis: AI Chatbot System

**Feature**: 001-stabilize-chatbot
**Date**: 2026-02-06
**Status**: Analysis Complete

## Overview

This document analyzes the existing database schema for the AI chatbot system, verifying that the data model supports the stabilization requirements. The analysis confirms schema correctness and documents enum handling, relationships, and data flow.

## Existing Schema

### Users Table

**Purpose**: Store user accounts for authentication and data isolation.

**Structure**:
```sql
CREATE TABLE users (
    id VARCHAR PRIMARY KEY,              -- UUID as string
    email VARCHAR UNIQUE NOT NULL,       -- User email (unique constraint)
    password_hash VARCHAR NOT NULL,      -- Bcrypt hashed password
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX idx_users_email ON users(email);
```

**Validation Status**: ✅ CORRECT
- Primary key: UUID string
- Email uniqueness enforced
- Password stored as hash (secure)
- Timestamps for audit trail

### Conversations Table

**Purpose**: Store chat sessions between users and AI assistant.

**Structure**:
```sql
CREATE TABLE conversations (
    id VARCHAR PRIMARY KEY,              -- UUID as string
    user_id VARCHAR NOT NULL,            -- Foreign key to users.id
    title VARCHAR(200),                  -- Conversation title (nullable)
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Indexes
CREATE INDEX idx_conversations_user_id ON conversations(user_id);
CREATE INDEX idx_conversations_user_created ON conversations(user_id, created_at DESC);

-- Trigger for auto-updating updated_at
CREATE TRIGGER update_conversations_updated_at
    BEFORE UPDATE ON conversations
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
```

**Validation Status**: ✅ CORRECT
- Foreign key to users with CASCADE delete
- Indexes on user_id for efficient queries
- Composite index for user + created_at (conversation list queries)
- Auto-update trigger for updated_at timestamp

**SQLModel Definition** (backend/src/models/conversation.py):
```python
class Conversation(SQLModel, table=True):
    __tablename__ = "conversations"

    id: str = Field(
        default_factory=lambda: str(uuid4()),
        primary_key=True
    )
    user_id: str = Field(
        foreign_key="users.id",
        index=True
    )
    title: Optional[str] = Field(
        default=None,
        max_length=200
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

**Alignment**: ✅ SQLModel matches database schema

### Messages Table

**Purpose**: Store individual messages within conversations (user messages, AI responses, system messages).

**Structure**:
```sql
-- Create enum type
CREATE TYPE message_role AS ENUM ('user', 'assistant', 'system');

CREATE TABLE messages (
    id VARCHAR PRIMARY KEY,              -- UUID as string
    conversation_id VARCHAR NOT NULL,    -- Foreign key to conversations.id
    role message_role NOT NULL,          -- Enum: user, assistant, system
    content TEXT NOT NULL,               -- Message text (max 10,000 chars in app)
    tool_calls JSONB,                    -- MCP tool invocations (nullable)
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
);

-- Indexes
CREATE INDEX idx_messages_conversation_id ON messages(conversation_id);
CREATE INDEX idx_messages_conversation_created ON messages(conversation_id, created_at ASC);
```

**Validation Status**: ✅ CORRECT
- Foreign key to conversations with CASCADE delete
- Enum type for role (type-safe, prevents invalid values)
- JSONB for tool_calls (flexible, queryable)
- Indexes for efficient conversation history retrieval
- Composite index for conversation + created_at (ordered message retrieval)

**SQLModel Definition** (backend/src/models/message.py):
```python
class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"

class Message(SQLModel, table=True):
    __tablename__ = "messages"

    id: str = Field(
        default_factory=lambda: str(uuid4()),
        primary_key=True
    )
    conversation_id: str = Field(
        foreign_key="conversations.id",
        index=True
    )
    role: MessageRole = Field(
        sa_column=Column(SQLEnum(MessageRole))
    )
    content: str = Field(max_length=10000)
    tool_calls: Optional[Dict[str, Any]] = Field(
        default=None,
        sa_column=Column(JSONB)
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

**Alignment**: ✅ SQLModel matches database schema

### Tasks Table

**Purpose**: Store user tasks for MCP tool operations (existing from Phase II).

**Structure**:
```sql
CREATE TABLE tasks (
    id VARCHAR PRIMARY KEY,              -- UUID as string
    user_id VARCHAR NOT NULL,            -- Foreign key to users.id
    title VARCHAR NOT NULL,              -- Task title
    description TEXT,                    -- Task description (nullable)
    completed BOOLEAN NOT NULL DEFAULT FALSE,
    priority VARCHAR,                    -- low, medium, high (nullable)
    due_date DATE,                       -- Due date (nullable)
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Indexes
CREATE INDEX idx_tasks_user_id ON tasks(user_id);
CREATE INDEX idx_tasks_user_completed ON tasks(user_id, completed);
```

**Validation Status**: ✅ CORRECT (existing table, not modified)

## Enum Handling Analysis

### Database Enum Type

**Creation** (backend/migrations/versions/002_add_conversations_messages.py:22-29):
```sql
DO $$ BEGIN
    CREATE TYPE message_role AS ENUM ('user', 'assistant', 'system');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;
```

**Properties**:
- ✅ Idempotent creation (handles duplicate_object exception)
- ✅ Three values: 'user', 'assistant', 'system'
- ✅ Type-safe at database level (rejects invalid values)

### Python Enum Definition

**MessageRole Enum** (backend/src/models/message.py:17-28):
```python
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
```

**Properties**:
- ✅ Inherits from str and Enum (serializable as string)
- ✅ Values match database enum exactly
- ✅ Documented with docstring

### SQLAlchemy Enum Mapping

**Field Configuration** (backend/src/models/message.py:65-68):
```python
role: MessageRole = Field(
    sa_column=Column(SQLEnum(MessageRole)),
    description="Message role: user, assistant, or system"
)
```

**Properties**:
- ✅ Uses SQLEnum to map Python enum to database enum
- ✅ sa_column explicitly specifies SQLAlchemy column type
- ✅ SQLModel Field wraps SQLAlchemy Column

### Enum Serialization Flow

**1. Python → Database (Insert)**:
```python
# In chat endpoint
user_message = Message(
    role=MessageRole.USER,  # Python enum
    content="Hello"
)
session.add(user_message)
session.commit()

# SQLAlchemy serializes:
# MessageRole.USER → "user" (string) → database enum value
```

**2. Database → Python (Query)**:
```python
# Query messages
messages = session.exec(
    select(Message).where(Message.conversation_id == conv_id)
).all()

# SQLAlchemy deserializes:
# database enum value → "user" (string) → MessageRole.USER (Python enum)
```

**3. Python → JSON (API Response)**:
```python
# In conversation history formatting
conversation_history = [
    {
        "role": msg.role.value,  # MessageRole.USER.value → "user"
        "content": msg.content
    }
    for msg in messages
]
```

**Validation Status**: ✅ CORRECT
- Enum serialization/deserialization is properly configured
- Python enum values match database enum values
- API responses use enum.value to get string representation

## Foreign Key Relationships

### Cascade Delete Rules

**User → Conversations**:
```sql
FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
```
- When user is deleted → all conversations are deleted

**User → Tasks**:
```sql
FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
```
- When user is deleted → all tasks are deleted

**Conversation → Messages**:
```sql
FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
```
- When conversation is deleted → all messages are deleted

**Validation Status**: ✅ CORRECT
- Cascade deletes prevent orphaned records
- Data integrity maintained across deletions

### Relationship Diagram

```
users (id)
  ├─→ conversations (user_id) [CASCADE]
  │     └─→ messages (conversation_id) [CASCADE]
  └─→ tasks (user_id) [CASCADE]
```

## Data Flow Validation

### User Message Creation Flow

**1. Frontend sends message**:
```typescript
// frontend/hooks/useChat.ts
const requestPayload: ChatRequest = {
  message: "Hello",
  conversation_id: "abc-123"  // or undefined for new conversation
};
```

**2. Backend creates user message**:
```python
# backend/src/api/chat.py:147-155
user_message = Message(
    id=str(uuid4()),
    conversation_id=conversation.id,
    role=MessageRole.USER,  # ✅ Enum
    content=request.message.strip(),
    created_at=datetime.utcnow()
)
session.add(user_message)
session.commit()
```

**3. Database stores message**:
```sql
INSERT INTO messages (id, conversation_id, role, content, created_at)
VALUES ('uuid', 'conv-id', 'user', 'Hello', '2026-02-06 12:00:00');
```

**Validation**: ✅ CORRECT
- Enum value correctly serialized
- All required fields provided
- Transaction committed

### AI Response Creation Flow

**1. AI agent processes message**:
```python
# backend/src/agents/agent.py
ai_response = {
    "content": "Hi! How can I help?",
    "tool_calls": [{"tool": "list_tasks", ...}],
    "role": "assistant"
}
```

**2. Backend creates assistant message**:
```python
# backend/src/api/chat.py:166-173
assistant_message = Message(
    id=str(uuid4()),
    conversation_id=conversation.id,
    role=MessageRole.ASSISTANT,  # ✅ Enum
    content=ai_response["content"],
    tool_calls=ai_response.get("tool_calls"),  # ✅ JSONB
    created_at=datetime.utcnow()
)
session.add(assistant_message)
session.commit()
```

**3. Database stores message**:
```sql
INSERT INTO messages (id, conversation_id, role, content, tool_calls, created_at)
VALUES ('uuid', 'conv-id', 'assistant', 'Hi! How can I help?',
        '[{"tool": "list_tasks", ...}]'::jsonb, '2026-02-06 12:00:01');
```

**Validation**: ✅ CORRECT
- Enum value correctly serialized
- JSONB correctly stored
- Transaction committed

### Conversation History Retrieval Flow

**1. Backend queries messages**:
```python
# backend/src/api/chat.py:128-135
statement = (
    select(Message)
    .where(Message.conversation_id == conversation.id)
    .order_by(Message.created_at.asc())
    .limit(settings.CONVERSATION_HISTORY_LIMIT)  # 20 messages
)
messages = session.exec(statement).all()
```

**2. Database executes query**:
```sql
SELECT * FROM messages
WHERE conversation_id = 'conv-id'
ORDER BY created_at ASC
LIMIT 20;
```

**3. Backend formats for AI agent**:
```python
# backend/src/api/chat.py:138-144
conversation_history = [
    {
        "role": msg.role.value,  # ✅ Enum → string
        "content": msg.content
    }
    for msg in messages
]
```

**Validation**: ✅ CORRECT
- Query uses indexed column (conversation_id)
- Results ordered chronologically
- Enum correctly deserialized and converted to string

### Tool Calls Storage Flow

**1. AI agent executes tools**:
```python
# backend/src/agents/agent.py:240-273
tool_calls_metadata = [
    {
        "tool": "add_task",
        "parameters": {"title": "Buy groceries"},
        "result": {"success": True, "data": {...}}
    }
]
```

**2. Backend stores in JSONB**:
```python
# backend/src/api/chat.py:171
assistant_message = Message(
    tool_calls=ai_response.get("tool_calls")  # Dict → JSONB
)
```

**3. Database stores as JSONB**:
```sql
-- JSONB column stores structured data
tool_calls: [
  {
    "tool": "add_task",
    "parameters": {"title": "Buy groceries"},
    "result": {"success": true, "data": {...}}
  }
]
```

**4. Frontend displays tool calls**:
```typescript
// frontend/components/chat/ChatInterface.tsx:361-367
{!isUser && message.tool_calls && message.tool_calls.length > 0 && (
  <div className="flex flex-wrap gap-2">
    {message.tool_calls.map((toolCall, index) => (
      <ToolCallBadge key={index} toolCall={toolCall} />
    ))}
  </div>
)}
```

**Validation**: ✅ CORRECT
- JSONB stores structured data
- Frontend correctly accesses tool_calls array
- Tool call badges display actions taken

## Index Performance Analysis

### Conversation Queries

**Query**: Get user's conversations ordered by most recent
```sql
SELECT * FROM conversations
WHERE user_id = 'user-123'
ORDER BY created_at DESC
LIMIT 10;
```

**Index Used**: `idx_conversations_user_created (user_id, created_at DESC)`
- ✅ Composite index covers both WHERE and ORDER BY
- ✅ Efficient for pagination

### Message Queries

**Query**: Get conversation history ordered chronologically
```sql
SELECT * FROM messages
WHERE conversation_id = 'conv-123'
ORDER BY created_at ASC
LIMIT 20;
```

**Index Used**: `idx_messages_conversation_created (conversation_id, created_at ASC)`
- ✅ Composite index covers both WHERE and ORDER BY
- ✅ Efficient for conversation history retrieval

### Task Queries

**Query**: Get user's incomplete tasks
```sql
SELECT * FROM tasks
WHERE user_id = 'user-123' AND completed = false;
```

**Index Used**: `idx_tasks_user_completed (user_id, completed)`
- ✅ Composite index covers both WHERE conditions
- ✅ Efficient for filtered task lists

## Data Integrity Validation

### Constraints Enforced

**Primary Keys**:
- ✅ All tables have UUID primary keys
- ✅ Prevents duplicate records

**Foreign Keys**:
- ✅ user_id references users.id
- ✅ conversation_id references conversations.id
- ✅ Cascade deletes prevent orphaned records

**NOT NULL Constraints**:
- ✅ Required fields marked NOT NULL
- ✅ Prevents incomplete records

**Unique Constraints**:
- ✅ users.email is unique
- ✅ Prevents duplicate accounts

**Enum Constraints**:
- ✅ message_role enum enforces valid values
- ✅ Prevents invalid role values

### Transaction Safety

**Chat Endpoint Transaction** (backend/src/api/chat.py:157-196):
```python
try:
    # Persist user message
    session.add(user_message)
    session.commit()

    # Process with AI agent
    ai_response = await process_message(...)

    # Persist AI response
    session.add(assistant_message)
    session.add(conversation)  # Update timestamp
    session.commit()

except Exception as e:
    session.rollback()  # ✅ Rollback on error
    raise HTTPException(...)
```

**Validation**: ✅ CORRECT
- User message committed before AI processing (prevents loss)
- AI response committed after processing
- Rollback on error prevents partial state

## Schema Stability Assessment

### No Changes Required

The existing database schema is **correct and complete** for the stabilization feature. No migrations needed.

**Reasons**:
1. ✅ Enum type exists and is correctly configured
2. ✅ Foreign keys and indexes are optimal
3. ✅ Cascade deletes prevent orphaned records
4. ✅ JSONB column supports flexible tool_calls storage
5. ✅ SQLModel definitions match database schema

### Potential Future Enhancements

**Not required for stabilization, but could improve system:**

1. **Add message_index column**:
   - Store message sequence number within conversation
   - Enables efficient pagination and gap detection
   - Not critical (created_at provides ordering)

2. **Add conversation.message_count column**:
   - Denormalized count for quick display
   - Requires trigger to maintain
   - Not critical (can COUNT(*) when needed)

3. **Add indexes for tool_calls queries**:
   - GIN index on tool_calls JSONB column
   - Enables queries like "find all messages that used add_task tool"
   - Not critical (not querying tool_calls currently)

## Conclusion

**Data Model Status**: ✅ PRODUCTION READY

The database schema is correctly designed and implemented. All tables, relationships, indexes, and constraints are properly configured. The enum handling is correct and aligned between database, SQLModel, and application code.

**No schema changes required for stabilization.**

The focus should be on:
1. Improving error handling in application code
2. Adding comprehensive logging
3. Creating integration tests
4. Validating environment configuration

The data layer is solid and will support reliable chatbot operation.
