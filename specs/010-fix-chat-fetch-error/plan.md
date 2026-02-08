# Implementation Plan: Fix Chat Fetch Error and Backend Diagnostic Agent

**Branch**: `010-fix-chat-fetch-error` | **Date**: 2026-02-05 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/010-fix-chat-fetch-error/spec.md`

## Summary

**Primary Requirement**: Resolve "TypeError: Failed to fetch" error occurring when frontend attempts to POST chat messages to the backend API, and create an OpenAI-powered diagnostic agent to help developers identify and fix API connectivity, CORS, and configuration issues.

**Technical Approach**:
1. **Root Cause Analysis**: Identify why fetch fails (URL mismatch, CORS misconfiguration, backend unavailability, or env variable issues)
2. **Frontend Fix**: Correct `BACKEND_API_URL` configuration (currently using port 8001, backend runs on 8000), add robust error handling for non-JSON responses
3. **Backend Validation**: Verify chat endpoint exists, accepts POST, and has proper CORS configuration for frontend origin
4. **Diagnostic Agent**: Implement Python CLI tool using OpenAI Agents SDK with health check, endpoint validation, and env inspection tools
5. **Health Endpoint**: Add `/health` endpoint to backend for system status checks (database, API, authentication service)

## Technical Context

**Language/Version**: Python 3.11+ (backend), TypeScript 5.x (frontend)
**Primary Dependencies**:
- Frontend: Next.js 16+ (App Router), React 19.2.3, Better Auth 1.4.15 client SDK
- Backend: FastAPI, SQLModel, Uvicorn ASGI server
- Diagnostic Agent: OpenAI Agents SDK (Python), httpx for HTTP requests
**Storage**: Neon Serverless PostgreSQL (existing - no schema changes required for this fix)
**Testing**:
- Manual testing: curl/Postman for API endpoints, browser console for frontend
- Diagnostic agent: Self-testing via health checks and endpoint validation
**Target Platform**:
- Backend: Linux/Windows/Mac development environment, HTTP server on localhost:8000
- Frontend: Web browsers (Chrome, Firefox, Safari), localhost:3000
- Diagnostic Agent: CLI tool for local development environments
**Project Type**: Web application (frontend + backend)
**Performance Goals**:
- Chat POST request: <2 seconds end-to-end
- Health check endpoint: <200ms response time
- Diagnostic agent: Complete system check in <30 seconds
**Constraints**:
- Development-only scope (no production deployment required)
- HTTP acceptable for localhost (HTTPS not required)
- No authentication changes (existing JWT validation remains unchanged)
- No database migrations (existing schema sufficient)
**Scale/Scope**: Single-developer debugging tool, local development environment

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Principle Compliance

| Principle | Status | Notes |
|-----------|--------|-------|
| **I. Agentic Development Workflow** | ✅ PASS | All code generated via Claude Code agents |
| **II. Security-First Architecture** | ✅ PASS | No changes to JWT validation or user data isolation. Chat endpoint already enforces user_id matching and token validation (lines 84-88 in chat.py). This fix only addresses network/CORS issues. |
| **III. Stateless Chat Architecture** | ✅ PASS | No changes to stateless cycle. Fix only addresses fetch failure, does not modify server state management. |
| **IV. Stateless JWT Authentication** | ✅ PASS | No authentication changes. Existing JWT validation on chat endpoint remains unchanged. |
| **V. Database-Persisted State Management** | ✅ PASS | No schema changes required. Existing conversation and message tables sufficient. |
| **VI. MCP Tool Integration** | ✅ PASS | No changes to MCP tools or task management logic. |
| **VII. Natural Language Interface** | ✅ PASS | No changes to AI agent or natural language processing. |
| **VIII. Conversation Continuity** | ✅ PASS | No changes to conversation persistence or history loading. |

### Technology Stack Compliance

| Component | Required | Current Implementation | Status |
|-----------|----------|------------------------|--------|
| Frontend | Next.js 16+ App Router, TypeScript 5.x | ✅ Next.js 16.1.3, TypeScript 5.x | PASS |
| Backend | FastAPI, Python 3.11+ | ✅ FastAPI, Python 3.11+ | PASS |
| Diagnostic Agent | OpenAI Agents SDK (Python) | ⚠️ Not yet implemented | PLANNED |
| Database | Neon PostgreSQL | ✅ Existing schema (no changes) | PASS |
| Authentication | Better Auth with JWT | ✅ Existing (no changes) | PASS |

### Critical Gates

- ✅ **No manual coding**: All fixes via Claude Code agents (fastapi-backend, nextjs-ui-builder)
- ✅ **No authentication bypass**: Existing JWT validation preserved
- ✅ **No database changes**: Schema remains unchanged
- ✅ **No session state**: Stateless architecture maintained
- ✅ **CORS configured correctly**: Backend allows frontend origin with credentials

**Gate Result**: ✅ **PASS** - All constitutional principles satisfied. This is a debugging/diagnostic feature that enhances developer experience without violating architectural constraints.

## Project Structure

### Documentation (this feature)

```text
specs/010-fix-chat-fetch-error/
├── plan.md              # This file
├── research.md          # Phase 0: Root cause analysis and OpenAI Agents SDK research
├── data-model.md        # Phase 1: Diagnostic report structure
├── quickstart.md        # Phase 1: How to use diagnostic agent
├── contracts/           # Phase 1: API contracts for health endpoint
│   └── health.yaml      # OpenAPI spec for /health endpoint
└── tasks.md             # Phase 2: Created by /sp.tasks command
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── api/
│   │   ├── chat.py              # Existing (validation only - confirm endpoint exists)
│   │   └── health.py            # NEW: Health check endpoint
│   ├── agents/
│   │   └── diagnostic_agent.py  # NEW: OpenAI diagnostic agent implementation
│   ├── tools/
│   │   ├── health_check.py      # NEW: Health check tool for agent
│   │   ├── endpoint_test.py     # NEW: Endpoint validation tool for agent
│   │   └── env_inspector.py     # NEW: Environment variable validation tool
│   ├── main.py                  # MODIFY: Include health router, validate CORS
│   └── config.py                # Existing (no changes)
└── diagnostic_cli.py            # NEW: CLI entry point for diagnostic agent

