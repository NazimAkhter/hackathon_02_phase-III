# Research: Root Cause Analysis for 405 Method Not Allowed Error

**Feature**: 007-fix-signin-405
**Date**: 2026-02-04
**Status**: Complete

## Research Objectives

1. Identify the root cause of the 405 Method Not Allowed error on `/api/auth/signin`
2. Understand the current authentication flow architecture
3. Determine why AuthProvider is bypassing the Next.js API route
4. Evaluate best practices for Next.js App Router API route handlers
5. Identify potential race conditions or integration issues

## Current Implementation Analysis

### Authentication Flow Discovery

**Finding 1: Dual Authentication Paths**

The codebase has TWO different signin implementations:

1. **Next.js API Route** (`frontend/app/api/auth/signin/route.ts`):
   - Properly implements POST handler
   - Forwards requests to FastAPI backend
   - Sets authentication cookies
   - Returns JSON responses
   - **Status**: Correctly implemented according to Next.js App Router standards

2. **Direct Backend Calls** (`frontend/components/auth/AuthProvider.tsx` lines 88-94):
   ```typescript
   const BACKEND_API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
   const response = await fetch(`${BACKEND_API_URL}/api/auth/signin`, {
     method: "POST",
     headers: { "Content-Type": "application/json" },
     body: JSON.stringify({ email, password }),
     credentials: 'include',
   });
   ```
   - Calls FastAPI backend DIRECTLY, bypassing Next.js API route
   - **Status**: Intentional design based on comments about cookie handling

**Decision**: The architecture currently uses **direct backend calls** from AuthProvider, NOT the Next.js API route.

### Root Cause Hypothesis

**Hypothesis 1**: 405 error occurs when Next.js API route is called incorrectly

Potential causes:
- Browser preflight OPTIONS request not handled
- GET request made instead of POST (navigation or direct URL access)
- Route file not properly exported or built
- Caching issues in Next.js dev server

**Hypothesis 2**: 405 error is a red herring

The reported issue may not be affecting the actual signin flow since AuthProvider bypasses the Next.js route entirely. The error might occur from:
- Direct browser navigation to `/api/auth/signin` (GET request)
- Development server cache corruption
- Test scripts using wrong HTTP method

**Hypothesis 3**: Environment configuration mismatch

The `NEXT_PUBLIC_API_URL` environment variable defaults differ:
- `route.ts`: Defaults to `http://localhost:8001`
- `AuthProvider.tsx`: Defaults to `http://localhost:8000`

This could cause routing confusion or indicate which backend port is actually in use.

## Best Practices Research

### Next.js App Router API Routes

**Standard Structure** (from Next.js 13+ documentation):

```typescript
// app/api/route/route.ts
import { NextRequest, NextResponse } from 'next/server';

export async function GET(request: NextRequest) {
  // Handle GET requests
}

export async function POST(request: NextRequest) {
  // Handle POST requests
}

export async function PUT(request: NextRequest) {
  // Handle PUT requests
}

// Optionally handle unsupported methods
export async function OPTIONS(request: NextRequest) {
  return new NextResponse(null, {
    status: 204,
    headers: {
      'Allow': 'GET, POST, PUT',
    },
  });
}
```

**Key Requirements**:
1. Export named async functions for each HTTP method
2. Use `NextRequest` and `NextResponse` types
3. Return `NextResponse` objects
4. Named exports (not default exports)

**Current Implementation Compliance**: ✅ PASS

The existing `route.ts` follows all Next.js App Router conventions correctly.

### 405 Method Not Allowed Handling

**Best Practice**: Explicitly handle unsupported methods or let Next.js return default 405.

Next.js automatically returns 405 for unhandled methods, but explicit handling provides:
- Better error messages
- CORS preflight support
- Method listing in `Allow` header

**Recommendation**: Add OPTIONS handler for CORS preflight and explicit 405 handling.

### Cross-Origin Authentication

**Research Finding**: Direct backend calls vs. Next.js API proxy

**Option A: Direct Backend Calls** (current implementation)
- **Pros**:
  - Fewer round trips (client → backend directly)
  - Simpler debugging (no proxy layer)
  - Better cookie handling with `credentials: 'include'`
- **Cons**:
  - Requires CORS configuration on backend
  - Exposes backend URL to client
  - Cannot hide API keys or secrets

**Option B: Next.js API Route Proxy** (unused current code)
- **Pros**:
  - Hides backend URL from client
  - Can add server-side logic (rate limiting, logging)
  - Simplifies CORS (same-origin requests from client perspective)
  - Can inject API keys securely
- **Cons**:
  - Extra round trip (client → Next.js → backend)
  - Cookie handling complexity (different domains)
  - More infrastructure to maintain

**Current Architecture Decision**: The project uses **Option A** (direct backend calls) based on comments in AuthProvider.tsx mentioning "credentials: 'include'" and "CRITICAL: Allow cross-origin cookies".

## Integration Analysis

### Why AuthProvider Bypasses Next.js Route

**Evidence from code comments** (AuthProvider.tsx line 93):
```typescript
credentials: 'include', // CRITICAL: Allow cross-origin cookies
```

