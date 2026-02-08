# Implementation Plan: Fix "Failed to Fetch" Login Error

**Branch**: `007-fix-signin-405` | **Date**: 2026-02-04 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/007-fix-signin-405/spec.md`

## Summary

Fix the "Failed to fetch" error occurring during user signin by diagnosing and resolving the root cause, which is likely CORS misconfiguration between the Next.js frontend (localhost:3000) and FastAPI backend (localhost:8000). The current architecture uses direct backend API calls from the AuthProvider component, bypassing the Next.js API route. The fix involves verifying CORS configuration, ensuring OPTIONS preflight requests are handled correctly, and validating that session cookies are properly set and transmitted across the cross-origin boundary.

**Technical Approach:**
1. Diagnose the "Failed to fetch" error by checking browser console and network tab
2. Verify backend CORS configuration allows cross-origin requests with credentials
3. Test OPTIONS preflight handling on the backend `/api/auth/signin` endpoint
4. Confirm that `credentials: 'include'` is properly configured on frontend fetch requests
5. Validate session cookie transmission and storage after successful authentication
6. Implement enhanced error messaging to distinguish between network, CORS, and authentication errors

## Technical Context

**Language/Version**: TypeScript 5.x (frontend), Python 3.11+ (backend)
**Primary Dependencies**: Next.js 16+ (App Router), FastAPI, React 19.2.3, Better Auth 1.4.15
**Storage**: Neon Serverless PostgreSQL (existing schema, no changes required)
**Testing**: Manual testing via browser DevTools, Postman/curl for backend endpoint validation
**Target Platform**: Local development environment (frontend: localhost:3000, backend: localhost:8000)
**Project Type**: Web application (Next.js frontend + FastAPI backend)
**Performance Goals**: Signin requests complete within 3 seconds, zero network failures with proper CORS
**Constraints**: Must not break existing authentication architecture, must work in cross-origin development setup
**Scale/Scope**: Fix applies to signin endpoint only, affects all users attempting authentication

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Security-First Architecture (Principle II) ✅ PASS

- **Requirement**: User data isolation enforced at every layer, JWT validation on all endpoints
- **Compliance**: Existing backend auth.py:210-323 validates credentials with bcrypt, generates JWT tokens, and returns 401 for invalid credentials. No security violations introduced by this fix.
- **Action**: No security changes required. Fix focuses on network layer (CORS) without touching authentication logic.

### Stateless JWT Authentication (Principle IV) ✅ PASS

- **Requirement**: JWT tokens with 7-day expiry, signature verification, stateless architecture
- **Compliance**: Backend auth.py:272 generates JWT tokens via `generate_jwt_token()`. Frontend AuthProvider.tsx:88-94 uses direct backend calls with `credentials: 'include'`.
- **Action**: Fix will preserve existing JWT flow. No changes to token generation or validation.

### Database-Persisted State Management (Principle V) ✅ PASS

- **Requirement**: All data in Neon PostgreSQL with referential integrity
- **Compliance**: User authentication queries database via SQLModel (auth.py:98, 247). No in-memory state.
- **Action**: No database changes required. Fix is purely network/CORS layer.

### Technology Stack Constraints ✅ PASS

- **Requirement**: Next.js 16+ App Router, FastAPI, Better Auth JWT, no manual coding
- **Compliance**: Existing stack matches requirements. Fix will use Claude Code agents (fastapi-backend for CORS, nextjs-ui-builder for frontend if needed).
- **Action**: Use specialized agents as defined in CLAUDE.md agent coordination strategy.

### Authentication & Authorization Standards ✅ PASS

- **Requirement**: JWT tokens in Authorization header, bcrypt password hashing, 401/403 error codes
- **Compliance**: Backend auth.py implements correct signin flow (lines 210-323). Returns 401 for invalid credentials, sets cookies with proper flags.
- **Action**: Verify CORS headers allow cookies (`Access-Control-Allow-Credentials: true`) without changing auth logic.

### Gates Status

**All gates PASSED.** No constitution violations detected. This fix addresses network layer (CORS) without modifying authentication logic, database schema, or JWT token handling.

## Project Structure

### Documentation (this feature)

```text
specs/007-fix-signin-405/
├── spec.md              # Feature specification (completed)
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output - CORS diagnostics and troubleshooting
├── data-model.md        # N/A - no data model changes required
├── quickstart.md        # Phase 1 output - testing guide for signin fix
├── contracts/           # N/A - no API contract changes
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── api/
│   │   └── auth.py              # Signin endpoint - CORS validation target
│   ├── config.py                # Settings.allowed_origins - CORS config
│   └── main.py                  # CORSMiddleware setup - primary fix location
└── tests/
    └── test_auth_cors.py        # CORS preflight and credential tests (to be created)

