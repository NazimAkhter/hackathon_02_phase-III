# Implementation Plan: AI Chatbot System Stabilization

**Branch**: `001-stabilize-chatbot` | **Date**: 2026-02-06 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-stabilize-chatbot/spec.md`

## Summary

This plan addresses critical stability issues in the full-stack AI chatbot system to ensure reliable end-to-end functionality for hackathon demonstration. The system currently experiences "Failed to fetch" errors, database enum handling issues, and inconsistent error reporting. The stabilization focuses on debugging and fixing existing implementation rather than adding new features.

**Primary Requirement**: Ensure users can reliably send messages and receive AI responses without encountering network errors, database failures, or cryptic error messages.

**Technical Approach**: Systematic debugging of the request flow (frontend → backend → database → AI → response), fixing identified issues in each layer, implementing comprehensive error handling, and adding detailed logging for troubleshooting.

## Technical Context

**Language/Version**:
- Frontend: TypeScript 5.x with Next.js 16.1.3, React 19.2.3
- Backend: Python 3.11+ with FastAPI

**Primary Dependencies**:
- Frontend: Next.js App Router, React Hook Form, Better Auth 1.4.15 (JWT client), Framer Motion
- Backend: FastAPI, SQLModel, SQLAlchemy, Pydantic, OpenAI Python SDK, python-jose (JWT)

**Storage**: Neon Serverless PostgreSQL with existing schema (users, tasks, conversations, messages tables)

**Testing**:
- Frontend: Manual testing with browser DevTools network inspection
- Backend: FastAPI test client, pytest for unit tests
- Integration: End-to-end flow testing (auth → chat → AI response)

**Target Platform**:
- Frontend: Web browsers (Chrome, Firefox, Safari) on desktop and mobile
- Backend: Linux server (development: localhost:8000, production: cloud deployment)

**Project Type**: Web application (frontend + backend)

**Performance Goals**:
- 95% of chat requests complete within 5 seconds
- Zero "Failed to fetch" errors under normal network conditions
- 99% uptime during hackathon demonstration period

**Constraints**:
- Must not modify existing authentication system (Better Auth JWT)
- Must not change database schema (migrations already applied)
- Must maintain stateless architecture (no in-memory conversation state)
- Must preserve existing MCP tool functionality

**Scale/Scope**:
- Target: 10-50 concurrent users during hackathon demo
- Conversation history: Last 20 messages per conversation
- Message size limit: 10,000 characters

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Security-First Architecture ✅ PASS

- **JWT Validation**: Chat endpoint validates JWT token via `get_current_user` dependency (backend/src/auth/dependencies.py:15)
- **User ID Matching**: Endpoint compares `current_user` (from JWT) with `user_id` (from URL path) at backend/src/api/chat.py:84
- **Data Isolation**: Database queries filter by authenticated user_id (conversations and messages)
- **Error Responses**: Returns 401 for invalid tokens, 403 for user_id mismatch
- **No Bypass Routes**: All chat operations require authentication

**Status**: Security gates are properly implemented. No violations.

### Stateless Chat Architecture ✅ PASS

- **No In-Memory State**: Chat endpoint fetches conversation history from database on each request (backend/src/api/chat.py:128-135)
- **Database Persistence**: User messages and AI responses are persisted before returning (backend/src/api/chat.py:147-180)
- **Stateless Cycle**: Follows fetch → process → store → respond pattern
- **Conversation Continuity**: Uses conversation_id for multi-turn conversations

**Status**: Stateless architecture is correctly implemented. No violations.

### Database-Persisted State Management ✅ PASS

- **Schema Compliance**: Conversations and messages tables exist with proper foreign keys (backend/migrations/versions/002_add_conversations_messages.py)
- **Enum Handling**: MessageRole enum defined in database and SQLModel (backend/src/models/message.py:17-28)
- **Cascade Deletes**: Configured in migration (ondelete='CASCADE')
- **Indexes**: Created on foreign keys and frequently queried columns

**Status**: Database schema meets constitution requirements. No violations.

### MCP Tool Integration ✅ PASS

- **Tool Registration**: Five MCP tools registered with OpenAI agent (backend/src/agents/chat_agent.py:155-159)
- **Database-Backed**: All tools query/mutate database (no in-memory state)
- **User Validation**: Tools receive user_id and validate ownership
- **Audit Trail**: Tool calls stored in messages.tool_calls JSONB column

**Status**: MCP tools properly integrated. No violations.

### Complexity Tracking

**No violations detected.** All constitution principles are followed in the existing implementation. This stabilization work focuses on debugging and fixing issues within the established architecture, not introducing complexity.

## Project Structure

### Documentation (this feature)

```text
specs/001-stabilize-chatbot/
├── plan.md              # This file (implementation plan)
├── spec.md              # Feature specification
├── research.md          # Phase 0: Research findings (to be created)
├── data-model.md        # Phase 1: Data model analysis (to be created)
├── quickstart.md        # Phase 1: Testing and debugging guide (to be created)
├── contracts/           # Phase 1: API contract validation (to be created)
│   └── chat-api.yaml    # OpenAPI spec for chat endpoint
└── checklists/
    └── requirements.md  # Specification quality checklist (completed)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── api/
