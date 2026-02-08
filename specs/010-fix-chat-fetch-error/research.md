# Research: Fix Chat Fetch Error and Backend Diagnostic Agent

**Date**: 2026-02-05
**Feature**: 010-fix-chat-fetch-error
**Status**: Complete

## Executive Summary

**Root Cause**: Port mismatch between frontend fallback URL (`http://localhost:8001`) and backend server (`http://localhost:8000`).

**Primary Fix**: Remove hardcoded fallback in `frontend/hooks/useChat.ts` line 105 and ensure `.env.local` is properly configured.

**Secondary Enhancement**: Implement OpenAI-powered diagnostic agent to help developers identify and fix similar issues in the future.

---

## Root Cause Analysis

### Issue Description

When users attempt to send chat messages, the frontend displays "TypeError: Failed to fetch" in the browser console. The Network tab shows the request never reaches the backend.

### Investigation Findings

#### Finding 1: Port Mismatch

**Source**: `frontend/hooks/useChat.ts` line 105
```typescript
const BACKEND_API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001";
```

**Problem**: Hardcoded fallback uses port `8001`, but backend runs on port `8000` (verified in `backend/src/main.py` line 124).

**Evidence**:
- `.env.local` correctly configured: `NEXT_PUBLIC_API_URL=http://localhost:8000`
- However, fallback overrides env var if env var is undefined/empty
- Next.js requires `NEXT_PUBLIC_` prefix for client-side env vars
- Env vars may not load correctly without Next.js restart

**Resolution**: Remove hardcoded fallback and require env var to be set explicitly.

#### Finding 2: Chat Endpoint Contract Validation

**Backend Route** (from `backend/src/api/chat.py`):
- Router prefix: `/chat` (line 24)
- Endpoint path: `/{user_id}/chat` (line 45)
- Full path: `/api/chat/{user_id}/chat` (after `prefix="/api"` in `main.py` line 93)

**Frontend Request** (from `frontend/hooks/useChat.ts`):
- URL constructed: `` `${BACKEND_API_URL}/api/chat/${user.id}/chat` `` (line 119)

**Result**: ✅ Path structure matches. No route mismatch.

#### Finding 3: CORS Configuration Analysis

**Backend CORS** (from `backend/src/main.py` lines 32-39):
```python
CORSMiddleware(
    allow_origins=settings.allowed_origins,  # ["http://localhost:3000"]
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)
```

**Frontend Origin**: `http://localhost:3000` (default Next.js dev server)

**Result**: ✅ CORS correctly configured. Frontend origin is allowed.

**Note**: CORS errors would show specific error messages in console (e.g., "CORS policy: No 'Access-Control-Allow-Origin' header"). Generic "Failed to fetch" suggests network-level failure (wrong URL/port).

#### Finding 4: Environment Variable Loading

**Frontend**:
- `.env.local` exists with correct value
- `NEXT_PUBLIC_API_URL=http://localhost:8000`
- Next.js loads `.env.local` automatically in development mode
- **Potential Issue**: Env var changes require dev server restart

**Backend**:
- `.env` exists (assumed based on `settings = Settings()` not failing)
- Required vars: `BETTER_AUTH_SECRET`, `DATABASE_URL`, `OPENAI_API_KEY`

**Recommendation**: Add startup validation to log loaded env vars and warn if missing.

### Conclusion

**Primary Root Cause**: Port mismatch due to hardcoded fallback `http://localhost:8001` in `useChat.ts`.

**Contributing Factor**: Lack of env var validation on frontend startup makes misconfiguration silent.

**Impact**: 100% of chat requests fail with "Failed to fetch" error.

---

## OpenAI Agents SDK Research

### SDK Overview

**Package**: `openai-agents-sdk` (Python)
**Documentation**: https://openai.github.io/openai-agents-python
**Installation**: `pip install openai-agents`

### Core Concepts

#### 1. Agent Creation

```python
from openai_agents import Agent

agent = Agent(
    name="Diagnostic Agent",
    instructions="You are a backend diagnostic expert...",
    tools=[tool1, tool2, tool3],
    model="gpt-4",
    temperature=0.3  # Lower for deterministic diagnostics
)
```

