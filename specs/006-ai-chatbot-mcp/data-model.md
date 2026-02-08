# Data Model: Todo AI Chatbot with MCP Architecture

**Feature**: 006-ai-chatbot-mcp
**Phase**: 1 (Design & Contracts)
**Date**: 2026-01-29

## Entity-Relationship Overview

```
User (Phase II)
  ├─── has many ───> Conversation
  └─── has many ───> Task (Phase II)

Conversation
  ├─── belongs to ───> User
  └─── has many ───> Message

Message
  └─── belongs to ───> Conversation

Task (Phase II)
  └─── belongs to ───> User
```

## Entities

### User (Existing - Phase II)

**Purpose**: Represents an authenticated user account

**Fields**:
- `id`: UUID, Primary Key
- `email`: String(255), Unique, Not Null
- `password_hash`: String(255), Not Null
- `created_at`: Timestamp, Not Null, Default: NOW()
- `updated_at`: Timestamp, Not Null, Default: NOW(), On Update: NOW()

**Relationships**:
- Has many `Conversation` (one-to-many)
- Has many `Task` (one-to-many, existing from Phase II)

**Validation Rules**:
- Email must match regex: `^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$`
- Password hash generated via bcrypt with cost factor 12
- Email is case-insensitive (normalized to lowercase on insert)

**Indexes**:
- Primary key index on `id`
- Unique index on `email`

---

### Conversation (NEW)

**Purpose**: Represents a chat session between user and AI agent

**Fields**:
- `id`: UUID, Primary Key
- `user_id`: UUID, Foreign Key → User.id, Not Null, Indexed
- `title`: String(200), Nullable (auto-generated from first message)
- `created_at`: Timestamp, Not Null, Default: NOW()
- `updated_at`: Timestamp, Not Null, Default: NOW(), On Update: NOW()

**Relationships**:
- Belongs to `User` (many-to-one via `user_id`)
- Has many `Message` (one-to-many)

**Validation Rules**:
- `title` auto-generated from first user message (first 50 characters or AI summary)
- If title is null, display as "New Conversation" in UI
- UUID generated via `uuid.uuid4()` in Python

**Cascade Rules**:
- ON DELETE CASCADE: When user deleted, all conversations deleted
- When conversation deleted, all messages deleted (enforced via Message FK)

**Indexes**:
- Primary key index on `id`
- Foreign key index on `user_id` (frequent joins and filters)
- Composite index on `(user_id, created_at DESC)` for conversation list queries

**State Transitions**:
- Created: New conversation created when user sends first message without conversation_id
- Active: Conversation receives messages
- Archived: Soft delete (future enhancement, not in current scope)

**Example SQL**:
```sql
CREATE TABLE conversations (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(200),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_conversations_user_id ON conversations(user_id);
CREATE INDEX idx_conversations_user_created ON conversations(user_id, created_at DESC);
```

---

### Message (NEW)

**Purpose**: Represents a single message in a conversation (user or AI response)

**Fields**:
- `id`: UUID, Primary Key
- `conversation_id`: UUID, Foreign Key → Conversation.id, Not Null, Indexed
- `role`: Enum('user', 'assistant', 'system'), Not Null
- `content`: Text, Not Null
- `tool_calls`: JSONB, Nullable (stores array of MCP tool invocations)
- `created_at`: Timestamp, Not Null, Default: NOW()

**Relationships**:
- Belongs to `Conversation` (many-to-one via `conversation_id`)

**Validation Rules**:
- `role` must be one of: 'user', 'assistant', 'system'
- `content` max length: 10,000 characters (prevents abuse)
- `tool_calls` must be valid JSON array or null
- `created_at` is immutable (no updates after insert)

**Cascade Rules**:
- ON DELETE CASCADE: When conversation deleted, all messages deleted

**Indexes**:
- Primary key index on `id`
- Foreign key index on `conversation_id` (frequent joins)
- Composite index on `(conversation_id, created_at ASC)` for chronological message ordering

**Tool Calls Structure** (JSONB):
```json
[
  {
    "tool": "add_task",
    "parameters": {
      "title": "buy groceries",
      "due_date": "2026-01-30"
    },
    "result": {
      "success": true,
      "task_id": "abc-123",
      "status": "incomplete",
      "title": "buy groceries"
    },
    "timestamp": "2026-01-29T10:30:00Z"
  }
]
```

**Example SQL**:
```sql
CREATE TYPE message_role AS ENUM ('user', 'assistant', 'system');

CREATE TABLE messages (
    id UUID PRIMARY KEY,
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role message_role NOT NULL,
    content TEXT NOT NULL,
    tool_calls JSONB,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_messages_conversation_id ON messages(conversation_id);
CREATE INDEX idx_messages_conversation_created ON messages(conversation_id, created_at ASC);
```

---

### Task (Existing - Phase II)

**Purpose**: Represents a todo item managed by user

**Fields**:
- `id`: UUID, Primary Key
- `user_id`: UUID, Foreign Key → User.id, Not Null, Indexed
- `title`: String(255), Not Null
- `description`: Text, Nullable
- `completed`: Boolean, Not Null, Default: false
- `priority`: String(50), Nullable
- `due_date`: Date, Nullable
- `created_at`: Timestamp, Not Null, Default: NOW()
- `updated_at`: Timestamp, Not Null, Default: NOW(), On Update: NOW()

**Relationships**:
- Belongs to `User` (many-to-one via `user_id`)

**Validation Rules**:
- `title` required, max 255 characters
- `priority` if provided, must be one of: 'low', 'medium', 'high'
- `due_date` must be present or future date (not in past)

**Indexes**:
- Primary key index on `id`
- Foreign key index on `user_id`
- Composite index on `(user_id, completed)` for filtering incomplete tasks

