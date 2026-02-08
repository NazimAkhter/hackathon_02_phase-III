---
id: 0002
title: Create implementation plan for AI chatbot MCP
stage: plan
date: 2026-01-29
surface: agent
model: claude-sonnet-4-5
feature: 006-ai-chatbot-mcp
branch: 006-ai-chatbot-mcp
user: system
command: /sp.plan
labels: ["plan", "mcp", "agents", "stateless", "architecture"]
links:
  spec: specs/006-ai-chatbot-mcp/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/006-ai-chatbot-mcp/plan.md
 - specs/006-ai-chatbot-mcp/research.md
 - specs/006-ai-chatbot-mcp/data-model.md
 - specs/006-ai-chatbot-mcp/contracts/chat-endpoint.openapi.yaml
 - specs/006-ai-chatbot-mcp/quickstart.md
tests:
 - None (planning phase - test strategy documented in research.md)
---

## Prompt

```text
Conversation/Message models, MCP server (5 tools), chat endpoint, Agent config, ChatKit integration

Decisions needing documentation:
- MCP integration (separate process vs embedded) - use embedded
- Agent model (GPT-4 vs GPT-3.5-turbo) - use GPT-3.5-turbo for cost
- Message history limit (10 vs 20) - use 20 messages
- Tool response format - use {task_id, status, title}

Testing strategy:
- Test each MCP tool independently
- Verify stateless: restart server, continue conversation
- Test NLP variations: "add task", "create todo", "remind me"
- Validate user_id isolation (no cross-user access)
- Test errors: invalid task_id, missing params, expired JWT

Technical details:
- SQLModel: Conversation(user_id, id, created_at), Message(conversation_id, role, content, created_at)
- MCP tools: 5 functions querying database with user_id filter
- Chat endpoint: fetch history → run agent → store response → return JSON
- Agent system prompt: "You are a helpful todo assistant using MCP tools"
- ChatKit: fetch API calling /api/{user_id}/chat with JWT header
- Phases: Models → MCP Tools → Agent Setup → Endpoint → ChatKit → Testing
```

## Response snapshot

Created comprehensive implementation plan with Phase 0 research and Phase 1 design artifacts.

**Constitution Check**: ✅ ALL 8 PRINCIPLES PASS
- I. Agentic Development Workflow - Using Claude Code agents
- II. Security-First Architecture - JWT validation, user_id matching, ownership checks
- III. Stateless Chat Architecture - Zero in-memory state, stateless cycle implemented
- IV. Stateless JWT Authentication - Token validation on every request
- V. Database-Persisted State Management - Neon PostgreSQL, foreign keys, cascades
- VI. MCP Tool Integration - 5 tools with idempotency and audit trail
- VII. Natural Language Interface - NL command support with intent recognition
- VIII. Conversation Continuity - Persistence across server restarts

**Phase 0 Research** (research.md):
- Decision 1: Embedded MCP server (not separate process) - simplicity, latency, deployment
- Decision 2: GPT-3.5-turbo (not GPT-4) - cost optimization, adequate for task management
- Decision 3: 20-message history limit (not 10 or 50) - context window balance
- Decision 4: {task_id, status, title} response format - consistency, brevity, user confirmation
- Best practices: OpenAI Agents SDK integration, MCP tool patterns, stateless architecture, ChatKit integration
- Testing strategy: Unit (MCP tools), integration (stateless), NLP variations, security (user isolation), error handling

**Phase 1 Design** (data-model.md, contracts/, quickstart.md):
- Data Model: 2 new entities (Conversation, Message), 5 indexes, 3NF normalization
  - Conversation: id, user_id, title, created_at, updated_at
  - Message: id, conversation_id, role (enum), content, tool_calls (JSONB), created_at
  - Foreign keys with CASCADE delete
  - Query patterns optimized for stateless architecture
- API Contract: OpenAPI 3.0 spec for POST /api/{user_id}/chat
  - Request: {message, conversation_id?}
  - Response: {response, conversation_id, tool_calls}
  - Security: BearerAuth (JWT)
  - Error codes: 401 (unauthorized), 403 (forbidden), 400 (bad request), 500 (internal)
- Quickstart: 6-step implementation guide (2-3 hours)
  - Step 1: Database models (15 min)
  - Step 2: MCP tools (30 min)
  - Step 3: Agent setup (20 min)
  - Step 4: Chat endpoint (25 min)
  - Step 5: ChatKit frontend (30 min)
  - Step 6: Testing (20 min)

**Project Structure**: Using existing Phase II web app structure (backend/, frontend/)
- Backend: 12 new files, 4 modified files (models, MCP tools, agent, chat endpoint, migration)
- Frontend: 6 new files, 2 modified files (chat page, components, hooks, types)

## Outcome

- ✅ Impact: Complete implementation plan ready for `/sp.tasks`. Defines stateless chat architecture with embedded MCP server, GPT-3.5-turbo agent, and database-persisted conversation history. All constitution principles validated.
- 🧪 Tests: Testing strategy documented (unit, integration, NLP, security, error handling)
- 📁 Files: Created plan.md, research.md, data-model.md, chat-endpoint.openapi.yaml, quickstart.md
- 🔁 Next prompts:
  - `/sp.tasks` - Generate task breakdown for implementation
  - `/sp.adr "Embedded MCP Server vs Separate Process"` - Document MCP architecture decision
  - `/sp.adr "GPT-3.5-turbo vs GPT-4 Model Selection"` - Document model choice rationale
- 🧠 Reflection: Planning phase successfully balanced technical depth with practical implementation guidance. Embedded MCP decision simplifies deployment while maintaining tool abstraction. GPT-3.5-turbo cost optimization justified by task management domain simplicity. 20-message history limit balances context quality with token usage. Stateless architecture properly enforced through constitution check (Principle III). Quickstart provides concrete code examples accelerating implementation. Research.md captures all key decisions with alternatives considered. Data model achieves 3NF normalization with optimized indexes for query patterns. OpenAPI contract defines clear API surface for frontend integration.

## Evaluation notes (flywheel)

- Failure modes observed: None - all decisions documented, constitution check passed
- Graders run and results (PASS/FAIL): PASS - All constitution principles validated, no violations, complete design artifacts
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Monitor GPT-3.5-turbo accuracy in production; if <90%, upgrade to GPT-4o-mini and re-evaluate cost/benefit