frontend/
├── components/auth/
│   ├── AuthProvider.tsx         # Direct backend calls - verify fetch config
│   └── SigninForm.tsx           # Form submission - error handling validation
├── app/api/auth/signin/
│   └── route.ts                 # UNUSED proxy route - document status
└── lib/auth/
    └── utils.ts                 # Session utilities - cookie reading validation
```

**Structure Decision**: Web application structure with separate frontend and backend directories. This fix primarily targets `backend/src/main.py` for CORS middleware configuration and `backend/src/config.py` for allowed origins. Frontend code (AuthProvider.tsx) already correctly uses `credentials: 'include'` and should require no changes if backend CORS is configured properly.

## Complexity Tracking

> **No violations detected. This section is empty.**

## Phase 0: Research - CORS Diagnostics

### Research Questions

1. **What specific CORS headers are required for cross-origin authentication with cookies?**
   - Decision: Must include `Access-Control-Allow-Credentials: true` and specific origin (not wildcard `*`)
   - Rationale: Browser security policy blocks cookie transmission with wildcard origins when credentials are used
   - Alternatives considered: Using wildcard origins (rejected - doesn't work with credentials: 'include')

2. **How should OPTIONS preflight requests be handled for POST /api/auth/signin?**
   - Decision: FastAPI CORSMiddleware automatically handles OPTIONS with proper headers
   - Rationale: Middleware returns 204 No Content with Access-Control-Allow-Methods, Access-Control-Allow-Headers
   - Alternatives considered: Manual OPTIONS handler in auth.py (rejected - unnecessary with middleware)

3. **What are common causes of "Failed to fetch" errors in cross-origin fetch requests?**
   - Decision: Primary causes are missing CORS headers, backend unavailability, or network timeouts
   - Rationale: Browser console shows specific CORS errors if headers are missing; generic "Failed to fetch" indicates network/backend issues
   - Alternatives considered: Assuming frontend code issue (rejected - AuthProvider.tsx already has correct fetch config)

4. **What is the correct CORS configuration in FastAPI for development (localhost) vs production?**
   - Decision: Development allows `http://localhost:3000` and `http://127.0.0.1:3000`; production uses specific FRONTEND_URL
   - Rationale: Localhost and 127.0.0.1 are treated as different origins by browsers; both must be whitelisted
   - Alternatives considered: Using `allow_origins=["*"]` (rejected - blocks credentials)

5. **How can we verify that session cookies are being set and transmitted correctly?**
   - Decision: Use browser DevTools Application tab to inspect cookies, Network tab to verify Set-Cookie headers
   - Rationale: Visual confirmation in DevTools provides clear evidence of cookie transmission
   - Alternatives considered: Programmatic cookie testing (supplementary, not replacement for manual inspection)

### Research Findings Summary

**CORS Configuration Requirements:**
- `allow_origins`: Specific list of frontend URLs (localhost:3000, 127.0.0.1:3000)
- `allow_credentials=True`: Required for cookie transmission
- `allow_methods`: Must include POST and OPTIONS
- `allow_headers`: Can use ["*"] or specific headers (Content-Type, Authorization)
- `expose_headers`: May be needed for custom response headers

**Current Backend CORS Status (backend/src/main.py:32-39):**
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,  # Uses config
    allow_credentials=True,  # ✅ CORRECT
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],  # ✅ CORRECT
    allow_headers=["*"],  # ✅ CORRECT
    expose_headers=["*"],  # ✅ CORRECT
)
```

**Current Config CORS Origins (backend/src/config.py:48-68):**
```python
@property
def allowed_origins(self) -> List[str]:
    origins = [self.FRONTEND_URL]  # Default: http://localhost:3000

    if self.ENVIRONMENT == "development":
        dev_origins = ["http://localhost:3000", "http://127.0.0.1:3000"]
        for origin in dev_origins:
            if origin not in origins:
                origins.append(origin)

    return origins
