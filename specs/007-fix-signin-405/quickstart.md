# Quickstart: Testing the Signin Endpoint Fix

**Feature**: 007-fix-signin-405
**Purpose**: Verify the signin endpoint properly handles all HTTP methods and returns consistent JSON responses

## Prerequisites

- Next.js development server running on `http://localhost:3000`
- FastAPI backend running on `http://localhost:8000` or `http://localhost:8001`
- Valid test user account created (via signup)
- Terminal access for curl commands
- Browser DevTools for frontend testing

## Environment Setup

1. **Verify environment variables**:
   ```bash
   # Check frontend/.env.local or frontend/.env
   cat frontend/.env.local | grep NEXT_PUBLIC_API_URL
   ```
   Expected: `NEXT_PUBLIC_API_URL=http://localhost:8000` (or 8001)

2. **Start development servers**:
   ```bash
   # Terminal 1: Start FastAPI backend
   cd backend
   uvicorn src.main:app --reload --port 8000

   # Terminal 2: Start Next.js frontend
   cd frontend
   npm run dev
   ```

## Manual Testing Scenarios

### Test 1: POST Request (Happy Path)

**Purpose**: Verify signin works with valid credentials

```bash
curl -X POST http://localhost:3000/api/auth/signin \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}' \
  -v
```

**Expected Result**:
```json
HTTP/1.1 200 OK
Set-Cookie: better-auth.session.token=eyJ...; Path=/; Max-Age=604800; SameSite=Lax
Content-Type: application/json

{
  "message": "Signed in successfully",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "test@example.com",
    "name": "Test User"
  }
}
```

**Validation Checklist**:
- ✅ Status code is 200
- ✅ Response is valid JSON (no HTML)
- ✅ `Set-Cookie` header present with `better-auth.session.token`
- ✅ User object contains id and email
- ✅ No error messages in response

### Test 2: POST Request (Invalid Credentials)

**Purpose**: Verify error handling for wrong password

```bash
curl -X POST http://localhost:3000/api/auth/signin \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"wrongpassword"}' \
  -v
```

**Expected Result**:
```json
HTTP/1.1 401 Unauthorized
Content-Type: application/json

{
  "error": "Invalid email or password"
}
```

**Validation Checklist**:
- ✅ Status code is 401
- ✅ Response is valid JSON
- ✅ Error message is user-friendly
- ✅ No sensitive information leaked (no "user not found" vs "wrong password")

### Test 3: GET Request (Should Return 405)

**Purpose**: Verify GET requests are properly rejected

```bash
curl -X GET http://localhost:3000/api/auth/signin -v
```

**Expected Result**:
```json
HTTP/1.1 405 Method Not Allowed
Allow: POST, OPTIONS
Content-Type: application/json

{
  "error": "Method Not Allowed. Use POST to sign in."
}
```

**Validation Checklist**:
- ✅ Status code is 405
- ✅ `Allow` header lists supported methods
- ✅ Response is valid JSON (not HTML error page)
- ✅ Error message is helpful

### Test 4: OPTIONS Request (CORS Preflight)

**Purpose**: Verify CORS preflight requests are handled

```bash
curl -X OPTIONS http://localhost:3000/api/auth/signin \
  -H "Access-Control-Request-Method: POST" \
  -H "Access-Control-Request-Headers: Content-Type" \
  -v
```

**Expected Result**:
```
HTTP/1.1 204 No Content
Allow: POST, OPTIONS
Access-Control-Allow-Methods: POST, OPTIONS
Access-Control-Allow-Headers: Content-Type
```

**Validation Checklist**:
- ✅ Status code is 204
- ✅ `Allow` header present
- ✅ CORS headers included
- ✅ No response body

### Test 5: Malformed JSON Request

**Purpose**: Verify graceful handling of invalid JSON

```bash
curl -X POST http://localhost:3000/api/auth/signin \
  -H "Content-Type: application/json" \
  -d 'invalid json {{{' \
  -v
```

**Expected Result**:
```json
HTTP/1.1 500 Internal Server Error
Content-Type: application/json

{
  "error": "An error occurred during signin. Please try again."
}
```

**Validation Checklist**:
- ✅ Status code is 500
- ✅ Response is valid JSON
- ✅ Error message is user-friendly (no technical details)
- ✅ No stack traces exposed

### Test 6: Missing Required Fields

**Purpose**: Verify validation of required fields

```bash
curl -X POST http://localhost:3000/api/auth/signin \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com"}' \
  -v
```

**Expected Result**:
```json
HTTP/1.1 400 Bad Request (or 500)
Content-Type: application/json

{
  "error": "An error occurred during signin. Please try again."
}
```

**Validation Checklist**:
- ✅ Status code is 4xx or 500
- ✅ Response is valid JSON
- ✅ Error message is clear

## Frontend Integration Testing

### Test 7: Signin Form Submission

**Steps**:
1. Open browser to `http://localhost:3000/signin`
2. Open DevTools (F12) → Network tab
3. Enter valid credentials:
   - Email: `test@example.com`
   - Password: `password123`
4. Click "Sign in" button
5. Observe network requests

**Expected Behavior**:
- ✅ POST request sent to backend (direct call, NOT Next.js route)
- ✅ Request URL: `http://localhost:8000/api/auth/signin` (not `/api/auth/signin`)
- ✅ Response is JSON with user data
- ✅ Cookie `better-auth.session.token` set in browser
- ✅ Redirect to `/dashboard` occurs
- ✅ No 405 errors in console
- ✅ No "Unexpected token `<`" errors

