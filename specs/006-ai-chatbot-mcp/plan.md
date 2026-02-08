# Implementation Plan: Todo AI Chatbot with MCP Architecture

**Branch**: `006-ai-chatbot-mcp` | **Date**: 2026-01-29 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/006-ai-chatbot-mcp/spec.md`

## Summary

Build a stateless conversational AI chatbot that enables users to manage todos through natural language commands. The system integrates OpenAI Agents SDK with MCP (Model Context Protocol) tools for task operations, persists all conversation history to Neon PostgreSQL, and maintains zero in-memory state between requests. Users interact via ChatKit UI, sending messages like "Add task to buy groceries tomorrow" which the AI agent interprets and executes using 5 MCP tools (add_task, list_tasks, complete_task, delete_task, update_task). All operations are authenticated via JWT tokens from Phase II, and conversation continuity is preserved across server restarts.

## Technical Context

**Language/Version**: Python 3.11+ (backend), TypeScript 5.x (frontend)
**Primary Dependencies**: FastAPI 0.104+, OpenAI Agents SDK 1.0+, Official MCP SDK 1.0+, SQLModel 0.14+, OpenAI ChatKit (React), Better Auth 1.4+ (Phase II)
**Storage**: Neon Serverless PostgreSQL (existing Phase II database + new Conversation/Message tables)
**Testing**: pytest (backend unit/integration), Jest/React Testing Library (frontend), manual NLP variation testing
**Target Platform**: Linux server (backend), modern browsers (frontend)
**Project Type**: Web application (existing backend/ and frontend/ directories from Phase II)
**Performance Goals**: <3s response time (95th percentile), 100 concurrent users, 90% NL command accuracy
**Constraints**: Zero in-memory state (stateless), 20-message conversation history limit, GPT-3.5-turbo for cost optimization
**Scale/Scope**: Single-tenant per user, 5 MCP tools, 48 functional requirements, 6 user stories (3 P1, 1 P2, 2 P3)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Principle I: Agentic Development Workflow
- ✅ **PASS**: All code will be generated via Claude Code agents (neon-db-architect, fastapi-backend, nextjs-ui-builder)
- ✅ **PASS**: Following SDD workflow: spec (complete) → plan (this document) → tasks → implementation
- ✅ **PASS**: ADRs will be created for significant decisions (MCP integration, agent model selection)

### Principle II: Security-First Architecture
- ✅ **PASS**: JWT validation on chat endpoint (FR-002, FR-003, FR-004)
- ✅ **PASS**: User ID matching URL vs token payload (FR-003: 403 on mismatch)
- ✅ **PASS**: Database queries filter by user_id (FR-024: all MCP tools validate ownership)
- ✅ **PASS**: All secrets in environment variables (OPENAI_API_KEY, BETTER_AUTH_SECRET, DATABASE_URL)
- ✅ **PASS**: Zero authentication bypass (chat endpoint requires valid JWT)

### Principle III: Stateless Chat Architecture
- ✅ **PASS**: Zero in-memory state (FR-012: all state in database)
- ✅ **PASS**: Stateless cycle implemented:
  1. Fetch conversation history from database (FR-007)
  2. Process message with AI agent (FR-013)
  3. Persist messages to database (FR-008, FR-009)
  4. Return response (FR-005)
- ✅ **PASS**: Chat endpoint `POST /api/{user_id}/chat` (FR-001)
- ✅ **PASS**: Request/response format matches constitution (FR-001, FR-005)
- ✅ **PASS**: Server restarts don't lose context (User Story 6 validates this)

### Principle IV: Stateless JWT Authentication
- ✅ **PASS**: JWT token validation on every request (FR-002)
- ✅ **PASS**: Token signature verification (FR-002: using BETTER_AUTH_SECRET)
- ✅ **PASS**: Token expiry enforcement (FR-004: 401 on expired token)
- ✅ **PASS**: User ID comparison (FR-003: token user_id === URL user_id)
- ✅ **PASS**: 401/403 error handling (FR-004, FR-003)

### Principle V: Database-Persisted State Management
- ✅ **PASS**: Neon PostgreSQL as single source of truth (FR-028, FR-029)
- ✅ **PASS**: SQLModel ORM (specified in dependencies)
- ✅ **PASS**: Foreign key relationships (FR-030, FR-031: conversations.user_id → users.id, messages.conversation_id → conversations.id)
- ✅ **PASS**: CASCADE delete rules (FR-032, FR-033)
- ✅ **PASS**: Indexes on foreign keys (required by constitution, will be enforced in migrations)
- ✅ **PASS**: Normalized schema (3NF: Conversation, Message, Task, User entities)

### Principle VI: MCP Tool Integration
- ✅ **PASS**: 5 mandatory MCP tools implemented (FR-019 to FR-023: add_task, list_tasks, complete_task, delete_task, update_task)
- ✅ **PASS**: User ID ownership validation (FR-024: prevent cross-user access)
- ✅ **PASS**: Idempotent tools (FR-025: same input → same outcome)
- ✅ **PASS**: Structured JSON response format (FR-026: success, data, message)
- ✅ **PASS**: Tool call audit trail (FR-027: messages.tool_calls JSONB)

### Principle VII: Natural Language Interface
- ✅ **PASS**: Natural language command support (User Stories 1-5 define NL patterns)
- ✅ **PASS**: AI intent interpretation (FR-014: select appropriate MCP tool)
- ✅ **PASS**: Parameter extraction from NL (FR-015: title, description, priority, due_date)
- ✅ **PASS**: Friendly confirmation messages (FR-016: SC-007 requires 100% confirmations)
- ✅ **PASS**: Error messages and clarifications (FR-017, FR-018, FR-044 to FR-046)

### Principle VIII: Conversation Continuity
- ✅ **PASS**: Conversation UUID identifier (FR-001: conversation_id in request/response)
- ✅ **PASS**: Conversation history persistence (FR-007: load from database)
- ✅ **PASS**: Message persistence (FR-008, FR-009: user and assistant messages stored)
- ✅ **PASS**: Context maintained across sessions (User Story 6: server restart test)
- ✅ **PASS**: Cross-device conversation resume (SC-006: same conversation_id)

### Success Criteria Alignment
- ✅ **PASS**: Natural Language Task Management (SC-001: all 5 operations via NL)
- ✅ **PASS**: Stateless Operation (SC-005: zero in-memory state, SC-003: 100% retention)
- ✅ **PASS**: Security Gates (SC-009: user_id validation, no cross-user access)
- ✅ **PASS**: Data Integrity (FR-030 to FR-033: foreign keys, cascades)
- ✅ **PASS**: Conversation Continuity (SC-003, SC-006: persistence and resumption)
- ✅ **PASS**: ChatKit Integration (FR-036 to FR-043: UI components and API calls)

**Constitution Check Result**: ✅ ALL PRINCIPLES PASS - Ready for Phase 0 research

## Project Structure

### Documentation (this feature)

```text
specs/006-ai-chatbot-mcp/
├── plan.md              # This file (/sp.plan command output)
├── spec.md              # Feature specification (complete)
├── research.md          # Phase 0 output (to be generated)
├── data-model.md        # Phase 1 output (to be generated)
├── quickstart.md        # Phase 1 output (to be generated)
├── contracts/           # Phase 1 output (to be generated)
│   └── chat-endpoint.openapi.yaml
├── checklists/
│   └── requirements.md  # Spec validation (complete)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py              # Existing (Phase II)
│   │   ├── task.py              # Existing (Phase II)
│   │   ├── conversation.py      # NEW: Conversation model
│   │   └── message.py           # NEW: Message model
│   ├── mcp/
│   │   ├── __init__.py          # NEW: MCP module
│   │   ├── server.py            # NEW: MCP server initialization
│   │   └── tools/
│   │       ├── __init__.py
│   │       ├── add_task.py      # NEW: add_task tool
│   │       ├── list_tasks.py    # NEW: list_tasks tool
│   │       ├── complete_task.py # NEW: complete_task tool
│   │       ├── delete_task.py   # NEW: delete_task tool
│   │       └── update_task.py   # NEW: update_task tool
│   ├── agents/
│   │   ├── __init__.py          # NEW: Agent module
│   │   ├── chat_agent.py        # NEW: OpenAI Agent configuration
│   │   └── prompts.py           # NEW: System prompts
│   ├── api/
│   │   ├── __init__.py
│   │   ├── tasks.py             # Existing (Phase II)
│   │   ├── auth.py              # Existing (Phase II)
│   │   └── chat.py              # NEW: Chat endpoint
│   ├── auth/
│   │   ├── __init__.py          # Existing (Phase II)
│   │   ├── jwt.py               # Existing (Phase II)
│   │   └── middleware.py        # MODIFIED: Add chat endpoint auth
│   ├── config.py                # MODIFIED: Add OpenAI API key
│   ├── database.py              # Existing (Phase II)
│   └── main.py                  # MODIFIED: Register chat endpoint
├── migrations/
│   └── versions/
│       └── 003_add_conversations_messages.py  # NEW: Conversation/Message tables
├── tests/
│   ├── mcp/
│   │   └── test_tools.py        # NEW: MCP tool tests
│   ├── agents/
│   │   └── test_chat_agent.py   # NEW: Agent tests
│   ├── api/
│   │   └── test_chat.py         # NEW: Chat endpoint tests
│   └── integration/
│       └── test_stateless.py    # NEW: Server restart test
└── requirements.txt             # MODIFIED: Add openai, mcp-sdk

frontend/
├── app/
│   ├── chat/
│   │   └── page.tsx             # NEW: Chat page
│   └── layout.tsx               # MODIFIED: Add chat route
├── components/
│   ├── chat/
│   │   ├── ChatInterface.tsx    # NEW: ChatKit wrapper
│   │   ├── MessageList.tsx      # NEW: Message display
│   │   └── MessageInput.tsx     # NEW: Input component
│   └── layout/
│       └── Navigation.tsx       # MODIFIED: Add chat link
├── hooks/
│   └── useChat.ts               # NEW: Chat API hook
├── types/
│   └── chat.ts                  # NEW: Chat types
└── package.json                 # MODIFIED: Add @openai/chatkit
```

**Structure Decision**: Using existing Phase II web application structure (backend/ and frontend/). Backend uses FastAPI with src/ for application code and migrations/ for database changes. Frontend uses Next.js App Router with app/ for pages and components/ for UI. New additions focus on chat functionality (MCP tools, agent, chat endpoint, ChatKit UI) while preserving existing authentication and task management infrastructure.

## Complexity Tracking

> **No violations detected** - All constitution principles pass. No complexity justification required.

