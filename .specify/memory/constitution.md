<!--
Sync Impact Report:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Version Change: 1.0.0 → 2.0.0
Change Type: MAJOR - Backward-incompatible architecture shift from traditional REST to MCP-based stateless chat

Principles Modified:
  I. Agentic Development Workflow - UNCHANGED (same SDD approach)
  II. Security-First Architecture - UPDATED (added JWT validation on chat endpoint)
  III. RESTful API Design Standards → Stateless Chat Architecture (REPLACED - breaking change)
  IV. Stateless JWT Authentication - UPDATED (integrated with chat endpoint)
  V. Multi-User Persistent Storage → Database-Persisted State Management (EXPANDED - added conversation/message models)

Principles Added:
  VI. MCP Tool Integration
  VII. Natural Language Interface
  VIII. Conversation Continuity

Sections Modified:
  - Technology Stack Constraints → Added OpenAI Agents SDK, MCP SDK, ChatKit
  - Authentication & Authorization Standards → Added chat endpoint authorization
  - Success Criteria & Acceptance Gates → Replaced CRUD with NL task management

Templates Status:
  ✅ .specify/templates/plan-template.md - Constitution Check section updated
  ✅ .specify/templates/spec-template.md - Functional requirements aligned with MCP architecture
  ✅ .specify/templates/tasks-template.md - Task categorization supports MCP tools and stateless patterns
  ⚠️ CLAUDE.md - Agent coordination strategy needs review for MCP integration

Follow-up TODOs:
  - Update CLAUDE.md to reflect MCP-first development workflow
  - Create ADR for Phase II→Phase III architecture migration
  - Document migration path for existing task data
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
-->

# Todo AI Chatbot with MCP Architecture Constitution

## Core Principles

### I. Agentic Development Workflow

All code MUST be generated through Claude Code and Spec-Kit Plus following the Spec-Driven Development (SDD) workflow. Manual coding is prohibited.

**Required Workflow:**
- Write specification using `/sp.specify`
- Generate implementation plan via `/sp.plan`
- Break plan into tasks with `/sp.tasks`
- Implement via Claude Code agents (auth-security-architect, neon-db-architect, fastapi-backend, nextjs-ui-builder)
- Document all architectural decisions with `/sp.adr` when significant choices are made

**Rationale:** Ensures consistency, traceability, and leverages AI-assisted development for quality and velocity. All prompts and iterations are recorded for review and learning.

### II. Security-First Architecture

User data isolation MUST be enforced at every layer. Each user can only access their own data.

**Non-Negotiable Rules:**
- Every API endpoint MUST validate JWT token before processing
- User ID from JWT MUST match user ID in request URL/payload
- Database queries MUST filter by authenticated user ID
- 401 Unauthorized MUST be returned for missing/invalid tokens
- 403 Forbidden MUST be returned when user ID mismatch detected
- Zero authentication bypass vulnerabilities tolerated
- All secrets MUST be stored in environment variables, never hardcoded
- HTTPS-only in production environments
- Chat endpoint MUST verify user_id in URL matches JWT token payload

**Rationale:** Multi-user applications require strict security boundaries to prevent data leaks and unauthorized access. Security violations are deployment blockers.

### III. Stateless Chat Architecture

Server MUST maintain zero in-memory state between requests. All state persisted to database.

**Non-Negotiable Rules:**
- No in-memory conversation history storage
- No session state stored on server
- Every chat request MUST:
  1. Fetch conversation history from database
  2. Process message with AI agent
  3. Persist new messages to database
  4. Return response
- Server restarts MUST NOT lose conversation context
- All MCP tool calls MUST be database-backed and idempotent
- Chat endpoint: `POST /api/{user_id}/chat`
- Request format: `{"message": "user input text", "conversation_id": "optional-uuid"}`
- Response format: `{"response": "AI reply", "conversation_id": "uuid", "tool_calls": [...]}`

**Stateless Cycle (MANDATORY):**
```
1. Client sends message → POST /api/{user_id}/chat
2. Server validates JWT token
3. Server fetches conversation history from database (by conversation_id)
4. Server sends history + new message to OpenAI Agents SDK
5. AI processes with MCP tools (all database-backed)
6. Server persists AI response and tool calls to database
7. Server returns response to client
8. Server forgets everything (no state retained)
```

**Rationale:** Stateless design enables horizontal scaling, eliminates memory leaks, ensures data durability, and prevents context loss during deployment or crashes.

### IV. Stateless JWT Authentication

Authentication MUST use JWT (JSON Web Tokens) issued by Better Auth with 7-day expiry.