frontend/
├── hooks/
│   └── useChat.ts               # MODIFY: Fix BACKEND_API_URL (8001→8000), add error handling
├── components/chat/
│   └── ChatInterface.tsx        # Existing (no changes to UI)
├── .env.local                   # MODIFY: Correct NEXT_PUBLIC_API_URL to port 8000
└── .env.example                 # MODIFY: Add correct URL documentation
```

**Structure Decision**: Web application with frontend + backend. Diagnostic agent implemented as Python CLI tool in backend directory. No new models or database changes required - this is purely a debugging/diagnostic feature.

## Complexity Tracking

> No constitutional violations detected. This section intentionally left empty.

---

## Phase 0: Research & Root Cause Analysis

### Objectives

1. Identify exact root cause of "Failed to fetch" error
2. Research OpenAI Agents SDK best practices for diagnostic tools
3. Document chat endpoint contract (expected vs actual)
4. Analyze CORS configuration and identify mismatches
5. Validate environment variable configuration

### Research Tasks

#### Task R1: Root Cause Analysis of Fetch Failure

**Investigation Steps**:
1. Inspect browser console error (full stack trace)
2. Check Network tab for failed request details
3. Verify request URL (`useChat.ts` line 119: `${BACKEND_API_URL}/api/chat/${user.id}/chat`)
4. Compare with backend route (`chat.py` line 45: `/{user_id}/chat` with router prefix `/chat` → full path `/api/chat/{user_id}/chat`)
5. Identify port mismatch: `.env.local` shows `NEXT_PUBLIC_API_URL=http://localhost:8000`, but `useChat.ts` line 105 has hardcoded fallback `http://localhost:8001`
6. Test CORS preflight: `OPTIONS /api/chat/{user_id}/chat` from frontend origin
7. Verify backend is running on correct port (8000 vs 8001)