```

**Analysis**: Backend CORS configuration appears correct. Likely issues:
1. **Backend not running**: If FastAPI server is down, frontend gets "Failed to fetch"
2. **Wrong port**: If backend is on different port than expected, requests fail
3. **Environment variable mismatch**: NEXT_PUBLIC_API_URL on frontend may not match backend port
4. **Preflight failure**: Browser may be blocking due to missing CORS headers (but config looks correct)

**Next Steps**: Create diagnostic checklist and testing procedures in quickstart.md.

## Phase 1: Design & Contracts

### Data Model

**N/A** - No data model changes required. This fix operates at the network layer (CORS configuration) and does not modify database schema, user model, or authentication data structures.

### API Contracts

**N/A** - No API contract changes required. The existing `POST /api/auth/signin` endpoint contract remains unchanged:

**Request:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response (200 OK):**
```json
{
  "message": "Signed in successfully",
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "created_at": "2026-02-04T10:30:00Z",
    "updated_at": "2026-02-04T10:30:00Z"
  },
  "token": "jwt-token-string"
}
```

**Response (401 Unauthorized):**
```json
{
  "detail": "Invalid email or password"
}
```

**Headers (Response):**
```
Set-Cookie: better-auth.session.token=<token>; Path=/; SameSite=Lax; Max-Age=604800
Access-Control-Allow-Origin: http://localhost:3000
Access-Control-Allow-Credentials: true
```

### Architecture Diagrams

#### Authentication Request/Response Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│ Frontend (Next.js - localhost:3000)                                  │
│                                                                       │
│  SigninForm.tsx                                                      │
│  ┌──────────────────────────────────────────────────────┐           │
│  │ User submits email + password                         │           │
│  │ ↓                                                     │           │
│  │ Calls: useAuth().login(email, password)              │           │
│  └────────────────────────────┬─────────────────────────┘           │
│                                ↓                                     │
│  AuthProvider.tsx (lines 88-94)                                     │
│  ┌──────────────────────────────────────────────────────┐           │
│  │ fetch(`${BACKEND_API_URL}/api/auth/signin`, {        │           │
│  │   method: "POST",                                    │           │
│  │   headers: { "Content-Type": "application/json" },   │           │
│  │   body: JSON.stringify({ email, password }),         │           │
│  │   credentials: 'include'  // ✅ Allow cookies        │           │
│  │ })                                                   │           │
│  └────────────────────────────┬─────────────────────────┘           │
└────────────────────────────────┼─────────────────────────────────────┘
                                 │
                                 │ HTTP POST Request
                                 │ Origin: http://localhost:3000
                                 │
                                 ↓
┌─────────────────────────────────────────────────────────────────────┐
│ Backend (FastAPI - localhost:8000)                                   │
│                                                                       │
│  main.py - CORSMiddleware (lines 32-39)                             │
│  ┌──────────────────────────────────────────────────────┐           │
│  │ 1. Check Origin header: http://localhost:3000        │           │
│  │ 2. Verify origin in settings.allowed_origins         │           │
│  │ 3. If match: Add CORS headers to response            │           │
│  │    - Access-Control-Allow-Origin: <origin>           │           │
│  │    - Access-Control-Allow-Credentials: true          │           │
│  │ 4. If no match: Block request (CORS error)           │           │
│  └────────────────────────────┬─────────────────────────┘           │
│                                ↓                                     │
│  auth.py - signin() (lines 210-323)                                 │
│  ┌──────────────────────────────────────────────────────┐           │
│  │ 1. Normalize email to lowercase                      │           │
│  │ 2. Query database: SELECT * FROM users WHERE email=? │           │
│  │ 3. Verify password with bcrypt.checkpw()             │           │
│  │ 4. Generate JWT token (7-day expiry)                 │           │
│  │ 5. Set cookie: better-auth.session.token=<token>     │           │
│  │ 6. Return JSON response with user data + token       │           │
│  └────────────────────────────┬─────────────────────────┘           │
└────────────────────────────────┼─────────────────────────────────────┘
                                 │
                                 │ HTTP Response
                                 │ Status: 200 OK
                                 │ Headers:
                                 │   Set-Cookie: better-auth.session.token=...
                                 │   Access-Control-Allow-Origin: http://localhost:3000
                                 │   Access-Control-Allow-Credentials: true
                                 │
                                 ↓
┌─────────────────────────────────────────────────────────────────────┐
│ Frontend (Next.js - localhost:3000)                                  │
│                                                                       │
│  AuthProvider.tsx (lines 108-128)                                   │
│  ┌──────────────────────────────────────────────────────┐           │
│  │ 1. Wait for session cookie (waitForSession)          │           │
│  │ 2. Call checkAuth() to update state                  │           │
│  │ 3. Redirect to /dashboard                            │           │
│  └──────────────────────────────────────────────────────┘           │
└─────────────────────────────────────────────────────────────────────┘
```