**Implementation Requirements:**
- Better Auth configured with JWT plugin for token generation
- Shared secret `BETTER_AUTH_SECRET` MUST be identical across frontend and backend
- JWT tokens contain: user ID, email, expiration timestamp, signature
- Tokens transmitted via `Authorization: Bearer <token>` header
- Backend MUST verify token signature using shared secret on every request
- Token expiry MUST be enforced (7-day maximum lifetime)
- Refresh token mechanism SHOULD be implemented for better UX
- Failed authentication MUST return 401 with clear error message

**Chat Endpoint Token Validation (MANDATORY):**
1. Extract `Authorization` header from request
2. Parse `Bearer <token>` format
3. Verify JWT signature using `BETTER_AUTH_SECRET`
4. Check token expiration timestamp
5. Decode user_id from token payload
6. Extract user_id from request URL path (`/api/{user_id}/chat`)
7. Compare token user_id === URL user_id
8. Return 401 if token invalid/expired
9. Return 403 if user_id mismatch
10. Proceed only if all checks pass

**Rationale:** Stateless JWT authentication scales horizontally without session storage, enables microservices architecture, and provides cryptographic security guarantees.

### V. Database-Persisted State Management

All data MUST be stored in Neon Serverless PostgreSQL with proper relational integrity. Zero ephemeral state allowed.

**Database Requirements:**
- Neon Serverless PostgreSQL as single source of truth
- SQLModel ORM for type-safe database operations
- Database schema MUST be normalized (at minimum 3NF)
- Foreign key relationships MUST be enforced via constraints
- Migrations MUST be versioned and reversible
- Connection pooling MUST be configured for serverless environment
- Indexes MUST be created on foreign keys and frequently queried columns

**Schema Requirements (Minimum):**

**Users Table:**
- `id` (PK, UUID)
- `email` (unique, not null)
- `password_hash` (not null)
- `created_at` (timestamp, not null)
- `updated_at` (timestamp, not null)

**Tasks Table (from Phase II):**
- `id` (PK, UUID)
- `user_id` (FK → users.id, not null, indexed)
- `title` (varchar, not null)
- `description` (text, nullable)
- `completed` (boolean, default false)
- `priority` (varchar, nullable)
- `due_date` (date, nullable)
- `created_at` (timestamp, not null)
- `updated_at` (timestamp, not null)

**Conversations Table (Phase III):**
- `id` (PK, UUID)
- `user_id` (FK → users.id, not null, indexed)
- `title` (varchar, nullable, auto-generated from first message)
- `created_at` (timestamp, not null)
- `updated_at` (timestamp, not null)

**Messages Table (Phase III):**
- `id` (PK, UUID)
- `conversation_id` (FK → conversations.id, not null, indexed)
- `role` (enum: 'user' | 'assistant' | 'system', not null)
- `content` (text, not null)
- `tool_calls` (jsonb, nullable, stores MCP tool invocations)
- `created_at` (timestamp, not null)

**Cascade Rules:**
- Delete user → cascade delete conversations, tasks
- Delete conversation → cascade delete messages

**Rationale:** Persistent storage with referential integrity prevents data corruption, enables complex queries, provides ACID guarantees, and ensures conversation continuity across server restarts.

### VI. MCP Tool Integration

All task management MUST be performed via MCP (Model Context Protocol) tools. Direct database manipulation prohibited in chat context.

**Mandatory MCP Tools:**
- `add_task`: Create new task (requires: title, optional: description, priority, due_date)
- `list_tasks`: Retrieve all tasks for user (optional filters: completed, priority)
- `complete_task`: Mark task as completed (requires: task_id)
- `delete_task`: Remove task (requires: task_id)
- `update_task`: Modify task fields (requires: task_id, at least one field to update)

**Tool Implementation Rules:**
- Each tool MUST be idempotent (same input → same outcome)
- Each tool MUST be database-backed (no in-memory state)
- Each tool MUST validate user_id ownership before mutation
- Each tool MUST return structured JSON response
- Each tool MUST handle errors gracefully (task not found, invalid input, etc.)
- Tool calls MUST be logged in messages.tool_calls for audit trail

**Tool Response Format:**
```json
{
  "success": true,
  "data": {...},
  "message": "Friendly confirmation for user"
}
```

**Rationale:** MCP tools provide standardized, secure, auditable interface for AI-driven task manipulation. Tool abstraction enables testing, monitoring, and future extensibility.

### VII. Natural Language Interface

Users MUST interact via natural language commands. No manual form inputs for task management.

**Supported Natural Language Patterns:**
- "Add a task to buy groceries tomorrow"
- "Show me all my incomplete tasks"
- "Mark the groceries task as done"
- "Delete the task about cleaning"
- "Update my project deadline to next Friday"