**Root Cause Hypothesis**:
- Primary: Port mismatch (frontend hardcoded fallback 8001, backend runs on 8000)
- Secondary: CORS may be failing if backend not running
- Tertiary: Environment variable not loaded correctly

**Resolution**:
- Remove hardcoded fallback port in `useChat.ts` line 105
- Ensure `.env.local` is loaded by Next.js
- Add URL validation on frontend startup

#### Task R2: OpenAI Agents SDK Research

**Documentation URL**: https://openai.github.io/openai-agents-python

**Key Concepts to Research**:
1. **Agent Creation**: How to instantiate agent with system instructions
2. **Tool Definition**: How to define custom tools (functions) for agent
3. **Tool Execution**: Synchronous vs asynchronous tool execution
4. **Response Handling**: Parsing agent responses and tool call results
5. **Error Handling**: Graceful degradation when tools fail

**Sample Agent Structure** (from SDK docs):
```python
from openai_agents import Agent, Tool

# Define tools
health_check_tool = Tool(
    name="check_backend_health",
    description="Verify backend API is reachable and healthy",
    function=check_backend_health_impl
)

# Create agent
diagnostic_agent = Agent(
    name="Backend Diagnostic Agent",
    instructions="You are a diagnostic agent...",
    tools=[health_check_tool, endpoint_test_tool, env_inspector_tool],
    model="gpt-4"
)

# Run agent
response = diagnostic_agent.run("Check backend health")
```

**Decisions**:
- Use GPT-4 for diagnostic agent (better reasoning for complex debugging)
- Implement 3 core tools: health check, endpoint test, env inspection
- Output format: JSON for programmatic use, Markdown for human readability

#### Task R3: Chat Endpoint Contract Documentation

**Expected Contract** (from constitution + spec):
- **Path**: `POST /api/chat/{user_id}/chat`
- **Headers**:
  - `Content-Type: application/json`
  - `Authorization: Bearer <jwt_token>`
- **Request Body**:
  ```json
  {
    "message": "string (required, non-empty)",
    "conversation_id": "string (optional, UUID)"
  }
  ```
- **Response Body** (200 OK):
  ```json
  {
    "response": "string (AI response)",
    "conversation_id": "string (UUID)",
    "tool_calls": [{"tool": "string", "parameters": {}, "result": {}}]
  }
  ```
- **Error Responses**:
  - `400`: Invalid message (empty or missing)
  - `401`: Missing or invalid JWT token
  - `403`: User ID mismatch (token user_id ≠ URL user_id)
  - `404`: Conversation not found (invalid conversation_id)
  - `500`: AI processing error

**Actual Implementation** (from `backend/src/api/chat.py`):
- ✅ Path matches expected
- ✅ Headers validated (JWT check in `get_current_user` dependency)
- ✅ Request/response schemas match
- ✅ Error handling comprehensive

**Conclusion**: Backend contract is correct. Frontend must match this contract.

#### Task R4: CORS Configuration Analysis

**Backend CORS Settings** (from `main.py` lines 32-39):
```python
CORSMiddleware(
    allow_origins=settings.allowed_origins,  # ["http://localhost:3000", "http://127.0.0.1:3000"]
    allow_credentials=True,                  # Required for JWT cookies
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"],
)
```

**Frontend Origin**: `http://localhost:3000` (from Next.js default)

**Analysis**:
- ✅ Frontend origin (`http://localhost:3000`) is in `allowed_origins`
- ✅ `allow_credentials=True` supports JWT transmission
- ✅ `POST` method allowed
- ✅ All headers allowed (includes `Authorization`)

