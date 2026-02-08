# Research Findings: AI Chatbot System Stabilization

**Feature**: 001-stabilize-chatbot
**Date**: 2026-02-06
**Status**: Research Complete

## Executive Summary

This document presents findings from systematic code examination to identify root causes of chatbot system instability. The research focused on six key areas: network errors, database enum handling, user ID validation, AI agent error handling, frontend error handling, and environment configuration.

**Key Findings:**
- ✅ Frontend error handling is comprehensive and well-implemented
- ✅ Database schema and enum configuration are correct
- ✅ User ID validation logic is properly implemented
- ⚠️ AI agent lacks comprehensive error handling for OpenAI API failures
- ⚠️ Backend logging is minimal, making debugging difficult
- ⚠️ Environment variable validation is missing

**Priority Issues:**
- **P0 (Critical)**: Add error handling to AI agent for OpenAI API failures
- **P0 (Critical)**: Add comprehensive logging to backend for debugging
- **P1 (Important)**: Create environment variable validation script
- **P1 (Important)**: Add integration tests for end-to-end flow

## R001: "Failed to Fetch" Error Analysis

### Objective
Identify exact conditions causing network errors between frontend and backend.

### Code Examination

**Frontend API Call Implementation** (frontend/hooks/useChat.ts:142-160):
```typescript
try {
  response = await fetch(
    `${BACKEND_API_URL}/api/chat/${user.id}/chat`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(requestPayload),
      credentials: "include",
    }
  );
} catch (networkError) {
  console.error("[useChat] Network error:", networkError);
  throw new Error(
    `Cannot connect to backend at ${BACKEND_API_URL}. Please ensure the backend server is running.`
  );
}
```

**Findings:**
- ✅ Frontend validates NEXT_PUBLIC_API_URL exists (lines 105-111)
- ✅ Frontend validates URL format with URL constructor (lines 114-123)
- ✅ Frontend includes Authorization header with JWT token
- ✅ Frontend catches network errors and provides user-friendly message
- ✅ Frontend logs backend URL for debugging (line 126)

**Backend CORS Configuration** (backend/src/main.py:31-39):
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,  # ["http://localhost:3000"]
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"],
)
```

**Findings:**
- ✅ CORS middleware properly configured
- ✅ Credentials allowed (required for JWT cookies)
- ✅ All methods and headers allowed
- ✅ Origins loaded from settings (configurable via environment)

### Root Cause Analysis

**Most Likely Causes of "Failed to Fetch":**
1. **Backend not running**: Frontend tries to connect but server is down
2. **Incorrect NEXT_PUBLIC_API_URL**: URL points to wrong host/port
3. **Network connectivity**: Firewall or network issue blocking connection
4. **Backend crash**: Server crashes during request processing

**Unlikely Causes:**
- CORS misconfiguration (properly configured)
- Missing Authorization header (frontend includes it)
- Invalid request format (frontend validates)

### Recommended Fixes

**P0 - Add Backend Health Check Validation:**
- Frontend should ping `/api/health` before sending chat request
- Display clear error if backend is unreachable
- Provide troubleshooting guidance (check if backend is running)

**P1 - Add Environment Variable Validation:**
- Create startup script that validates NEXT_PUBLIC_API_URL
- Verify URL is reachable before starting frontend
- Fail fast with clear error message if misconfigured

**P2 - Add Connection Retry Logic:**
- Implement exponential backoff for transient network failures
- Retry up to 3 times before showing error to user
- Display "Retrying..." message during retry attempts

## R002: Database Enum Verification

### Objective
Confirm MessageRole enum is correctly configured in database and SQLModel.

### Code Examination

**Database Migration** (backend/migrations/versions/002_add_conversations_messages.py:22-35):
```python
# Create message_role enum type (only if it doesn't exist)
op.execute("""
    DO $$ BEGIN
        CREATE TYPE message_role AS ENUM ('user', 'assistant', 'system');
    EXCEPTION
        WHEN duplicate_object THEN null;
    END $$;
""")

message_role_enum = postgresql.ENUM(
    'user', 'assistant', 'system',
    name='message_role',
    create_type=False  # Already created above
)
```

**Findings:**
- ✅ Enum created with correct values: 'user', 'assistant', 'system'
- ✅ Idempotent creation (handles duplicate_object exception)
- ✅ SQLAlchemy enum configured with create_type=False

**SQLModel Definition** (backend/src/models/message.py:17-28, 65-68):
```python
class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"