**AI Agent Requirements:**
- OpenAI Agents SDK MUST interpret natural language intent
- AI MUST select appropriate MCP tool based on user input
- AI MUST extract parameters from natural language (title, priority, due date, etc.)
- AI MUST confirm actions with friendly responses
- AI MUST handle ambiguous input by asking clarifying questions
- AI MUST provide helpful error messages when tools fail

**User Experience Standards:**
- Confirmations: "✅ Task 'Buy groceries' added with priority high and due date tomorrow."
- Errors: "❌ I couldn't find a task matching 'project report'. Could you be more specific?"
- Clarifications: "Did you want to mark 'groceries' as complete or delete it?"

**Rationale:** Natural language interface eliminates learning curve, matches user mental model, and enables rapid task management without context switching.

### VIII. Conversation Continuity

Conversation history MUST persist across sessions and server restarts.

**Continuity Requirements:**
- Each conversation has unique UUID identifier
- Client MUST send conversation_id with every message (except first message in new conversation)
- If conversation_id not provided, server creates new conversation
- Server MUST load full conversation history from database before processing
- Server MUST append new messages (user + assistant) to conversation
- Conversation history MUST be sent to OpenAI Agents SDK for context
- User can resume conversation from any device (same conversation_id)

**History Loading Strategy:**
- Load last N messages (default: 50) for context window efficiency
- Order by created_at ascending
- Include role, content, tool_calls for each message

**Rationale:** Conversation continuity enables multi-turn interactions, context-aware AI responses, and seamless user experience across sessions and devices.

## Technology Stack Constraints

### Mandatory Technologies

**Frontend:**
- OpenAI ChatKit (pre-built chat UI components)
- Next.js 16+ (App Router architecture)
- React 18+
- TypeScript for type safety
- Tailwind CSS for styling

**Backend:**
- Python 3.11+
- FastAPI framework
- SQLModel ORM (combines SQLAlchemy and Pydantic)
- Uvicorn ASGI server

**AI/MCP:**
- OpenAI Agents SDK (for natural language processing and tool calling)
- Official MCP SDK (for tool protocol implementation)

**Database:**
- Neon Serverless PostgreSQL
- Connection pooling via pgBouncer or Neon's built-in pooler

**Authentication:**
- Better Auth with JWT plugin (from Phase II)
- bcrypt or Argon2 for password hashing

**Development:**
- Claude Code for all code generation
- Spec-Kit Plus for specification workflow
- Git for version control

### Prohibited Technologies

- No manual coding (all via Claude Code agents)
- No session-based authentication (JWT required)
- No NoSQL databases (PostgreSQL required for ACID compliance)
- No GraphQL (RESTful + chat endpoint required)
- No in-memory state storage (database persistence required)
- No client-side tool execution (server-side MCP tools only)

**Rationale:** Technology constraints ensure architectural consistency, reduce complexity, and align with project requirements and team expertise.

## Authentication & Authorization Standards

### User Signup Flow

1. User submits email + password via frontend form
2. Frontend validates format (email regex, password strength)
3. Frontend calls `POST /api/auth/signup` with credentials
4. Backend validates uniqueness of email
5. Backend hashes password with bcrypt (cost factor 12)
6. Backend creates user record in database
7. Backend generates JWT token via Better Auth
8. Backend returns token + user info (excluding password)
9. Frontend stores token securely
10. Frontend redirects to chat interface

### User Signin Flow

1. User submits email + password via frontend form
2. Frontend calls `POST /api/auth/signin` with credentials
3. Backend retrieves user by email
4. Backend verifies password hash using bcrypt
5. Backend generates fresh JWT token (7-day expiry)
6. Backend returns token + user info
7. Frontend stores token securely
8. Frontend redirects to chat interface

### Chat Endpoint Authorization

**Every chat request MUST:**
1. Extract `Authorization` header from request
2. Parse `Bearer <token>` format
3. Verify JWT signature using `BETTER_AUTH_SECRET`
4. Check token expiration timestamp
5. Decode user_id from token payload
6. Extract user_id from request URL path (`/api/{user_id}/chat`)
7. Compare token user_id === URL user_id
8. Return 401 if token invalid/expired
9. Return 403 if user_id mismatch
10. Proceed with chat processing only if all checks pass

**Rationale:** Multi-layered authorization prevents privilege escalation, ensures users cannot access other users' conversations/tasks, and provides defense in depth.

## Success Criteria & Acceptance Gates

### Complete User Journey (MANDATORY)

All features MUST support the complete user lifecycle:

1. **Signup**: New user creates account
2. **Login**: User authenticates and receives JWT token
3. **Chat**: User sends natural language commands to manage tasks
4. **Task Management**: AI processes commands via MCP tools
5. **Conversation Continuity**: User resumes conversation across sessions
6. **Logout**: User invalidates session (optional: token revocation)

**Acceptance Test:** Manual walkthrough of complete journey MUST succeed before deployment.