**Conclusion**: CORS configuration is correct. Fetch failure not caused by CORS if backend is running.

#### Task R5: Environment Variable Validation

**Frontend** (`.env.local`):
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

**Backend** (`.env`):
```
BETTER_AUTH_SECRET=<secret>
DATABASE_URL=<neon-url>
OPENAI_API_KEY=<key>
FRONTEND_URL=http://localhost:3000
ENVIRONMENT=development
```

**Issues Found**:
1. Frontend hardcoded fallback overrides env var (`useChat.ts` line 105)
2. No startup validation of `NEXT_PUBLIC_API_URL` format

**Recommendations**:
1. Remove hardcoded fallback
2. Add URL validation on app initialization
3. Log warning if env var missing or invalid

### Research Output

**File**: `specs/010-fix-chat-fetch-error/research.md`

---

## Phase 1: Design & Contracts

### Objectives

1. Define diagnostic report data model
2. Create OpenAPI contract for `/health` endpoint
3. Design diagnostic agent tool specifications
4. Write quickstart guide for using diagnostic agent
5. Update agent context with new technologies

### Design Artifacts

#### Artifact D1: Diagnostic Report Data Model

**File**: `specs/010-fix-chat-fetch-error/data-model.md`

**Entities**:

```markdown
# Data Model: Diagnostic Report

## DiagnosticReport

Top-level report containing all diagnostic results.

**Fields**:
- `timestamp`: ISO 8601 datetime when diagnostics ran
- `status`: "healthy" | "degraded" | "unhealthy"
- `backend_health`: BackendHealthResult
- `endpoint_validation`: EndpointValidationResult
- `environment_check`: EnvironmentCheckResult
- `recommendations`: List[string] - Actionable fix suggestions

## BackendHealthResult

Backend availability and component health.

**Fields**:
- `is_reachable`: boolean - Backend responds to HTTP requests
- `base_url`: string - Backend base URL tested
- `response_time_ms`: integer - Response time for health check
- `database_status`: "connected" | "disconnected" | "unknown"
- `api_status`: "healthy" | "unhealthy"
- `auth_service_status`: "healthy" | "unhealthy"

## EndpointValidationResult

Chat endpoint validation results.

**Fields**:
- `endpoint_path`: string - Full path tested
- `exists`: boolean - Endpoint returns non-404
- `accepts_post`: boolean - POST method allowed
- `requires_auth`: boolean - 401 without Authorization header
- `cors_enabled`: boolean - Preflight OPTIONS succeeds
- `sample_request`: object - Example request payload
- `sample_response`: object - Example response (if successful)

## EnvironmentCheckResult

Environment variable validation.

**Fields**:
- `backend_url`: string | null - Value of BACKEND_API_URL
- `backend_url_valid`: boolean - URL format is valid
- `openai_api_key`: boolean - Key present (not value for security)
- `database_url`: boolean - Database URL present
- `missing_vars`: List[string] - Required vars not found
```

#### Artifact D2: Health Endpoint Contract

**File**: `specs/010-fix-chat-fetch-error/contracts/health.yaml`

```yaml
openapi: 3.0.3
info:
  title: Health Check Endpoint
  version: 1.0.0
  description: System health and component status endpoint

paths:
  /health:
    get:
      summary: Check system health
      description: Returns status of all backend components (database, API, auth service)
      tags:
        - Health
      responses:
        '200':
          description: System health status
          content:
            application/json:
              schema:
                type: object
                properties:
                  status:
                    type: string
                    enum: [healthy, degraded, unhealthy]
                    description: Overall system health
                  database:
                    type: object
                    properties:
                      status:
                        type: string
                        enum: [connected, disconnected]
                      response_time_ms:
                        type: integer
                        description: Database query response time
                  api:
                    type: object
                    properties:
                      status:
                        type: string
                        enum: [healthy, unhealthy]
                      endpoints_registered:
                        type: integer
                        description: Number of API endpoints
                  auth_service:
                    type: object
                    properties:
                      status:
                        type: string
                        enum: [healthy, unhealthy]
                      jwt_secret_configured:
                        type: boolean
                  timestamp:
                    type: string
                    format: date-time
                    description: When health check was performed
```