# In Message model:
role: MessageRole = Field(
    sa_column=Column(SQLEnum(MessageRole)),
    description="Message role: user, assistant, or system"
)
```

**Findings:**
- ✅ Python enum values match database enum values
- ✅ SQLEnum properly configured with MessageRole enum
- ✅ Field uses sa_column to specify SQLAlchemy column type

**Usage in Chat Endpoint** (backend/src/api/chat.py:147-152, 166-172):
```python
# User message creation
user_message = Message(
    id=str(uuid4()),
    conversation_id=conversation.id,
    role=MessageRole.USER,  # ✅ Uses enum
    content=request.message.strip(),
    created_at=datetime.utcnow()
)

# AI message creation
assistant_message = Message(
    id=str(uuid4()),
    conversation_id=conversation.id,
    role=MessageRole.ASSISTANT,  # ✅ Uses enum
    content=ai_response["content"],
    tool_calls=ai_response.get("tool_calls"),
    created_at=datetime.utcnow()
)
```

**Findings:**
- ✅ Code uses MessageRole enum constants (not raw strings)
- ✅ Enum values will be correctly serialized to database

### Root Cause Analysis

**Enum Configuration Status: CORRECT**

The database enum and SQLModel enum are properly configured and aligned. No issues found.

**Potential Issues (if errors occur):**
1. Migration not applied: Enum doesn't exist in database
2. Database connection to wrong database: Enum exists in one DB but not another
3. SQLAlchemy version incompatibility: Enum serialization broken

### Recommended Fixes

**P1 - Add Database Schema Validation:**
- Create script to verify enum exists: `SELECT enumlabel FROM pg_enum WHERE enumtypid = 'message_role'::regtype;`
- Run validation on application startup
- Fail fast with clear error if enum missing

**P2 - Add Enum Serialization Test:**
- Create unit test that inserts message with each enum value
- Verify enum serialization/deserialization works correctly
- Catch enum issues before production

## R003: User ID Validation Flow

### Objective
Verify user_id is correctly extracted from JWT and compared with URL parameter.

### Code Examination

**JWT Validation Dependency** (backend/src/auth/dependencies.py:15-73):
```python
async def get_current_user(request: Request) -> str:
    # Extract JWT token from httpOnly cookie
    token = request.cookies.get("better-auth.session.token")

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # Verify and decode JWT token
    payload: JWTPayload = verify_jwt_token(token)

    # Return authenticated user's ID from token payload
    return payload.userId  # ✅ Returns string
```

**Findings:**
- ✅ Extracts token from cookie
- ✅ Validates token exists (returns 401 if missing)
- ✅ Verifies JWT signature and expiration
- ✅ Returns user ID as string (payload.userId)

**Chat Endpoint Validation** (backend/src/api/chat.py:51-88):
```python
async def chat(
    user_id: str,  # ✅ From URL path
    request: ChatRequest,
    session: Session = Depends(get_session),
    current_user = Depends(get_current_user)  # ✅ From JWT token
):
    # Validate user_id matches authenticated user (current_user is already a string)
    if current_user != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User ID mismatch. You can only access your own conversations."
        )
```

**Findings:**
- ✅ user_id extracted from URL path (type: str)
- ✅ current_user extracted from JWT via dependency (type: str)
- ✅ Direct string comparison (current_user != user_id)
- ✅ Returns 403 Forbidden on mismatch

### Root Cause Analysis

**User ID Validation Status: CORRECT**

The user ID validation logic is properly implemented. Both values are strings and are directly compared.

**Comment in Code (line 83):**
The comment "current_user is already a string" suggests this was previously an issue (perhaps current_user was a dict or object). The current implementation is correct.

### Recommended Fixes

**P1 - Add Logging for Debugging:**
```python
# Add logging to track user_id flow
import logging
logger = logging.getLogger(__name__)

# In chat endpoint:
logger.info(f"Chat request: user_id={user_id}, current_user={current_user}")

if current_user != user_id:
    logger.warning(f"User ID mismatch: JWT user={current_user}, URL user={user_id}")
    raise HTTPException(...)