### Natural Language Task Management (MANDATORY)

All MCP tools MUST be invocable via natural language:

- ✅ **Add Task**: "Add task to [title]" → invokes add_task tool
- ✅ **List Tasks**: "Show my tasks" → invokes list_tasks tool
- ✅ **Complete Task**: "Mark [task] as done" → invokes complete_task tool
- ✅ **Delete Task**: "Delete [task]" → invokes delete_task tool
- ✅ **Update Task**: "Change [task] deadline to [date]" → invokes update_task tool

**Acceptance Test:** 5 sample natural language commands MUST correctly invoke tools and return friendly confirmations.

### Stateless Operation (MANDATORY)

- ✅ No in-memory state persisted between requests
- ✅ Server restart does NOT lose conversation history
- ✅ Conversation history loaded from database on each request
- ✅ All messages and tool calls persisted to database
- ✅ Stateless cycle validates: fetch → process → store → respond

**Acceptance Test:** Restart server mid-conversation, send new message, verify history retained.

### Security Gates (MANDATORY - BLOCKS DEPLOYMENT)

- ✅ Each user sees ONLY their own tasks and conversations (no data leakage)
- ✅ Unauthenticated requests return 401 status
- ✅ JWT verification on chat endpoint (no bypass routes)
- ✅ Zero authentication bypass vulnerabilities
- ✅ User ID validation prevents privilege escalation (403 on mismatch)
- ✅ Secrets not hardcoded (`.env` validation)
- ✅ Tool calls validate user ownership before mutation

**Acceptance Test:** Security audit script MUST pass all checks.

### Data Integrity (MANDATORY)

- ✅ Database properly normalized (3NF minimum)
- ✅ Foreign key constraints enforced
- ✅ CASCADE delete configured
- ✅ Indexes on foreign keys
- ✅ NOT NULL constraints on required fields
- ✅ Conversation and message tables properly linked
- ✅ Tool call audit trail stored in messages.tool_calls

**Acceptance Test:** Database schema validation script MUST pass.

### Conversation Continuity (MANDATORY)

- ✅ Conversation history persists across server restarts
- ✅ Users can resume conversations with conversation_id
- ✅ AI maintains context from previous messages
- ✅ Tool calls visible in conversation history
- ✅ ChatKit UI displays seamless conversation flow

**Acceptance Test:** Start conversation, restart server, resume conversation with context.

### Error Handling (MANDATORY)

- ✅ Task not found → friendly error message ("I couldn't find that task")
- ✅ Invalid input → clarifying question ("Did you mean [X]?")
- ✅ Tool failure → graceful degradation ("I couldn't complete that action. Please try again.")
- ✅ Token expiry → clear error with refresh prompt
- ✅ Database errors → logged and user-friendly message returned

**Acceptance Test:** Trigger each error scenario, verify friendly responses.

### ChatKit Integration (MANDATORY)

- ✅ ChatKit UI renders conversation thread
- ✅ User input sends to `/api/{user_id}/chat`
- ✅ AI responses display in ChatKit message bubbles
- ✅ Tool calls visible in chat (optional: show as system messages)
- ✅ Conversation history loads on page refresh
- ✅ Responsive design for mobile and desktop

**Acceptance Test:** ChatKit UI functional and displays full conversation flow.

## Governance

### Amendment Procedure

1. **Proposal**: Document proposed change with rationale in ADR
2. **Review**: Team reviews impact on existing principles and templates
3. **Version Bump**: Determine MAJOR/MINOR/PATCH increment
4. **Template Sync**: Update all dependent templates (plan, spec, tasks)
5. **Approval**: Stakeholder sign-off required
6. **Migration**: Document breaking changes and migration path
7. **Commit**: Update constitution with new version and date

### Versioning Policy

- **MAJOR** (X.0.0): Backward-incompatible principle removal or redefinition (requires migration plan)
- **MINOR** (0.X.0): New principle added or materially expanded guidance (backward compatible)
- **PATCH** (0.0.X): Clarifications, wording fixes, typos (no semantic change)

### Compliance Review

- All feature specifications MUST reference constitution principles
- All implementation plans MUST include "Constitution Check" section
- All PRs/code reviews MUST verify compliance with principles
- Security gates MUST pass before deployment approval
- Violations MUST be documented in "Complexity Tracking" with justification

### Enforcement

- **Constitution supersedes all other practices** - principles are non-negotiable
- Complexity MUST be justified if constitution check fails
- Use `CLAUDE.md` for agent-specific runtime development guidance
- PHRs (Prompt History Records) capture all user interactions for audit trail
- ADRs (Architectural Decision Records) document significant technical choices

**Version**: 2.0.0 | **Ratified**: 2026-01-19 | **Last Amended**: 2026-01-29