#### Artifact D3: Diagnostic Agent Tool Specifications

**Tool 1: Health Check**
- **Name**: `check_backend_health`
- **Description**: "Verify backend API is reachable and check component health (database, API, auth)"
- **Parameters**:
  - `backend_url`: string (required) - Base URL of backend
- **Returns**: `BackendHealthResult`
- **Implementation**: HTTP GET to `/health` endpoint

**Tool 2: Endpoint Test**
- **Name**: `validate_chat_endpoint`
- **Description**: "Validate chat endpoint exists, accepts POST, and handles authentication correctly"
- **Parameters**:
  - `backend_url`: string (required) - Base URL of backend
  - `user_id`: string (optional) - User ID for endpoint path
- **Returns**: `EndpointValidationResult`
- **Implementation**:
  1. OPTIONS request (CORS preflight check)
  2. POST request without auth (expect 401)
  3. POST request with invalid token (expect 401)

**Tool 3: Environment Inspector**
- **Name**: `inspect_environment`
- **Description**: "Check environment variables for correct configuration (URL format, required keys present)"
- **Parameters**: None
- **Returns**: `EnvironmentCheckResult`
- **Implementation**: Check env vars from `.env.local` (frontend) and `.env` (backend)

#### Artifact D4: Quickstart Guide

**File**: `specs/010-fix-chat-fetch-error/quickstart.md`

```markdown
# Diagnostic Agent Quickstart

## Prerequisites

- Backend running on `http://localhost:8000`
- OpenAI API key configured in `.env`
- Python 3.11+ installed

## Installation

```bash
cd backend
pip install openai-agents-sdk httpx python-dotenv
```

## Usage

### Run Full Diagnostic

```bash
python diagnostic_cli.py
```

Output:
```
🔍 Running Backend Diagnostics...

✅ Backend Health: healthy
   - Database: connected (42ms)
   - API: healthy (12 endpoints)
   - Auth Service: healthy

✅ Chat Endpoint: valid
   - Path: POST /api/chat/{user_id}/chat
   - CORS: enabled
   - Authentication: required

⚠️  Environment Issues:
   - BACKEND_API_URL uses port 8001, but backend runs on 8000

💡 Recommendations:
   1. Update .env.local: NEXT_PUBLIC_API_URL=http://localhost:8000
   2. Remove hardcoded fallback in useChat.ts line 105
```

### Run Specific Check

```bash
# Health check only
python diagnostic_cli.py --health

# Endpoint validation only
python diagnostic_cli.py --endpoint

# Environment check only
python diagnostic_cli.py --env
```

## Troubleshooting

**"Backend not reachable"**:
- Verify backend is running: `curl http://localhost:8000/health`
- Check port number in `.env.local`

**"CORS error"**:
- Verify FRONTEND_URL in backend `.env` matches frontend origin
- Check browser console for specific CORS error

**"Missing OpenAI API key"**:
- Add OPENAI_API_KEY to backend `.env`
```

#### Artifact D5: Update Agent Context

**Run**: `.specify/scripts/bash/update-agent-context.sh claude`

**Technologies Added**:
- OpenAI Agents SDK (Python) - For diagnostic agent implementation
- httpx (Python) - For HTTP requests in diagnostic tools
- python-dotenv (Python) - For environment variable inspection

---

## Phase 2: Implementation Phases

### Phase 2.1: Frontend Fixes (Priority: P1)

**Agent**: `nextjs-ui-builder`

**Files Modified**:
1. `frontend/hooks/useChat.ts`
   - Line 105: Change `http://localhost:8001` → `http://localhost:8000`
   - OR better: Remove hardcoded fallback, require env var
   - Add URL validation and logging
   - Improve error handling for non-JSON responses