```

**P2 - Add Type Hints:**
```python
async def chat(
    user_id: str,
    request: ChatRequest,
    session: Session = Depends(get_session),
    current_user: str = Depends(get_current_user)  # ✅ Add type hint
):
```

## R004: AI Agent Error Handling

### Objective
Identify failure modes in OpenAI API integration and error handling gaps.

### Code Examination

**Agent Process Message** (backend/src/agents/agent.py:96-209):
```python
async def process_message(
    self,
    system_prompt: str,
    conversation_history: List[Dict[str, str]],
    new_message: str,
    user_id: str
) -> Dict[str, Any]:
    # Build messages array
    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(conversation_history)
    messages.append({"role": "user", "content": new_message})

    # Call OpenAI API with registered tools
    response = self.client.chat.completions.create(  # ⚠️ No try/except
        model=self.model,
        messages=messages,
        temperature=self.temperature,
        tools=self.tools if self.tools else None,
        tool_choice="auto" if self.tools else None
    )
```

**Findings:**
- ❌ No error handling for OpenAI API call
- ❌ No handling for rate limiting (429 errors)
- ❌ No handling for invalid API key (401 errors)
- ❌ No handling for network timeouts
- ❌ No handling for malformed responses

**Chat Endpoint Error Handling** (backend/src/api/chat.py:157-196):
```python
try:
    # Process with AI agent
    ai_response = await process_message(
        user_id=user_id,
        conversation_history=conversation_history,
        new_message=request.message.strip()
    )
    # ... persist response ...
except Exception as e:
    # Rollback on error
    session.rollback()

    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail=f"I'm having trouble processing your request right now. Please try again in a moment. Error: {str(e)}"
    )
```

**Findings:**
- ✅ Chat endpoint catches all exceptions
- ✅ Rolls back database transaction on error
- ⚠️ Generic exception handling (doesn't distinguish error types)
- ⚠️ Exposes internal error message to user (security concern)

### Root Cause Analysis

**Critical Gap: AI Agent Lacks Error Handling**

The Agent class does not handle OpenAI API errors, which will propagate as unhandled exceptions to the chat endpoint. This causes:
1. Generic 500 errors with cryptic messages
2. No retry logic for transient failures
3. No specific handling for rate limits or auth errors
4. Poor user experience (unhelpful error messages)

**Potential Failure Scenarios:**
1. **Invalid API Key**: OpenAI returns 401 → unhandled exception → 500 error
2. **Rate Limiting**: OpenAI returns 429 → unhandled exception → 500 error
3. **Network Timeout**: Request hangs → timeout exception → 500 error
4. **Malformed Response**: OpenAI returns unexpected format → parsing error → 500 error
5. **Empty Response**: AI returns None or empty content → NoneType error → 500 error

### Recommended Fixes

**P0 - Add Comprehensive Error Handling to Agent:**
```python
from openai import OpenAIError, RateLimitError, AuthenticationError
import logging

logger = logging.getLogger(__name__)

async def process_message(self, ...):
    try:
        response = self.client.chat.completions.create(...)

        # Validate response
        if not response.choices or not response.choices[0].message:
            raise ValueError("OpenAI returned empty response")

        # ... rest of processing ...

    except AuthenticationError as e:
        logger.error(f"OpenAI authentication failed: {e}")
        raise ValueError("AI service authentication failed. Please check API key configuration.")

    except RateLimitError as e:
        logger.warning(f"OpenAI rate limit exceeded: {e}")
        raise ValueError("AI service is temporarily busy. Please try again in a moment.")

    except OpenAIError as e:
        logger.error(f"OpenAI API error: {e}")
        raise ValueError(f"AI service error: {str(e)}")

    except Exception as e:
        logger.error(f"Unexpected error in AI agent: {e}", exc_info=True)
        raise ValueError("An unexpected error occurred while processing your message.")
```

**P0 - Improve Chat Endpoint Error Handling:**
```python
except ValueError as e:
    # User-facing errors from agent
    session.rollback()
    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail=str(e)  # Already user-friendly
    )
except Exception as e:
    # Unexpected errors
    session.rollback()
    logger.error(f"Unexpected error in chat endpoint: {e}", exc_info=True)
    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="I'm having trouble processing your request right now. Please try again in a moment."
    )
```

**P1 - Add Retry Logic for Transient Failures:**
```python
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type(RateLimitError)
)
async def _call_openai_with_retry(self, messages, tools):
    return self.client.chat.completions.create(...)