#### CORS Preflight Flow (OPTIONS Request)

```
Browser detects cross-origin POST with custom headers
↓
Sends OPTIONS preflight request
↓
┌─────────────────────────────────────────────────────────────────────┐
│ OPTIONS http://localhost:8000/api/auth/signin                        │
│ Origin: http://localhost:3000                                        │
│ Access-Control-Request-Method: POST                                  │
│ Access-Control-Request-Headers: content-type                         │
└─────────────────────────────────────────────────────────────────────┘
↓
┌─────────────────────────────────────────────────────────────────────┐
│ Backend CORSMiddleware responds:                                     │
│ Status: 204 No Content                                               │
│ Access-Control-Allow-Origin: http://localhost:3000                   │
│ Access-Control-Allow-Methods: POST, OPTIONS, GET, ...                │
│ Access-Control-Allow-Headers: content-type, authorization, ...       │
│ Access-Control-Allow-Credentials: true                               │
└─────────────────────────────────────────────────────────────────────┘
↓
Browser allows actual POST request to proceed
```

### Diagnostic Checklist

**Pre-Flight Checks (Environment Validation):**

1. ✅ **Backend Running**: FastAPI server is running on correct port
   - Command: `curl http://localhost:8000/` (should return health check)
   - Expected: `{"status": "ok", "environment": "development", ...}`

2. ✅ **Frontend Environment Variable**: NEXT_PUBLIC_API_URL matches backend
   - Check: `frontend/.env.local` or `frontend/.env`
   - Expected: `NEXT_PUBLIC_API_URL=http://localhost:8000`

3. ✅ **Database Connected**: Backend can connect to Neon PostgreSQL
   - Check backend startup logs for database connection confirmation
   - Expected: No "database connection failed" errors

4. ✅ **CORS Origins Configured**: Backend config includes frontend URL
   - Check: `backend/src/config.py` Settings.allowed_origins property
   - Expected: Returns list containing `http://localhost:3000`

**Network Diagnostics (Browser DevTools):**

5. ✅ **OPTIONS Preflight Success**: Browser sends OPTIONS, receives 204
   - Location: Network tab → Filter: XHR → Look for OPTIONS request before POST
   - Expected: Status 204, Access-Control-Allow-Origin header present

6. ✅ **POST Request Reaches Backend**: POST /api/auth/signin sends successfully
   - Location: Network tab → Find POST request to /api/auth/signin
   - Expected: Status 200 (valid creds) or 401 (invalid creds), NOT "Failed to fetch"

7. ✅ **CORS Headers Present**: Response includes Access-Control-Allow-Origin
   - Location: Network tab → POST request → Headers → Response Headers
   - Expected:
     - `Access-Control-Allow-Origin: http://localhost:3000`
     - `Access-Control-Allow-Credentials: true`

8. ✅ **Cookie Set**: Set-Cookie header present in response
   - Location: Network tab → POST request → Headers → Response Headers
   - Expected: `Set-Cookie: better-auth.session.token=<token>; ...`

9. ✅ **Cookie Stored**: Browser stores cookie after signin
   - Location: Application tab → Cookies → http://localhost:3000
   - Expected: `better-auth.session.token` exists with JWT value

**Error Analysis (Console):**

10. ✅ **No CORS Errors**: Console does not show CORS-related errors
    - Expected: No messages like "has been blocked by CORS policy"
    - If present: Backend CORS config issue

11. ✅ **No Network Errors**: Console does not show "Failed to fetch"
    - Expected: No generic network error messages
    - If present: Backend unavailable or wrong URL

12. ✅ **Structured Auth Errors**: Invalid credentials show JSON error (not fetch error)
    - Expected: Frontend displays "Invalid email or password" from JSON response
    - Not expected: Generic "Failed to fetch" for wrong password

### Quality Validation Checklist

**Functional Tests:**