│   │   ├── chat.py              # Chat endpoint (NEEDS DEBUGGING)
│   │   ├── auth.py              # Authentication endpoints (existing)
│   │   └── health.py            # Health check (existing)
│   ├── agents/
│   │   ├── agent.py             # OpenAI Agent class (NEEDS ERROR HANDLING)
│   │   ├── chat_agent.py        # Chat agent configuration (existing)
│   │   └── prompts.py           # System prompts (existing)
│   ├── auth/
│   │   ├── dependencies.py      # JWT validation (NEEDS LOGGING)
│   │   └── jwt.py               # JWT utilities (existing)
│   ├── models/
│   │   ├── conversation.py      # Conversation model (existing)
│   │   ├── message.py           # Message model with MessageRole enum (VERIFY ENUM)
│   │   └── user.py              # User model (existing)
│   ├── mcp/
│   │   └── tools/               # MCP tool implementations (existing)
│   ├── config.py                # Settings (VERIFY ENVIRONMENT VARS)
│   ├── database.py              # Database session (existing)
│   └── main.py                  # FastAPI app (VERIFY CORS)
└── tests/
    ├── test_chat_endpoint.py    # Chat endpoint tests (TO BE CREATED)
    └── test_integration.py      # End-to-end tests (TO BE CREATED)

frontend/
├── components/
│   └── chat/
│       └── ChatInterface.tsx    # Chat UI (VERIFY API CALLS)
├── hooks/
│   └── useChat.ts               # Chat state management (NEEDS ERROR HANDLING)
├── lib/
│   └── auth/
│       └── utils.ts             # Token utilities (existing)
├── types/
│   └── chat.ts                  # TypeScript types (existing)
└── .env.local                   # Environment variables (VERIFY BACKEND_URL)
```

**Structure Decision**: Web application structure with separate frontend and backend directories. This matches the existing codebase layout and follows the constitution's web application pattern.

## Phase 0: Research & Issue Identification

### Research Tasks

**R001: Reproduce "Failed to Fetch" Error**
- **Objective**: Identify exact conditions causing network errors
- **Method**:
  1. Start backend server (uvicorn)
  2. Start frontend dev server (npm run dev)
  3. Open browser DevTools Network tab
  4. Attempt to send chat message
  5. Capture full request/response details
- **Expected Findings**: CORS issues, incorrect API URL, or backend not running
- **Output**: Document exact error message, HTTP status code, and request headers

**R002: Verify Database Enum Values**
- **Objective**: Confirm MessageRole enum is correctly configured in database
- **Method**:
  1. Connect to Neon PostgreSQL database
  2. Run: `SELECT enumlabel FROM pg_enum WHERE enumtypid = 'message_role'::regtype;`
  3. Verify values: 'user', 'assistant', 'system'
  4. Test inserting message with each role value
- **Expected Findings**: Enum exists with correct values or needs creation
- **Output**: SQL verification script and enum status report

**R003: Trace User ID Validation Flow**
- **Objective**: Verify user_id is correctly extracted and compared
- **Method**:
  1. Add logging to `get_current_user` dependency
  2. Add logging to chat endpoint user_id comparison
  3. Send test request with valid JWT token
  4. Review logs for user_id values at each step
- **Expected Findings**: Type mismatch (string vs dict) or incorrect extraction
- **Output**: Logging output showing user_id flow

**R004: Test AI Agent Error Handling**
- **Objective**: Identify failure modes in OpenAI API integration
- **Method**:
  1. Test with invalid OpenAI API key
  2. Test with network timeout
  3. Test with malformed tool call response
  4. Test with empty AI response
- **Expected Findings**: Unhandled exceptions or poor error messages
- **Output**: List of error scenarios and current behavior

**R005: Analyze Frontend Error Handling**
- **Objective**: Review useChat hook error handling completeness
- **Method**:
  1. Review useChat.ts error handling code (lines 154-244)
  2. Test each error scenario (network failure, 401, 403, 500)
  3. Verify user-friendly error messages are displayed
- **Expected Findings**: Some error cases may not be handled gracefully
- **Output**: Error handling coverage matrix

**R006: Verify Environment Configuration**
- **Objective**: Confirm all required environment variables are set
- **Method**:
  1. Check frontend/.env.local for NEXT_PUBLIC_API_URL
  2. Check backend/.env for BETTER_AUTH_SECRET, DATABASE_URL, OPENAI_API_KEY
  3. Verify values are correct (no typos, correct URLs)
- **Expected Findings**: Missing or incorrect environment variables
- **Output**: Environment variable checklist

### Research Deliverables

**research.md** will contain:
- Reproduced error scenarios with screenshots
- Database enum verification results
- User ID validation trace logs
- AI agent error handling test results
- Frontend error handling coverage analysis
- Environment configuration checklist
- Root cause analysis for each identified issue
- Recommended fixes with priority (P0: critical, P1: important, P2: nice-to-have)

## Phase 1: Design & Contracts

### Data Model Analysis

**data-model.md** will document:

**Existing Schema Verification:**
- Conversations table structure (id, user_id, title, created_at, updated_at)
- Messages table structure (id, conversation_id, role, content, tool_calls, created_at)
- MessageRole enum values and database type
- Foreign key relationships and cascade rules
- Indexes on user_id and conversation_id

**Enum Handling Strategy:**
- Confirm SQLAlchemy enum mapping matches database enum
- Verify SQLModel Field configuration for enum column
- Document correct enum value usage ('user', 'assistant', 'system')
- Test enum serialization/deserialization

**Data Flow Validation:**
- User message creation → database insert → verification
- AI response creation → database insert → verification
- Conversation history retrieval → enum deserialization → verification
- Tool calls JSONB storage → retrieval → verification

### API Contract Validation

**contracts/chat-api.yaml** (OpenAPI 3.0 specification):

```yaml
openapi: 3.0.0
info:
  title: Chat API
  version: 1.0.0