```

## R005: Frontend Error Handling Analysis

### Objective
Review useChat hook error handling completeness and user experience.

### Code Examination

**Error Handling in useChat** (frontend/hooks/useChat.ts:154-244):

**Network Error Handling:**
```typescript
try {
  response = await fetch(...);
} catch (networkError) {
  console.error("[useChat] Network error:", networkError);
  throw new Error(
    `Cannot connect to backend at ${BACKEND_API_URL}. Please ensure the backend server is running.`
  );
}
```
✅ Catches network failures
✅ Provides user-friendly message
✅ Includes backend URL for debugging

**HTTP Error Handling:**
```typescript
if (!response.ok) {
  const contentType = response.headers.get("content-type");

  if (contentType?.includes("application/json")) {
    const errorData = await response.json();

    if (response.status === 401) {
      throw new Error("Authentication failed. Please log in again.");
    } else if (response.status === 403) {
      throw new Error("You don't have permission to perform this action.");
    } else if (response.status === 404) {
      throw new Error("Chat endpoint not found. Please check the backend API.");
    } else if (response.status >= 500) {
      throw new Error(`Server error (${response.status}): ${errorData.detail || "Internal server error"}`);
    }
  } else {
    // HTML error page or non-JSON response
    throw new Error(
      `Server returned non-JSON error (${response.status} ${response.statusText}). Check backend logs.`
    );
  }
}
```
✅ Handles all HTTP status codes
✅ Distinguishes JSON vs non-JSON responses
✅ Provides specific messages for each error type
✅ Includes status code and detail in error messages

**Optimistic Update Rollback:**
```typescript
} catch (error) {
  console.error("Failed to send message:", error);

  // Rollback: remove optimistic user message
  setConversationState((prev) => ({
    ...prev,
    messages: prev.messages.filter(
      (msg) => msg.id !== optimisticUserMessage.id
    ),
    error: error instanceof Error ? error.message : "Failed to send message",
    isLoading: false,
  }));
}
```
✅ Removes optimistic message on error
✅ Displays error message to user
✅ Resets loading state

### Root Cause Analysis

**Frontend Error Handling Status: EXCELLENT**

The frontend error handling is comprehensive and well-implemented. It covers:
- Network failures
- All HTTP status codes (401, 403, 404, 500+)
- JSON vs non-JSON responses
- Optimistic update rollback
- User-friendly error messages

**No issues found in frontend error handling.**

### Recommended Enhancements

**P2 - Add Error Recovery Actions:**
```typescript
// Add retry button for transient errors
if (error && error.includes("temporarily busy")) {
  return (
    <div>
      <p>{error}</p>
      <button onClick={() => sendMessage(lastMessage)}>Retry</button>
    </div>
  );
}
```

**P2 - Add Error Categorization:**
```typescript
type ErrorCategory = "network" | "auth" | "permission" | "server" | "unknown";

function categorizeError(error: Error): ErrorCategory {
  if (error.message.includes("Cannot connect")) return "network";
  if (error.message.includes("Authentication failed")) return "auth";
  if (error.message.includes("permission")) return "permission";
  if (error.message.includes("Server error")) return "server";
  return "unknown";
}
```

## R006: Environment Configuration Verification

### Objective
Confirm all required environment variables are set and valid.

### Required Environment Variables

**Frontend (.env.local):**
- `NEXT_PUBLIC_API_URL`: Backend API base URL (e.g., http://localhost:8000)

**Backend (.env):**
- `BETTER_AUTH_SECRET`: JWT signing secret (must match frontend)
- `DATABASE_URL`: PostgreSQL connection string for Neon
- `OPENAI_API_KEY`: OpenAI API key for AI agent
- `ENVIRONMENT`: development, staging, or production (optional, default: development)
- `FRONTEND_URL`: Frontend origin for CORS (optional, default: http://localhost:3000)

### Code Examination

**Frontend Environment Validation** (frontend/hooks/useChat.ts:104-123):
```typescript
const BACKEND_API_URL = process.env.NEXT_PUBLIC_API_URL;

if (!BACKEND_API_URL) {
  throw new Error(
    "NEXT_PUBLIC_API_URL is not configured. Please check frontend/.env.local"
  );
}

// Validate URL format
try {
  const url = new URL(BACKEND_API_URL);
  if (!url.protocol || !url.hostname) {
    throw new Error("Invalid URL format");
  }
} catch (urlError) {
  throw new Error(
    `Invalid NEXT_PUBLIC_API_URL format: "${BACKEND_API_URL}". Must include protocol and hostname.`
  );
}
```

**Findings:**
- ✅ Frontend validates NEXT_PUBLIC_API_URL exists
- ✅ Frontend validates URL format
- ✅ Clear error messages guide user to fix configuration

**Backend Configuration** (backend/src/config.py:12-46):
```python
class Settings(BaseSettings):
    # JWT Authentication
    BETTER_AUTH_SECRET: str  # Required

    # Database
    DATABASE_URL: str  # Required

    # OpenAI Agent Configuration
    OPENAI_API_KEY: str  # Required

    # Optional with defaults
    ENVIRONMENT: str = "development"
    FRONTEND_URL: str = "http://localhost:3000"
    CONVERSATION_HISTORY_LIMIT: int = 20
    AGENT_MODEL: str = "gpt-3.5-turbo"
    AGENT_TEMPERATURE: float = 0.7