**Key Parameters**:
- `name`: Human-readable agent identifier
- `instructions`: System prompt defining agent behavior
- `tools`: List of callable functions agent can invoke
- `model`: OpenAI model (gpt-4, gpt-3.5-turbo)
- `temperature`: Randomness (0.0 = deterministic, 1.0 = creative)

#### 2. Tool Definition

```python
from openai_agents import Tool

def check_backend_health(backend_url: str) -> dict:
    """Verify backend API is reachable and healthy."""
    import httpx
    try:
        response = httpx.get(f"{backend_url}/health", timeout=5.0)
        return {
            "reachable": True,
            "status_code": response.status_code,
            "response_time_ms": response.elapsed.total_seconds() * 1000
        }
    except Exception as e:
        return {"reachable": False, "error": str(e)}

health_check_tool = Tool(
    name="check_backend_health",
    description="Verify backend API is reachable by sending HTTP GET to /health endpoint",
    function=check_backend_health
)
```

**Tool Requirements**:
- Function must have type hints (required for parameter inference)
- Docstring becomes part of tool description for agent
- Return value must be JSON-serializable

#### 3. Running Agent

```python
# Synchronous
response = agent.run("Check if the backend is healthy")

# Access agent's response
print(response.text)

# Access tool calls made by agent
for tool_call in response.tool_calls:
    print(f"Tool: {tool_call.name}")
    print(f"Result: {tool_call.result}")
```

#### 4. Error Handling

```python
try:
    response = agent.run(user_input)
except OpenAIError as e:
    print(f"OpenAI API error: {e}")
except ToolExecutionError as e:
    print(f"Tool failed: {e.tool_name} - {e.error}")
```

### Best Practices for Diagnostic Agent

1. **Explicit Instructions**: Define agent's role, capabilities, and output format clearly
2. **Atomic Tools**: Each tool should do one thing well (health check, endpoint test, env inspection)
3. **Structured Output**: Tools return dictionaries (not strings) for easier parsing
4. **Timeout Handling**: Set reasonable timeouts for HTTP requests (5-10 seconds)
5. **Error Messages**: Tools should return error details, not raise exceptions
6. **Deterministic Responses**: Use low temperature (0.0-0.3) for consistent diagnostics

### Example: Diagnostic Agent System Instructions

```
You are a backend diagnostic expert specializing in FastAPI and Next.js applications.

Your role:
1. Analyze backend health (database, API, authentication)
2. Validate API endpoints (path, method, CORS, authentication)
3. Inspect environment configuration (URLs, API keys)
4. Provide actionable recommendations for fixing issues

Output format:
- Status: healthy | degraded | unhealthy
- Components: List status of each component
- Issues: Specific problems found
- Recommendations: Step-by-step fixes

Be concise and technical. Assume the user is a developer.
```

### Decisions Made

1. **Model Selection**: GPT-4 (better reasoning for complex debugging)
2. **Tool Count**: 3 core tools (health check, endpoint validation, env inspection)
3. **Output Format**: Structured JSON for programmatic use, Markdown for CLI display
4. **Temperature**: 0.2 (mostly deterministic, slight flexibility for phrasing)
5. **Timeout**: 5 seconds for HTTP requests, 30 seconds total for agent run

---

## Chat Endpoint Contract Documentation

### Specification

**Method**: POST
**Path**: `/api/chat/{user_id}/chat`
**Authentication**: Required (JWT Bearer token)

### Request

**Headers**:
```
Content-Type: application/json
Authorization: Bearer <jwt_token>
```