**Rationale**:
- FastAPI backend sets authentication cookies directly on backend domain
- Using Next.js proxy would require complex cookie forwarding
- Direct calls with `credentials: 'include'` allow browser to handle cross-origin cookies automatically
- Simpler cookie security model (backend owns session cookies)

**Conclusion**: The Next.js API route at `/api/auth/signin/route.ts` is **NOT USED** in the actual signin flow. It may be:
1. Legacy code from earlier architecture
2. Planned future implementation
3. Fallback mechanism
4. Unintentional duplicate

## Solutions Analysis

### Solution 1: Fix Next.js Route (if it needs to be used)

**Approach**: Add missing HTTP method handlers

```typescript
// Add OPTIONS for CORS preflight
export async function OPTIONS(request: NextRequest) {
  return new NextResponse(null, {
    status: 204,
    headers: {
      'Allow': 'POST, OPTIONS',
      'Access-Control-Allow-Methods': 'POST, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type',
    },
  });
}

// Add GET handler with 405 response
export async function GET(request: NextRequest) {
  return NextResponse.json(
    { error: 'Method Not Allowed. Use POST to sign in.' },
    { status: 405, headers: { 'Allow': 'POST, OPTIONS' } }
  );
}
```

**Impact**: Prevents 405 errors from accidental GET requests or OPTIONS preflight.

### Solution 2: Switch to Next.js Route (architectural change)

**Approach**: Update AuthProvider to use Next.js API route instead of direct backend calls

**Changes Required**:
1. Update `AuthProvider.tsx` login function to call `/api/auth/signin` (Next.js route)
2. Update `route.ts` to properly forward cookies from backend
3. Handle `Set-Cookie` headers from backend response
4. Verify cookie domain and path settings

**Impact**: Centralizes API routing through Next.js, hides backend URL.

**Risk**: Cookie handling complexity may cause session issues.

### Solution 3: Remove Unused Next.js Route (cleanup)

**Approach**: Delete `/api/auth/signin/route.ts` since it's not used

**Impact**: Removes confusion, clarifies architecture.

**Risk**: May be needed for future features or deployment scenarios.

### Solution 4: Document Current Architecture (minimal change)

**Approach**:
1. Add comment in `route.ts` explaining it's unused or for future use
2. Document actual authentication flow in README
3. Fix any accidental GET requests that might trigger 405

**Impact**: No code changes, just documentation.

## Recommended Solution

**Primary Recommendation**: **Solution 1 + Solution 4**

1. **Fix the Next.js route** by adding OPTIONS and GET handlers to prevent 405 errors
2. **Document the architecture** to clarify that AuthProvider uses direct backend calls
3. **Keep both implementations** for flexibility

**Rationale**:
- Minimal code changes
- Prevents 405 errors regardless of how endpoint is accessed
- Maintains current working authentication flow
- Provides future flexibility to switch architectures if needed
- Clarifies intent for future developers

**Alternative Consideration**: If the 405 error is NOT actually affecting users (since AuthProvider bypasses the route), then **Solution 4 only** (documentation) may be sufficient. The actual issue might be:
- Development testing hitting the wrong URL
- Browser navigation attempting GET request
- Cached Next.js dev server state

## Testing Strategy

### Verification Tests

1. **Test OPTIONS Request** (CORS preflight):
   ```bash
   curl -X OPTIONS http://localhost:3000/api/auth/signin -v
   ```
   Expected: 204 No Content with Allow header

2. **Test GET Request** (accidental navigation):
   ```bash
   curl -X GET http://localhost:3000/api/auth/signin -v
   ```
   Expected: 405 Method Not Allowed with helpful error message

3. **Test POST Request** (actual signin):
   ```bash
   curl -X POST http://localhost:3000/api/auth/signin \
     -H "Content-Type: application/json" \
     -d '{"email":"test@example.com","password":"password"}' \
     -v
   ```
   Expected: Valid JSON response (200 or 401)

4. **Test Frontend Signin Flow**:
   - Fill signin form
   - Submit credentials
   - Verify no 405 errors in browser DevTools
   - Confirm successful authentication

### Integration Tests

1. Verify AuthProvider login function uses correct endpoint (backend direct)
2. Confirm cookies are set correctly after signin
3. Test session persistence across page navigation
4. Verify dashboard redirect after successful signin

## Follow-up Questions

**Q1**: Is the Next.js API route intended to be used, or is it legacy code?
- **Answer**: Based on architecture, appears to be legacy or future preparation

**Q2**: What is causing the reported 405 error if AuthProvider bypasses the route?
- **Answer**: Likely accidental GET requests or testing scenarios, not actual signin flow

**Q3**: Should we switch to using Next.js route for security benefits?
- **Answer**: Only if cookie forwarding complexity can be solved reliably

## References

- Next.js App Router API Routes: https://nextjs.org/docs/app/building-your-application/routing/route-handlers
- HTTP 405 Method Not Allowed: https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/405
- CORS Preflight: https://developer.mozilla.org/en-US/docs/Glossary/Preflight_request
- Fetch credentials mode: https://developer.mozilla.org/en-US/docs/Web/API/fetch#credentials