2. `frontend/.env.local`
   - Verify `NEXT_PUBLIC_API_URL=http://localhost:8000`

3. `frontend/.env.example`
   - Document correct URL format
   - Add comment explaining port 8000 vs 8001

**Validation**:
- Frontend loads without errors
- Chat message POST goes to correct URL (port 8000)
- No "Failed to fetch" errors when backend running

### Phase 2.2: Backend Health Endpoint (Priority: P2)

**Agent**: `fastapi-backend`

**Files Created**:
1. `backend/src/api/health.py`
   - Implement `GET /health` endpoint
   - Check database connection (simple SELECT 1 query)
   - Check API router registration
   - Check JWT secret configured
   - Return structured health status

**Files Modified**:
1. `backend/src/main.py`
   - Include health router: `app.include_router(health_router, prefix="/api")`
   - Existing `/` endpoint can redirect to `/health`

**Validation**:
- `GET /health` returns 200 OK
- Response includes database, API, and auth service status
- Response time < 200ms

### Phase 2.3: Diagnostic Agent Tools (Priority: P2)

**Agent**: `fastapi-backend` (Python code generation)

**Files Created**:
1. `backend/src/tools/health_check.py`
   - Implement `check_backend_health()` function
   - HTTP GET to `/health` endpoint
   - Parse response and return `BackendHealthResult`

2. `backend/src/tools/endpoint_test.py`
   - Implement `validate_chat_endpoint()` function
   - Test OPTIONS (CORS preflight)
   - Test POST without auth (expect 401)
   - Return `EndpointValidationResult`

3. `backend/src/tools/env_inspector.py`
   - Implement `inspect_environment()` function
   - Read `.env.local` and `.env` files
   - Validate URL format
   - Check required keys present
   - Return `EnvironmentCheckResult`

**Validation**:
- Each tool can be run independently
- Tools return structured results
- Tools handle errors gracefully (backend down, file not found, etc.)

### Phase 2.4: Diagnostic Agent Implementation (Priority: P3)

**Agent**: `fastapi-backend` (Python + OpenAI Agents SDK)

**Files Created**:
1. `backend/src/agents/diagnostic_agent.py`
   - Import OpenAI Agents SDK
   - Define system instructions for diagnostic agent
   - Register tools (health_check, endpoint_test, env_inspector)
   - Implement `run_diagnostics()` function

2. `backend/diagnostic_cli.py`
   - CLI entry point with argparse
   - Call diagnostic agent
   - Format output (JSON or Markdown)
   - Exit with appropriate status code

**Validation**:
- `python diagnostic_cli.py` runs without errors
- Agent calls all tools and provides recommendations
- Output is actionable and human-readable

### Phase 2.5: End-to-End Testing (Priority: P1)

**Manual Test Steps**:
1. Start backend: `cd backend && uvicorn src.main:app --reload`
2. Verify `/docs` loads: `curl http://localhost:8000/docs`
3. Verify `/health` loads: `curl http://localhost:8000/health`
4. Start frontend: `cd frontend && npm run dev`
5. Open browser: `http://localhost:3000`
6. Send chat message: "Add task to test chat"
7. Verify no "Failed to fetch" errors in console
8. Verify chat message succeeds (AI responds)
9. Run diagnostic agent: `python backend/diagnostic_cli.py`
10. Verify agent reports all systems healthy

**Success Criteria**:
- ✅ No "Failed to fetch" errors in browser console
- ✅ Chat POST request succeeds (200 OK response)
- ✅ Backend `/health` endpoint responds < 200ms
- ✅ Diagnostic agent completes in < 30 seconds
- ✅ Agent provides actionable recommendations

---

## Risk Analysis

### Risk R1: OpenAI Agents SDK Compatibility

**Description**: OpenAI Agents SDK may have breaking changes or limited documentation.

