---
id: 0002
title: Update constitution for Phase III MCP architecture
stage: constitution
date: 2026-01-29
surface: agent
model: claude-sonnet-4-5
feature: none
branch: 005-fix-session-expiry
user: system
command: /sp.constitution
labels: ["constitution", "phase-iii", "mcp", "architecture", "governance"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - .specify/memory/constitution.md
tests:
 - None (constitution update)
---

## Prompt

```text
Project: Todo AI Chatbot with MCP Architecture (Phase III)
Core principles:

Agentic development workflow (no manual coding)
Stateless server with database-persisted state
Natural language task management via MCP tools
Conversation continuity across server restarts

Key standards:

All code via Claude Code and Spec-Kit Plus
Stateless design: zero in-memory state between requests
MCP tools are idempotent and database-backed
All conversations/messages persisted to database
JWT authentication on all chat endpoints
Tool calls logged for audit trail

Constraints:

Frontend: OpenAI ChatKit
Backend: Python FastAPI
AI: OpenAI Agents SDK
MCP: Official MCP SDK
Database: Neon Serverless PostgreSQL (Task, Conversation, Message models)
ORM: SQLModel
Auth: Better Auth with JWT (from Phase II)
Endpoint: POST /api/{user_id}/chat
Tools: add_task, list_tasks, complete_task, delete_task, update_task

Success criteria:

Natural language commands invoke correct MCP tools
Conversation history loads from database on each request
Server restarts don't lose context
Users see only their own tasks/conversations
AI confirms actions with friendly responses
Stateless cycle: fetch history → process → store → respond
Graceful error handling (task not found, invalid input)
User_id in URL matches JWT token (403 if mismatch)
ChatKit UI displays seamless conversation flow
```

## Response snapshot

Updated constitution from version 1.0.0 to 2.0.0 (MAJOR version bump) to reflect Phase III architecture:

**Principles Modified:**
- I. Agentic Development Workflow - UNCHANGED
- II. Security-First Architecture - UPDATED (added JWT validation on chat endpoint)
- III. RESTful API Design Standards → Stateless Chat Architecture (REPLACED - breaking change)
- IV. Stateless JWT Authentication - UPDATED (integrated with chat endpoint)
- V. Multi-User Persistent Storage → Database-Persisted State Management (EXPANDED)

**Principles Added:**
- VI. MCP Tool Integration (5 mandatory tools: add_task, list_tasks, complete_task, delete_task, update_task)
- VII. Natural Language Interface (NL command patterns and AI agent requirements)
- VIII. Conversation Continuity (persistent conversation history across server restarts)

**Technology Stack Updates:**
- Added: OpenAI Agents SDK, MCP SDK, ChatKit UI
- Prohibited: In-memory state storage, client-side tool execution

**Success Criteria Updates:**
- Replaced CRUD operations with Natural Language Task Management gates
- Added Stateless Operation acceptance tests
- Added Conversation Continuity validation
- Added Error Handling and ChatKit Integration gates

**Sync Impact:**
- Sync Impact Report prepended to constitution file
- Templates validated (plan, spec, tasks) - all compatible
- CLAUDE.md flagged for MCP integration review
- Created PHR in history/prompts/constitution/

## Outcome

- ✅ Impact: Constitution upgraded to v2.0.0 reflecting Phase III MCP-based stateless chat architecture. Breaking change from traditional REST to chat endpoint with natural language interface.
- 🧪 Tests: No tests required (governance document update)
- 📁 Files: Modified .specify/memory/constitution.md (v1.0.0 → v2.0.0)
- 🔁 Next prompts:
  - `/sp.adr "Phase II to Phase III Architecture Migration"` - Document REST to MCP transition
  - `/sp.specify` - Create Phase III feature specification
  - Update CLAUDE.md agent coordination for MCP-first workflow
- 🧠 Reflection: MAJOR version bump justified by backward-incompatible architecture shift. Three new principles (VI, VII, VIII) establish MCP tooling, NL interface, and conversation continuity as core governance. Database schema expanded with Conversations and Messages tables while preserving existing Tasks table from Phase II. Stateless cycle formalized in Principle III ensures horizontal scalability and crash resilience.

## Evaluation notes (flywheel)

- Failure modes observed: None - constitution update followed template structure
- Graders run and results (PASS/FAIL): PASS - All placeholders replaced, version incremented correctly, Sync Impact Report complete
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Validate constitution compliance during `/sp.plan` by implementing constitution check for MCP tool implementation requirements