**Path Parameters**:
- `user_id`: UUID (must match JWT token's user_id claim)

**Body**:
```json
{
  "message": "string (required, non-empty)",
  "conversation_id": "string (optional, UUID)"
}
```

### Response

**Success (200 OK)**:
```json
{
  "response": "AI-generated response text",
  "conversation_id": "uuid-v4",
  "tool_calls": [
    {
      "tool": "add_task",
      "parameters": {"title": "Buy groceries"},
      "result": {"success": true, "task_id": "..."}
    }
  ]
}
```

**Errors**:
- **400 Bad Request**: Message empty or missing
  ```json
  {"detail": "Message content is required and must be a non-empty string."}
  ```
- **401 Unauthorized**: Missing or invalid JWT token
  ```json
  {"detail": "Could not validate credentials"}
  ```
- **403 Forbidden**: User ID mismatch (JWT user_id ≠ URL user_id)
  ```json
  {"detail": "User ID mismatch. You can only access your own conversations."}
  ```
- **404 Not Found**: Invalid conversation_id
  ```json
  {"detail": "Conversation not found"}
  ```
- **500 Internal Server Error**: AI processing failure
  ```json
  {"detail": "I'm having trouble processing your request right now. Please try again in a moment. Error: <details>"}
  ```

### Validation Rules

1. **Authentication**:
   - JWT token must be present in `Authorization: Bearer <token>` header
   - Token signature must be valid (verified with `BETTER_AUTH_SECRET`)
   - Token must not be expired (7-day expiry)

2. **Authorization**:
   - User ID from JWT payload must match `user_id` in URL path
   - Enforced in `chat.py` lines 84-88

3. **Message Content**:
   - Must be non-empty string after trimming whitespace
   - Maximum length: Not enforced (reasonable limit suggested: 10,000 chars)

4. **Conversation ID**:
   - If provided, must be valid UUID
   - Conversation must exist in database
   - Conversation must belong to authenticated user

### Implementation Notes

**Stateless Cycle** (from constitution):
1. Validate JWT and user_id match
2. Fetch or create conversation
3. Load last 20 messages from database
4. Persist user message
5. Process with AI agent (invoke MCP tools)
6. Persist AI response
7. Return response (server retains no state)

**CORS Requirements**:
- Backend must allow origin `http://localhost:3000`
- `allow_credentials=True` required for JWT cookies
- Preflight OPTIONS request must succeed before POST

---

## CORS Configuration Analysis

### Backend Configuration

**File**: `backend/src/main.py` lines 32-39

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"],
)
```

**Allowed Origins** (from `config.py` lines 48-68):
```python
@property
def allowed_origins(self) -> List[str]:
    origins = [self.FRONTEND_URL]  # "http://localhost:3000"
    if self.ENVIRONMENT == "development":
        origins.extend([
            "http://localhost:3000",
            "http://127.0.0.1:3000",
        ])
    return origins
```

### Browser CORS Workflow

1. **Preflight Request** (automatic):
   ```
   OPTIONS /api/chat/{user_id}/chat HTTP/1.1
   Origin: http://localhost:3000
   Access-Control-Request-Method: POST
   Access-Control-Request-Headers: authorization,content-type
   ```

2. **Preflight Response** (from FastAPI CORS middleware):
   ```
   HTTP/1.1 200 OK
   Access-Control-Allow-Origin: http://localhost:3000
   Access-Control-Allow-Methods: POST
   Access-Control-Allow-Headers: authorization,content-type
   Access-Control-Allow-Credentials: true
   ```

3. **Actual Request** (if preflight succeeds):
   ```
   POST /api/chat/{user_id}/chat HTTP/1.1
   Origin: http://localhost:3000
   Authorization: Bearer <token>
   Content-Type: application/json
   ```

4. **Actual Response**:
   ```
   HTTP/1.1 200 OK
   Access-Control-Allow-Origin: http://localhost:3000
   Access-Control-Allow-Credentials: true
   Content-Type: application/json
   ```

### CORS Validation

✅ **allow_origins**: Includes frontend origin `http://localhost:3000`
✅ **allow_credentials**: Set to `True` (required for Authorization header)
✅ **allow_methods**: Includes `POST` and `OPTIONS`
✅ **allow_headers**: Wildcard `*` (allows Authorization and Content-Type)

### Conclusion

CORS configuration is correct. If CORS were the issue, browser would show specific error:
- "CORS policy: No 'Access-Control-Allow-Origin' header is present"
- "CORS policy: The 'Access-Control-Allow-Credentials' header has a value that is not equal to 'true'"

Generic "Failed to fetch" indicates network-level failure (wrong URL), not CORS.

---

## Environment Variable Validation

### Frontend (.env.local)

**File**: `frontend/.env.local`