- [ ] **Valid Credentials**: User with correct email/password can sign in successfully
- [ ] **Invalid Credentials**: Wrong password returns 401 with JSON error (not "Failed to fetch")
- [ ] **Non-Existent User**: Unknown email returns 401 with same generic error
- [ ] **Session Persistence**: After signin, user remains authenticated across page refresh
- [ ] **Cookie Transmission**: Subsequent requests include authentication cookie

**CORS Tests:**

- [ ] **Preflight Success**: OPTIONS request returns 204 with correct headers
- [ ] **Cross-Origin POST**: POST from localhost:3000 to localhost:8000 succeeds
- [ ] **Credentials Allowed**: `Access-Control-Allow-Credentials: true` in response
- [ ] **Specific Origin**: Response includes specific origin, not wildcard `*`

**Error Handling Tests:**

- [ ] **Backend Down**: Clear error message (not just "Failed to fetch")
- [ ] **Wrong URL**: Frontend shows connection error with helpful message
- [ ] **Timeout**: Slow backend returns timeout error, not silent failure
- [ ] **Malformed JSON**: Backend returns HTML? Frontend handles gracefully

**Security Tests:**

- [ ] **HttpOnly Cookie**: Cookie cannot be accessed via JavaScript (if using httpOnly=true)
- [ ] **Secure Flag**: Secure flag set in production environment
- [ ] **SameSite Lax**: Cookie includes SameSite=Lax to prevent CSRF
- [ ] **Token Expiry**: JWT token expires after 7 days as configured

## Phase 2: Implementation Strategy

**Phase 2 will be executed by /sp.tasks command (NOT part of /sp.plan output).**

The tasks will follow this implementation order:

### Phase 2.1: Environment & Server Validation
- Verify backend is running and accessible
- Validate NEXT_PUBLIC_API_URL environment variable
- Test backend health check endpoint
- Confirm database connectivity

### Phase 2.2: CORS Configuration Validation
- Review backend/src/main.py CORSMiddleware configuration
- Verify settings.allowed_origins includes frontend URLs
- Test OPTIONS preflight handling
- Validate CORS headers in responses

### Phase 2.3: Frontend Request Validation
- Confirm AuthProvider.tsx uses correct API URL
- Verify credentials: 'include' is set on fetch requests
- Test error handling in SigninForm.tsx
- Validate session waiting logic

### Phase 2.4: End-to-End Testing
- Test signin with valid credentials
- Test signin with invalid credentials
- Test network error scenarios
- Verify session cookie persistence

### Phase 2.5: Documentation & Cleanup
- Document common "Failed to fetch" troubleshooting steps
- Create runbook for diagnosing CORS issues
- Update frontend error messages for better diagnostics

## Decisions Needing Documentation

### Decision 1: Direct Backend Calls vs Next.js API Route Proxy

**Context**: Frontend can either call backend directly or proxy through Next.js API routes.

**Decision**: Use direct backend calls (current architecture)

**Rationale**:
- AuthProvider.tsx:88-94 already implements direct calls with `credentials: 'include'`
- Direct calls reduce latency (no proxy hop)
- CORS must be configured properly regardless of approach
- Next.js API route marked "UNUSED" (route.ts:6-9) indicates intentional architecture choice
- Better Auth cookie handling works better with direct backend communication

**Alternatives Considered**:
- Proxy through Next.js API route: Rejected because it adds unnecessary complexity, introduces a single point of failure, and still requires CORS configuration for cookie transmission
- Client-side only auth: Rejected because backend must validate tokens on protected endpoints

**ADR Required**: No (architectural pattern already established in Phase II)

### Decision 2: Error Response Format

**Context**: Frontend needs to distinguish between network errors, CORS errors, and authentication errors.

**Decision**: Use standard HTTP status codes with JSON error responses

**Format**:
- 200 OK: Successful authentication with user data + token
- 401 Unauthorized: Invalid credentials with `{"detail": "Invalid email or password"}`
- 500 Internal Server Error: Server error with `{"detail": "An error occurred during signin. Please try again."}`
- Network errors: Caught in frontend with clear messaging ("Unable to connect to server")
- CORS errors: Browser console shows specific CORS policy error

**Rationale**:
- Status codes provide semantic meaning that frontend can interpret
- Generic auth error messages prevent email enumeration (security best practice)
- Structured JSON errors allow programmatic error handling
- Browser handles CORS errors at console level (cannot be caught by JavaScript)

**Alternatives Considered**:
- Custom error codes in response body: Rejected because HTTP status codes are standard
- Detailed error messages: Rejected because they reveal security information (e.g., "email not found" vs "password incorrect")