**Validation Checklist**:
- ✅ Network tab shows successful POST request to backend
- ✅ Application tab shows cookie stored
- ✅ Dashboard page loads
- ✅ No errors in Console tab

### Test 8: Invalid Credentials via Form

**Steps**:
1. Enter invalid credentials
2. Submit form
3. Observe error display

**Expected Behavior**:
- ✅ Error message displayed in UI
- ✅ No page redirect
- ✅ Form fields remain filled (email preserved)
- ✅ User can retry without refresh

## Backend Integration Testing

### Test 9: Verify Backend Connectivity

**Purpose**: Confirm FastAPI backend is accessible and functional

```bash
# Direct backend test (bypassing Next.js)
curl -X POST http://localhost:8000/api/auth/signin \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}' \
  -v
```

**Expected Result**:
```json
HTTP/1.1 200 OK
Set-Cookie: better-auth.session.token=...
Content-Type: application/json

{
  "token": "eyJhbGc...",
  "user": { ... }
}
```

**Validation Checklist**:
- ✅ Backend returns token field
- ✅ Backend returns user object
- ✅ Backend sets cookie

### Test 10: Environment Variable Validation

**Purpose**: Confirm Next.js route uses correct backend URL

```bash
# Check environment variables match
echo "Next.js route default: http://localhost:8001"
echo "AuthProvider default: http://localhost:8000"
echo "Actual NEXT_PUBLIC_API_URL: $(grep NEXT_PUBLIC_API_URL frontend/.env.local | cut -d= -f2)"
```

**Expected Result**:
- ✅ Environment variable is explicitly set
- ✅ All components use same backend URL
- ✅ No port conflicts (8000 vs 8001)

## Automated Test Script

Create `test_complete.sh` in project root:

```bash
#!/bin/bash
set -e

echo "🧪 Testing Signin Endpoint - All Scenarios"
echo "=========================================="

BASE_URL="http://localhost:3000"
SIGNIN_URL="${BASE_URL}/api/auth/signin"

echo ""
echo "✅ Test 1: POST with valid credentials"
curl -s -X POST "${SIGNIN_URL}" \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}' \
  | jq '.'

echo ""
echo "✅ Test 2: POST with invalid credentials"
curl -s -X POST "${SIGNIN_URL}" \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"wrong"}' \
  | jq '.'

echo ""
echo "✅ Test 3: GET request (should return 405)"
curl -s -X GET "${SIGNIN_URL}" | jq '.'

echo ""
echo "✅ Test 4: OPTIONS request (CORS preflight)"
curl -s -X OPTIONS "${SIGNIN_URL}" -I | grep -E "HTTP|Allow"

echo ""
echo "✅ Test 5: Malformed JSON"
curl -s -X POST "${SIGNIN_URL}" \
  -H "Content-Type: application/json" \
  -d 'invalid{{{json' \
  | jq '.' || echo "Response not JSON (expected)"

echo ""
echo "=========================================="
echo "✅ All tests completed"
```

**Usage**:
```bash
chmod +x test_complete.sh
./test_complete.sh
```

## Success Criteria

All tests must pass:

- [x] POST with valid credentials returns 200 + JSON + cookie
- [x] POST with invalid credentials returns 401 + JSON error
- [x] GET request returns 405 + JSON error (not HTML)
- [x] OPTIONS request returns 204 + CORS headers
- [x] Malformed JSON returns 500 + JSON error (not crash)
- [x] Missing fields handled gracefully
- [x] Frontend signin form works end-to-end
- [x] No "Unexpected token `<`" errors
- [x] No 405 errors during normal signin flow
- [x] Cookies set correctly
- [x] Dashboard redirect works

## Troubleshooting

### Issue: 405 Error on POST Request

**Symptoms**: POST request returns 405

**Possible Causes**:
1. Next.js dev server cache corruption
2. Route file not properly exported
3. Build artifacts stale

**Solution**:
```bash
cd frontend
rm -rf .next
npm run dev
```

### Issue: "Unexpected token `<`" Error

**Symptoms**: Frontend shows JSON parsing error

**Possible Causes**:
1. Backend returns HTML error page instead of JSON
2. Next.js returns error page HTML
3. CORS issues causing error responses

**Solution**:
1. Check backend logs for errors
2. Verify `Content-Type: application/json` in responses
3. Add try-catch around JSON parsing

### Issue: Cookies Not Set

**Symptoms**: Authentication works but cookies missing

**Possible Causes**:
1. Domain mismatch (localhost vs 127.0.0.1)
2. Secure flag in development
3. SameSite attribute too restrictive

**Solution**:
1. Use consistent hostname (always `localhost`)
2. Verify `secure: false` in development
3. Check `SameSite: lax` setting

### Issue: Backend Not Responding

**Symptoms**: Network timeout or connection refused

**Possible Causes**:
1. Backend not running
2. Wrong port number
3. Firewall blocking requests

**Solution**:
```bash
# Check backend is running
curl http://localhost:8000/health || echo "Backend not accessible"

# Verify port in environment
echo $NEXT_PUBLIC_API_URL

# Check process
lsof -i :8000
```

## Next Steps

After all tests pass:
1. Run `/sp.tasks` to generate implementation tasks
2. Implement fixes identified in research.md
3. Re-run all tests to verify fixes
4. Document any architectural decisions with `/sp.adr`
5. Create PR with test results