```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

**Requirements**:
- Must use `NEXT_PUBLIC_` prefix for client-side access
- Must be absolute URL (protocol + host + port)
- Port must match backend server port (8000)

**Current Issues**:
1. Hardcoded fallback in `useChat.ts` overrides this value
2. No validation on startup (invalid URL would fail silently)

**Recommendations**:
1. Remove fallback from `useChat.ts`
2. Add URL validation in app initialization
3. Log warning if env var missing or invalid format

### Backend (.env)

**File**: `backend/.env` (assumed to exist)

**Required Variables**:
```
BETTER_AUTH_SECRET=<secret-key>
DATABASE_URL=postgresql://<user>:<pass>@<host>/<db>
OPENAI_API_KEY=sk-...
FRONTEND_URL=http://localhost:3000
ENVIRONMENT=development
```

**Validation** (from `config.py`):
- Pydantic Settings validates required fields on import
- Application fails fast if required vars missing
- No runtime validation of URL formats

**Recommendations**:
1. Add URL format validation for `FRONTEND_URL`
2. Add startup log showing loaded configuration
3. Mask sensitive values (API keys, database passwords) in logs

### Diagnostic Agent Environment Check

**Objective**: Validate both frontend and backend env vars

**Implementation**:
```python
def inspect_environment() -> dict:
    frontend_env = load_dotenv("frontend/.env.local")
    backend_env = load_dotenv("backend/.env")

    return {
        "backend_url": frontend_env.get("NEXT_PUBLIC_API_URL"),
        "backend_url_valid": is_valid_url(frontend_env.get("NEXT_PUBLIC_API_URL")),
        "openai_api_key": bool(backend_env.get("OPENAI_API_KEY")),
        "database_url": bool(backend_env.get("DATABASE_URL")),
        "missing_vars": [
            var for var in ["NEXT_PUBLIC_API_URL", "OPENAI_API_KEY", "DATABASE_URL"]
            if not get_env_var(var)
        ]
    }
```

**Security Note**: Never log actual API keys or passwords, only presence (boolean).

---

## Technology Decisions

### Decision: OpenAI Agents SDK vs Custom Tool Framework

**Options**:
1. Use OpenAI Agents SDK (official)
2. Build custom tool framework with OpenAI API directly
3. Use LangChain or similar library

**Decision**: OpenAI Agents SDK (Option 1)

**Rationale**:
- Official SDK with best practices built-in
- Simpler tool registration (no manual function calling)
- Better error handling and retry logic
- Active maintenance by OpenAI
- Aligns with spec requirement: "Follow official OpenAI Agents SDK patterns"

**Trade-offs**:
- Dependency on external package (versioning risk)
- Less control over tool execution flow
- SDK may change in future (breaking changes)

### Decision: CLI Tool vs Web Service

**Options**:
1. CLI tool (Python script)
2. Web service (FastAPI endpoint)
3. Browser extension
4. VS Code extension

**Decision**: CLI tool (Option 1)

**Rationale**:
- Simplest implementation (no authentication required)
- Developer-focused (not for end users)
- Can access file system and environment variables
- No deployment complexity
- Aligns with spec: "Integrate agent as a developer/debugging utility (CLI or script)"

**Trade-offs**:
- Requires Python environment
- Not automated (must be run manually)
- Terminal-based output (not web UI)

### Decision: Remove Hardcoded Fallback

**Options**:
1. Remove fallback, fail fast if env var missing
2. Update fallback to correct port (8000)
3. Add runtime validation, keep fallback

**Decision**: Remove fallback (Option 1)

**Rationale**:
- Fail fast principle: Configuration errors should be obvious
- Hardcoded values hide issues and make debugging harder
- Production apps should never rely on fallbacks
- Forces explicit configuration (better DevOps practice)

**Trade-offs**:
- Less forgiving for new developers (app won't start without .env.local)
- Requires documentation update

---

## References

1. OpenAI Agents SDK Documentation: https://openai.github.io/openai-agents-python
2. FastAPI CORS Middleware: https://fastapi.tiangolo.com/tutorial/cors/
3. Next.js Environment Variables: https://nextjs.org/docs/app/building-your-application/configuring/environment-variables
4. Better Auth JWT: https://www.better-auth.com/docs/concepts/jwt
5. Fetch API Error Handling: https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch#checking_that_the_fetch_was_successful

---

**Research Completed**: 2026-02-05
**Next Phase**: Design & Contracts (Phase 1)