**MCP Tool Access**:
- All MCP tools query this table with `WHERE user_id = ?` filter
- Tools never modify user_id (enforced at application layer)

## Database Normalization

**Current Normal Form**: 3NF (Third Normal Form)

### Normalization Analysis:

1. **1NF (First Normal Form)**:
   - ✅ All fields contain atomic values (no multi-valued attributes)
   - ✅ No repeating groups
   - ✅ Primary keys defined for all tables

2. **2NF (Second Normal Form)**:
   - ✅ All non-key attributes fully functionally dependent on primary key
   - ✅ No partial dependencies (all tables have single-column PKs)

3. **3NF (Third Normal Form)**:
   - ✅ No transitive dependencies
   - ✅ All non-key attributes depend only on primary key
   - Example: Conversation.title depends on Conversation.id (not on User.id through user_id FK)

### Justification for Schema Design:

- **Conversation** entity separates chat sessions from users (avoids user table bloat)
- **Message** entity separates individual messages from conversations (enables efficient history queries)
- **Tool calls stored in JSONB**: Denormalized for flexibility (MCP tool schemas may evolve); acceptable trade-off for audit trail
- **Task** entity remains unchanged from Phase II (stable, well-normalized)

## Query Patterns

### Frequent Queries (Optimized):

1. **Load conversation history**:
   ```sql
   SELECT * FROM messages
   WHERE conversation_id = ?
   ORDER BY created_at ASC
   LIMIT 20;
   ```
   - Uses composite index `idx_messages_conversation_created`
   - Expected rows: 0-20 (limited)
   - Execution time: <10ms

2. **Create new conversation**:
   ```sql
   INSERT INTO conversations (id, user_id, created_at, updated_at)
   VALUES (?, ?, NOW(), NOW())
   RETURNING *;
   ```
   - Single insert, no joins
   - Execution time: <5ms

3. **List user's conversations**:
   ```sql
   SELECT * FROM conversations
   WHERE user_id = ?
   ORDER BY created_at DESC
   LIMIT 10;
   ```
   - Uses composite index `idx_conversations_user_created`
   - Expected rows: 0-100
   - Execution time: <20ms

4. **Persist user message + AI response** (transaction):
   ```sql
   BEGIN;
   INSERT INTO messages (id, conversation_id, role, content, created_at)
   VALUES (?, ?, 'user', ?, NOW());
   INSERT INTO messages (id, conversation_id, role, content, tool_calls, created_at)
   VALUES (?, ?, 'assistant', ?, ?, NOW());
   COMMIT;
   ```
   - Two inserts in transaction
   - Execution time: <15ms

5. **MCP Tool: List tasks**:
   ```sql
   SELECT id, title, completed, priority, due_date
   FROM tasks
   WHERE user_id = ? AND completed = false
   ORDER BY created_at DESC;
   ```
   - Uses composite index `idx_tasks_user_completed`
   - Expected rows: 0-100
   - Execution time: <10ms

## Migration Strategy

### Migration 003: Add Conversations and Messages Tables

**File**: `backend/migrations/versions/003_add_conversations_messages.py`

**Actions**:
1. Create `message_role` enum type
2. Create `conversations` table with indexes
3. Create `messages` table with indexes
4. No data migration needed (new tables, no existing data)

**Rollback**:
1. Drop `messages` table (cascades foreign keys)
2. Drop `conversations` table
3. Drop `message_role` enum type

**Validation**:
- Test foreign key constraints work correctly
- Test CASCADE delete propagates as expected
- Verify indexes created successfully

## Performance Considerations

### Expected Data Volume (100 concurrent users):
- **Users**: ~1,000 total users
- **Conversations**: ~100 conversations per user = 100,000 total
- **Messages**: ~50 messages per conversation = 5,000,000 total
- **Tasks**: ~50 tasks per user = 50,000 total

### Index Strategy:
- **Primary keys**: B-tree indexes for fast lookups
- **Foreign keys**: Indexed for join performance
- **Composite indexes**: Optimized for frequent query patterns (user_id + created_at)

### Query Optimization:
- **LIMIT clauses**: Prevent full table scans (conversation history limited to 20 messages)
- **Selective projections**: Only select needed columns (not SELECT *)
- **Connection pooling**: Reuse database connections (SQLAlchemy pool size: 10)

### Storage Estimates:
- **Conversation**: ~200 bytes per row
- **Message**: ~500 bytes per row (average message length)
- **Total DB size** (with indexes): ~5GB for 100 concurrent users over 1 year

## Security Considerations

### Data Access Control:
- **User isolation**: All queries MUST filter by authenticated user_id
- **Conversation ownership**: Verify conversation.user_id matches JWT user_id before loading messages
- **Message integrity**: Messages are immutable (no updates, only inserts)
- **Tool call audit**: Tool calls logged in messages.tool_calls for security review

### SQL Injection Prevention:
- **Parameterized queries**: All SQL uses placeholders (?, :param) never string concatenation
- **ORM usage**: SQLModel prevents SQL injection via parameterized queries
- **Input validation**: Pydantic schemas validate all inputs before database access

### Data Retention:
- **Soft delete** (future enhancement): Add `deleted_at` timestamp for GDPR compliance
- **Hard delete**: CASCADE rules ensure complete data removal when user deleted
- **Backup strategy**: Neon PostgreSQL automatic backups (point-in-time recovery)

## Summary

- **New tables**: 2 (Conversation, Message)
- **Modified tables**: 0 (Task and User unchanged)
- **New indexes**: 5 (3 on Conversation, 2 on Message)
- **Normal form**: 3NF (fully normalized)
- **Migration complexity**: Low (no data migration, straightforward schema)
- **Query performance**: Optimized for stateless architecture (fast reads, minimal writes)