paths:
  /api/chat/{user_id}/chat:
    post:
      summary: Send message to AI chatbot
      parameters:
        - name: user_id
          in: path
          required: true
          schema:
            type: string
            format: uuid
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              properties:
                message:
                  type: string
                  minLength: 1
                  maxLength: 10000
                conversation_id:
                  type: string
                  format: uuid
                  nullable: true
              required:
                - message
      responses:
        '200':
          description: Successful response
          content:
            application/json:
              schema:
                type: object
                properties:
                  response:
                    type: string
                  conversation_id:
                    type: string
                    format: uuid
                  tool_calls:
                    type: array
                    items:
                      type: object
        '400':
          description: Bad request (empty message, invalid format)
        '401':
          description: Unauthorized (missing or invalid JWT token)
        '403':
          description: Forbidden (user_id mismatch)
        '500':
          description: Internal server error (AI processing failed)
```

### Debugging & Testing Guide

**quickstart.md** will provide:

**Local Development Setup:**
1. Backend startup: `cd backend && uvicorn src.main:app --reload`
2. Frontend startup: `cd frontend && npm run dev`
3. Environment variable verification
4. Database connection test

**Manual Testing Checklist:**
- [ ] Backend health check: `curl http://localhost:8000/`
- [ ] Frontend loads: `http://localhost:3000`
- [ ] User can sign in
- [ ] Chat interface renders
- [ ] Message sends successfully
- [ ] AI response appears
- [ ] Conversation persists after refresh
- [ ] Error messages are user-friendly

**Debugging Tools:**
- Browser DevTools Network tab (inspect requests/responses)
- Backend logs (uvicorn console output)
- Database query logs (enable SQLAlchemy echo)
- OpenAI API logs (log request/response)

**Common Issues & Solutions:**
- "Failed to fetch" → Check NEXT_PUBLIC_API_URL, verify backend is running
- 401 Unauthorized → Check JWT token in cookie, verify BETTER_AUTH_SECRET matches
- 403 Forbidden → Check user_id in URL matches JWT token user_id
- 500 Internal Server Error → Check backend logs for stack trace
- Enum error → Verify MessageRole enum exists in database

### Agent Context Update

Run agent context update script:
```bash
.specify/scripts/bash/update-agent-context.sh claude
```

This will update CLAUDE.md with:
- Technologies used in this feature (Next.js 16.1.3, FastAPI, SQLModel, OpenAI SDK)
- Debugging approaches for chat system
- Common error patterns and solutions

## Phase 2: Task Breakdown

**Note**: Task breakdown will be generated by `/sp.tasks` command after this plan is approved. Tasks will be organized into:

1. **Critical Fixes (P0)**: Issues blocking basic functionality
   - Fix "Failed to fetch" errors
   - Fix database enum handling
   - Fix user ID validation

2. **Error Handling (P1)**: Improve error messages and logging
   - Add comprehensive logging to backend
   - Improve frontend error messages
   - Add AI agent error handling

3. **Testing & Validation (P1)**: Ensure stability
   - Create integration tests
   - Manual testing checklist
   - Load testing for concurrent users

4. **Documentation (P2)**: Support troubleshooting
   - Update quickstart guide
   - Document common issues
   - Create debugging runbook

## Risk Analysis

### Top Risks

**Risk 1: Environment Configuration Mismatch**
- **Impact**: HIGH - Prevents any communication between frontend and backend
- **Likelihood**: MEDIUM - Common in multi-environment setups
- **Mitigation**: Create environment variable validation script, document required values
- **Contingency**: Provide .env.example files with correct format

**Risk 2: Database Enum Type Mismatch**
- **Impact**: HIGH - Causes 500 errors when inserting messages
- **Likelihood**: MEDIUM - SQLAlchemy enum handling can be tricky
- **Mitigation**: Verify enum exists in database, test enum serialization
- **Contingency**: Create migration to fix enum if needed

**Risk 3: OpenAI API Rate Limiting**
- **Impact**: MEDIUM - Causes intermittent failures during demo
- **Likelihood**: LOW - Unlikely with small user count
- **Mitigation**: Implement retry logic with exponential backoff
- **Contingency**: Display user-friendly "Please try again" message

### Blast Radius

- **Frontend Changes**: Isolated to useChat hook and ChatInterface component
- **Backend Changes**: Isolated to chat endpoint and agent error handling
- **Database Changes**: None (schema already correct)
- **Authentication**: No changes (existing JWT system preserved)

### Kill Switches

- **Feature Flag**: Not needed (this is bug fixing, not new feature)
- **Rollback**: Git revert to previous commit if issues arise
- **Monitoring**: Manual testing during hackathon demo

## Evaluation & Validation

### Definition of Done

**Functional Requirements:**
- [ ] User can send message and receive AI response without errors
- [ ] "Failed to fetch" errors eliminated under normal conditions
- [ ] Database stores messages with correct MessageRole enum values
- [ ] User ID validation prevents unauthorized access
- [ ] Error messages are user-friendly and actionable
- [ ] Backend logs contain sufficient detail for debugging
- [ ] Conversation history persists across page refreshes
- [ ] AI agent handles tool calls correctly

**Testing Requirements:**
- [ ] Manual end-to-end test passes (signup → signin → chat → AI response)
- [ ] Integration test covers complete flow
- [ ] Error scenarios tested (network failure, invalid token, server error)
- [ ] Load test with 10 concurrent users passes
- [ ] Browser DevTools shows no console errors

**Documentation Requirements:**
- [ ] quickstart.md provides clear setup instructions
- [ ] Common issues documented with solutions
- [ ] Environment variables documented in .env.example

### Output Validation

**Frontend Validation:**
- Network requests use correct URL format
- Authorization header includes valid JWT token
- Error messages display in UI (not console only)
- Loading states show during AI processing

**Backend Validation:**
- Endpoint returns 200 for valid requests
- Endpoint returns appropriate error codes (400, 401, 403, 500)
- Logs include request ID, user ID, timestamp, error details
- Database transactions commit successfully

**Database Validation:**
- Messages inserted with correct enum values
- Foreign key constraints enforced
- Conversation history retrieved in correct order
- No orphaned records after errors

**AI Integration Validation:**
- OpenAI API calls succeed
- Tool calls execute correctly
- AI responses are coherent and relevant
- Tool results stored in messages.tool_calls

### Success Metrics

- **Reliability**: 99% of chat requests succeed (measured over 100 test messages)
- **Performance**: 95% of responses within 5 seconds
- **Error Handling**: 100% of errors show user-friendly messages
- **Data Integrity**: 100% of messages persist correctly
- **User Experience**: Zero "Failed to fetch" errors during demo

## Next Steps

1. **Approve this plan**: Review and confirm approach
2. **Execute Phase 0 Research**: Run research tasks to identify root causes
3. **Execute Phase 1 Design**: Create data model analysis and API contracts
4. **Generate tasks**: Run `/sp.tasks` to break down implementation work
5. **Implement fixes**: Execute tasks in priority order (P0 → P1 → P2)
6. **Test thoroughly**: Run integration tests and manual testing
7. **Document findings**: Update quickstart guide with lessons learned
8. **Demo preparation**: Final validation before hackathon presentation