**Impact**: High (blocks diagnostic agent implementation)

**Mitigation**:
1. Pin specific SDK version in `requirements.txt`
2. Fallback: Implement diagnostic tools as standalone Python functions (no agent SDK)
3. Review SDK docs before implementation phase

**Likelihood**: Low (SDK is official OpenAI project)

### Risk R2: Port Confusion

**Description**: Developers may confuse port 8000 vs 8001, leading to repeated fetch errors.

**Impact**: Medium (user experience issue)

**Mitigation**:
1. Add clear documentation in `.env.example`
2. Add startup log in backend showing port number
3. Add URL validation warning in frontend console
4. Diagnostic agent should detect port mismatches

**Likelihood**: Medium (common misconfiguration)

### Risk R3: CORS Preflight Failures

**Description**: Browser may cache failed CORS preflight responses.

**Impact**: Low (can be cleared with hard refresh)

**Mitigation**:
1. Document hard refresh steps (Ctrl+Shift+R)
2. Add CORS troubleshooting section to quickstart guide
3. Diagnostic agent should test CORS explicitly

**Likelihood**: Low (CORS configuration is correct)

---

## Architecture Decisions

### Decision AD1: Diagnostic Agent as CLI Tool (Not Web Service)

**Context**: Diagnostic agent could be implemented as:
- Option A: CLI tool (Python script)
- Option B: Web service (FastAPI endpoint)
- Option C: Browser extension

**Decision**: CLI tool (Option A)

**Rationale**:
- Simpler implementation (no authentication required)
- Developer-focused (not for end users)
- Can inspect environment variables and file system
- No additional deployment complexity
- Aligns with "development-only" scope from spec

**Consequences**:
- Must be run manually (not automated)
- Requires Python environment
- Output is terminal-based (not web UI)

### Decision AD2: Use GPT-4 for Diagnostic Agent

**Context**: Agent could use:
- Option A: GPT-4 (better reasoning, higher cost)
- Option B: GPT-3.5 Turbo (faster, lower cost)

**Decision**: GPT-4 (Option A)

**Rationale**:
- Better reasoning for complex debugging scenarios
- More accurate recommendations
- Development-only usage (cost not a concern)
- Superior natural language understanding

**Consequences**:
- Higher OpenAI API costs per diagnostic run
- Slower response time (GPT-4 latency ~2-3s vs GPT-3.5 ~1s)

### Decision AD3: Remove Hardcoded Fallback URL

**Context**: `useChat.ts` line 105 has hardcoded fallback:
```typescript
const BACKEND_API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001";
```

**Options**:
- Option A: Remove fallback, fail fast if env var missing
- Option B: Keep fallback, update to port 8000
- Option C: Add runtime validation, log warning if using fallback

**Decision**: Option A (Remove fallback)

**Rationale**:
- Fail fast principle: Env var should be required
- Hardcoded values hide configuration issues
- Makes debugging harder (silently uses wrong URL)
- Aligns with "validate BACKEND_API_URL on startup" requirement

**Consequences**:
- Application will fail if `.env.local` missing
- Requires explicit configuration (good for production readiness)
- More obvious error message ("BACKEND_API_URL is not defined")

---

## Next Steps

1. ✅ **Phase 0 Complete**: Research documented in `research.md`
2. ✅ **Phase 1 Complete**: Design artifacts created (data-model.md, contracts/health.yaml, quickstart.md)
3. ⏭️ **Phase 2**: Run `/sp.tasks` to generate implementation tasks
4. 🔨 **Implementation**: Execute tasks using specialized agents (nextjs-ui-builder, fastapi-backend)
5. ✅ **Validation**: Run end-to-end tests and diagnostic agent
6. 📝 **ADR**: Document architectural decisions with `/sp.adr` (if requested)

**Estimated Effort**: 4-6 hours (2 hours frontend fix, 2 hours backend health endpoint, 2 hours diagnostic agent)