**ADR Required**: No (standard RESTful error handling pattern)

### Decision 3: Cookie Security Configuration

**Context**: Session cookies must be secure but readable by frontend for auth state.

**Decision**: Use non-httpOnly cookies with Secure flag in production

**Configuration** (backend/src/api/auth.py:278-293):
```python
cookie_options = [
    f"better-auth.session.token={token}",
    # HttpOnly commented out to allow client-side session checking
    "Path=/",
    "SameSite=Lax",
    f"Max-Age={60 * 60 * 24 * 7}",  # 7 days
]
if settings.is_production:
    cookie_options.append("Secure")
```

**Rationale**:
- Non-httpOnly allows frontend to read cookie for auth state (isAuthenticated checks)
- SameSite=Lax prevents CSRF attacks
- Secure flag in production ensures HTTPS transmission
- 7-day Max-Age matches JWT token expiration
- Path=/ makes cookie available across entire application

**Alternatives Considered**:
- HttpOnly cookies: Rejected because frontend needs to read cookie for session validation
- Local storage: Rejected because cookies are more secure (SameSite protection) and automatically sent with requests
- Session storage: Rejected because session storage doesn't persist across tabs

**ADR Required**: No (implementation follows Better Auth recommendations)

### Decision 4: Testing Strategy

**Context**: Automated vs manual testing for CORS and network issues.

**Decision**: Primarily manual testing via browser DevTools with supplementary curl tests

**Approach**:
1. Manual testing in browser with DevTools Network and Console tabs
2. curl/Postman for backend endpoint validation
3. Automated tests for CORS headers (optional enhancement)

**Rationale**:
- CORS errors only appear in browser (not in curl or backend tests)
- Browser DevTools provide visual confirmation of cookie transmission
- Manual testing matches real user experience
- Automated CORS tests are complex to set up and may give false positives

**Alternatives Considered**:
- Automated browser tests (Playwright): Rejected for this fix due to setup complexity (can be added later)
- Backend-only tests: Rejected because they cannot reproduce CORS preflight behavior
- Integration tests: Supplementary, not replacement for manual testing

**ADR Required**: No (pragmatic testing approach for network layer fix)

## Architecture Decision Records

**No ADRs required for this fix.** All decisions follow established patterns from Phase II authentication implementation. The fix addresses network layer configuration (CORS) without introducing new architectural patterns or making significant technical choices that require long-term documentation.

If during implementation we discover the need for architectural changes (e.g., switching from direct backend calls to Next.js proxy), an ADR should be created at that time.

## Agent Context Update

After completing this plan, the agent-specific context file will be updated to reflect the new knowledge gained about CORS configuration and cross-origin authentication patterns.

**Updated Technologies** (to be added to CLAUDE.md):
- CORS configuration for cross-origin authentication with cookies
- OPTIONS preflight handling in FastAPI
- Browser cookie transmission with `credentials: 'include'`
- Troubleshooting "Failed to fetch" errors in Next.js + FastAPI architecture

**Updated Patterns**:
- Direct backend API calls from Next.js AuthProvider (bypassing Next.js API routes)
- Non-httpOnly cookies for session management with client-side auth state
- CORS allowed_origins configuration for localhost development

## Summary & Next Steps

**Summary**: The "Failed to fetch" error is a network layer issue, not an authentication logic problem. The current backend CORS configuration appears correct (main.py:32-39), but the error persists. The fix requires systematic diagnosis to identify whether the issue is:
1. Backend not running or on wrong port
2. Frontend environment variable pointing to wrong URL
3. Browser blocking cookies due to CORS policy
4. OPTIONS preflight failing before POST request

The implementation plan provides comprehensive diagnostics checklists and testing procedures to identify and resolve the root cause.

**Next Steps**:
1. Run `/sp.tasks` to generate actionable tasks from this implementation plan
2. Execute Phase 2.1 tasks to validate environment and server configuration
3. Execute Phase 2.2 tasks to verify CORS configuration and test OPTIONS preflight
4. Execute Phase 2.3 tasks to validate frontend request configuration
5. Execute Phase 2.4 tasks for end-to-end testing with valid and invalid credentials
6. Document findings and create troubleshooting runbook

**Success Criteria**: Zero "Failed to fetch" errors during signin attempts, proper CORS headers in all responses, session cookies set and readable by frontend, users can successfully authenticate with valid credentials.