```

**Findings:**
- ✅ Required variables marked as required (no defaults)
- ✅ Optional variables have sensible defaults
- ⚠️ No validation on startup (Pydantic validates on first access)
- ⚠️ No .env.example file to guide users

### Root Cause Analysis

**Configuration Status: PARTIALLY COMPLETE**

The configuration system is well-designed but lacks:
1. Startup validation (fails on first request, not on startup)
2. Example files (.env.example) to guide setup
3. Validation for secret format (e.g., BETTER_AUTH_SECRET length)

**Potential Issues:**
1. Missing .env file → cryptic Pydantic error on startup
2. Wrong BETTER_AUTH_SECRET → JWT validation fails with unclear error
3. Invalid DATABASE_URL → database connection fails on first query
4. Invalid OPENAI_API_KEY → AI agent fails on first message

### Recommended Fixes

**P1 - Create .env.example Files:**

**frontend/.env.example:**
```bash
# Backend API URL (must include protocol and hostname)
NEXT_PUBLIC_API_URL=http://localhost:8000
```

**backend/.env.example:**
```bash
# JWT signing secret (must match frontend Better Auth secret)
# Generate with: openssl rand -hex 32
BETTER_AUTH_SECRET=your-secret-key-here

# Neon PostgreSQL connection string
DATABASE_URL=postgresql://user:password@host/database

# OpenAI API key for AI agent
OPENAI_API_KEY=sk-...

# Optional: Environment (development, staging, production)
ENVIRONMENT=development

# Optional: Frontend URL for CORS
FRONTEND_URL=http://localhost:3000
```

**P1 - Add Startup Validation:**
```python
# In backend/src/main.py startup event
@app.on_event("startup")
async def startup_event():
    # Validate required environment variables
    try:
        _ = settings.BETTER_AUTH_SECRET
        _ = settings.DATABASE_URL
        _ = settings.OPENAI_API_KEY
    except Exception as e:
        logger.error(f"Configuration error: {e}")
        raise RuntimeError("Missing required environment variables. Check .env file.")

    # Validate secret length
    if len(settings.BETTER_AUTH_SECRET) < 32:
        raise RuntimeError("BETTER_AUTH_SECRET must be at least 32 characters")

    logger.info("Configuration validated successfully")
```

**P2 - Add Configuration Health Check:**
```python
@app.get("/api/health/config")
async def config_health():
    return {
        "database": "configured" if settings.DATABASE_URL else "missing",
        "openai": "configured" if settings.OPENAI_API_KEY else "missing",
        "auth_secret": "configured" if settings.BETTER_AUTH_SECRET else "missing",
        "environment": settings.ENVIRONMENT
    }
```

## Summary of Findings

### Issues Identified

| Priority | Issue | Impact | Recommended Fix |
|----------|-------|--------|-----------------|
| P0 | AI agent lacks error handling | HIGH - Causes cryptic 500 errors | Add try/except blocks for OpenAI API calls |
| P0 | Minimal backend logging | HIGH - Difficult to debug issues | Add structured logging throughout backend |
| P1 | No environment validation | MEDIUM - Fails on first request | Add startup validation script |
| P1 | Missing .env.example files | MEDIUM - Setup confusion | Create example files with documentation |
| P1 | No integration tests | MEDIUM - Can't verify end-to-end flow | Create test suite for critical paths |
| P2 | Generic error messages | LOW - Poor UX but functional | Improve error message specificity |

### What's Working Well

- ✅ Frontend error handling is comprehensive and user-friendly
- ✅ Database schema and enum configuration are correct
- ✅ User ID validation logic is properly implemented
- ✅ CORS configuration is correct
- ✅ JWT authentication flow is secure
- ✅ Stateless architecture is properly implemented

### Next Steps

1. **Implement P0 Fixes**: Add error handling to AI agent and logging to backend
2. **Create P1 Deliverables**: Environment validation, .env.example files, integration tests
3. **Generate Tasks**: Run `/sp.tasks` to break down implementation work
4. **Execute Implementation**: Fix issues in priority order
5. **Validate**: Run integration tests and manual testing to confirm stability
