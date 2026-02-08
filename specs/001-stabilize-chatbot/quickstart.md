# Quickstart Guide: AI Chatbot Debugging & Testing

**Feature**: 001-stabilize-chatbot
**Date**: 2026-02-06
**Purpose**: Guide for local development, debugging, and testing the AI chatbot system

## Prerequisites

**Required Software:**
- Node.js 18+ (for frontend)
- Python 3.11+ (for backend)
- PostgreSQL client (for database access)
- Git (for version control)

**Required Accounts:**
- Neon PostgreSQL database (or local PostgreSQL)
- OpenAI API account with API key

## Local Development Setup

### 1. Backend Setup

**Navigate to backend directory:**
```bash
cd backend
```

**Create virtual environment:**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

**Install dependencies:**
```bash
pip install -r requirements.txt
```

**Create .env file:**
```bash
# Copy example file
cp .env.example .env

# Edit .env with your values
# Required variables:
# - BETTER_AUTH_SECRET (generate with: openssl rand -hex 32)
# - DATABASE_URL (Neon PostgreSQL connection string)
# - OPENAI_API_KEY (from OpenAI dashboard)
```

**Example .env:**
```bash
BETTER_AUTH_SECRET=your-64-character-hex-secret-here
DATABASE_URL=postgresql://user:password@ep-example-123456.us-east-2.aws.neon.tech/neondb
OPENAI_API_KEY=sk-proj-...
ENVIRONMENT=development
FRONTEND_URL=http://localhost:3000
```

**Run database migrations:**
```bash
alembic upgrade head
```

**Start backend server:**
```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

**Verify backend is running:**
```bash
curl http://localhost:8000/
# Expected: {"status":"ok","environment":"development",...}
```

### 2. Frontend Setup

**Navigate to frontend directory:**
```bash
cd frontend
```

**Install dependencies:**
```bash
npm install
```

**Create .env.local file:**
```bash
# Create file
touch .env.local

# Add backend URL
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
```

**Start frontend dev server:**
```bash
npm run dev
```

**Verify frontend is running:**
- Open browser: http://localhost:3000
- Should see signup/signin page

## Manual Testing Checklist

### Health Checks

- [ ] **Backend health check**
  ```bash
  curl http://localhost:8000/
  ```
  Expected: `{"status":"ok",...}`

- [ ] **Frontend loads**
  - Open: http://localhost:3000
  - Should see UI without errors

- [ ] **Database connection**
  ```bash
  # From backend directory
  python -c "from src.database import engine; engine.connect(); print('Connected')"
  ```
  Expected: `Connected`

### Authentication Flow

- [ ] **User signup**
  1. Navigate to http://localhost:3000/signup
  2. Enter email and password
  3. Click "Sign Up"
  4. Should redirect to chat interface

- [ ] **User signin**
  1. Navigate to http://localhost:3000/signin
  2. Enter credentials
  3. Click "Sign In"
  4. Should redirect to chat interface

- [ ] **JWT token stored**
  - Open browser DevTools → Application → Cookies
  - Should see `better-auth.session.token` cookie

### Chat Functionality

- [ ] **Chat interface renders**
  - After signin, should see chat interface
  - Input box at bottom
  - Empty state message: "Start a conversation"

- [ ] **Send message**
  1. Type message: "Hello"
  2. Press Enter or click Send
  3. Message should appear in chat
  4. AI response should appear within 5 seconds

- [ ] **AI response received**
  - AI message should have different styling (left-aligned)
  - Should contain relevant response

- [ ] **Conversation persists**
  1. Send multiple messages
  2. Refresh page (F5)
  3. Conversation history should still be visible

### Task Management (MCP Tools)

- [ ] **Add task**
  - Message: "Add task to buy groceries"
  - Should see: "✅ I've added 'buy groceries' to your tasks"
  - Tool call badge should appear

- [ ] **List tasks**
  - Message: "Show me my tasks"
  - Should see list of tasks

- [ ] **Complete task**
  - Message: "Mark groceries task as done"
  - Should see confirmation

- [ ] **Update task**
  - Message: "Change groceries deadline to tomorrow"
  - Should see confirmation

- [ ] **Delete task**
  - Message: "Delete the groceries task"
  - Should see confirmation

### Error Handling

- [ ] **Empty message**
  - Try to send empty message
  - Should see validation error

- [ ] **Backend offline**
  1. Stop backend server
  2. Try to send message
  3. Should see: "Cannot connect to backend at http://localhost:8000"

- [ ] **Invalid token**
  1. Delete `better-auth.session.token` cookie
  2. Try to send message
  3. Should see: "Authentication failed. Please log in again."

- [ ] **Network error**
  - Disconnect internet
  - Try to send message
  - Should see user-friendly error message

## Debugging Tools

### Browser DevTools

**Network Tab:**
- Monitor API requests to backend
- Check request/response headers
- Verify status codes (200, 401, 403, 500)
- Inspect request payload and response body

**Console Tab:**
- Check for JavaScript errors
- View frontend logs (useChat hook logs backend URL)

**Application Tab:**
- Inspect cookies (JWT token)
- Check localStorage (if used)

### Backend Logs

**Uvicorn Console Output:**
```
INFO:     127.0.0.1:54321 - "POST /api/chat/user-123/chat HTTP/1.1" 200 OK
```

**Enable SQLAlchemy Query Logging:**
```python
# In backend/src/database.py
engine = create_engine(
    settings.DATABASE_URL,
    echo=True  # Enable SQL query logging
)
```

**Add Custom Logging:**
```python
import logging
logger = logging.getLogger(__name__)

# In chat endpoint
logger.info(f"Chat request: user_id={user_id}, message_length={len(request.message)}")
logger.error(f"Error processing message: {e}", exc_info=True)
```

### Database Inspection

**Connect to Neon PostgreSQL:**
```bash
psql "postgresql://user:password@host/database"
```

**Verify enum exists:**
```sql
SELECT enumlabel FROM pg_enum WHERE enumtypid = 'message_role'::regtype;
-- Expected: user, assistant, system
```

**Check recent messages:**
```sql
SELECT id, conversation_id, role, LEFT(content, 50) as content_preview, created_at
FROM messages
ORDER BY created_at DESC
LIMIT 10;
```

**Check conversations:**
```sql
SELECT id, user_id, title, created_at
FROM conversations
ORDER BY created_at DESC
LIMIT 10;
```

**Count messages by role:**
```sql
SELECT role, COUNT(*) as count
FROM messages
GROUP BY role;
```

### OpenAI API Logs

**Add logging to agent:**
```python
# In backend/src/agents/agent.py
import logging
logger = logging.getLogger(__name__)

# Before API call
logger.info(f"Calling OpenAI API: model={self.model}, messages={len(messages)}")

# After API call
logger.info(f"OpenAI response: choices={len(response.choices)}, tool_calls={len(assistant_message.tool_calls or [])}")
```

**Monitor retry attempts:**
```python
# Retry logic automatically logs warnings before each retry
# Look for logs like:
# WARNING - Retrying in 1.0 seconds...
# WARNING - Retrying in 2.0 seconds...
```

### Error Categorization

**Check error categories in logs:**
```bash
# Backend logs now include error categories for faster diagnosis
# Look for patterns like:

# [AI_AUTH] AI authentication error: ...
# [AI_RATE_LIMIT] AI rate limit error: ...
# [AI_VALIDATION] AI validation error: ...
# [DATABASE] Unexpected error: ...
# [NETWORK] Unexpected error: ...
```

**Filter logs by category:**
```bash
# View only AI-related errors
tail -f backend.log | grep "\[AI_"

# View only database errors
tail -f backend.log | grep "\[DATABASE\]"
```

### Integration Testing

**Run automated test suites:**
```bash
# Full test suite
pytest backend/tests/ -v

# Specific test files
pytest backend/tests/test_integration.py -v
pytest backend/tests/test_chat_endpoint.py -v
pytest backend/tests/test_database_validation.py -v

# Run with coverage
pytest backend/tests/ --cov=backend/src --cov-report=html
```

**Test specific scenarios:**
```bash
# Test complete user flow
pytest backend/tests/test_integration.py::test_complete_user_flow -v -s

# Test error handling
pytest backend/tests/test_chat_endpoint.py::test_chat_missing_token_returns_401 -v -s

# Test database enum
pytest backend/tests/test_database_validation.py::test_message_role_enum_exists_in_database -v -s
```

### Load Testing

**Run load tests with Locust:**
```bash
# Install locust
pip install locust

# Run with web UI
locust -f backend/locustfile.py --host http://localhost:8000
# Then open http://localhost:8089

# Run headless (no UI)
locust -f backend/locustfile.py \
  --host http://localhost:8000 \
  --users 10 \
  --spawn-rate 2 \
  --run-time 5m \
  --headless

# Check results for:
# - Error rate < 5%
# - 95th percentile response time < 10s
# - No crashes or connection errors
```

### Database Inspection
# In backend/src/agents/agent.py
import logging
logger = logging.getLogger(__name__)

# Before API call
logger.info(f"Calling OpenAI API: model={self.model}, messages={len(messages)}")

# After API call
logger.info(f"OpenAI response: choices={len(response.choices)}, tool_calls={len(assistant_message.tool_calls or [])}")
```

## Common Issues & Solutions

### Issue: "Failed to fetch"

**Symptoms:**
- Frontend shows "Failed to fetch" error
- Network tab shows failed request

**Possible Causes:**
1. Backend not running
2. Incorrect NEXT_PUBLIC_API_URL
3. CORS misconfiguration
4. Firewall blocking connection

**Solutions:**
```bash
# 1. Verify backend is running
curl http://localhost:8000/

# 2. Check frontend .env.local
cat frontend/.env.local
# Should contain: NEXT_PUBLIC_API_URL=http://localhost:8000

# 3. Check CORS settings in backend/src/main.py
# Should allow http://localhost:3000

# 4. Try different port
# Backend: uvicorn src.main:app --port 8001
# Frontend: Update NEXT_PUBLIC_API_URL=http://localhost:8001
```

### Issue: 401 Unauthorized

**Symptoms:**
- Chat request returns 401
- Error: "Missing authentication token"

**Possible Causes:**
1. JWT token not in cookie
2. Token expired
3. BETTER_AUTH_SECRET mismatch

**Solutions:**
```bash
# 1. Check cookie exists
# Browser DevTools → Application → Cookies → better-auth.session.token

# 2. Sign in again to get fresh token

# 3. Verify BETTER_AUTH_SECRET matches between frontend and backend
# Frontend: Check Better Auth configuration
# Backend: Check .env file
```

### Issue: 403 Forbidden

**Symptoms:**
- Chat request returns 403
- Error: "User ID mismatch"

**Possible Causes:**
1. user_id in URL doesn't match JWT token
2. JWT token contains wrong user_id

**Solutions:**
```bash
# 1. Add logging to see user_id values
# In backend/src/api/chat.py:
logger.info(f"URL user_id={user_id}, JWT user_id={current_user}")

# 2. Decode JWT token to verify user_id
# Use jwt.io to decode token and check userId field

# 3. Sign out and sign in again
```

### Issue: 500 Internal Server Error

**Symptoms:**
- Chat request returns 500
- Backend logs show exception

**Possible Causes:**
1. Database connection failed
2. OpenAI API error
3. Enum serialization error
4. Missing environment variable

**Solutions:**
```bash
# 1. Check backend logs for stack trace
# Look for specific error message

# 2. Verify database connection
python -c "from src.database import engine; engine.connect()"

# 3. Verify OpenAI API key
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"

# 4. Check all environment variables are set
python -c "from src.config import settings; print(settings.OPENAI_API_KEY[:10])"
```

### Issue: Database enum error

**Symptoms:**
- Error: "invalid input value for enum message_role"
- 500 error when inserting message

**Possible Causes:**
1. Enum doesn't exist in database
2. Migration not applied
3. Wrong database connection

**Solutions:**
```sql
-- 1. Verify enum exists
SELECT enumlabel FROM pg_enum WHERE enumtypid = 'message_role'::regtype;

-- 2. If enum missing, run migration
-- From backend directory:
alembic upgrade head

-- 3. Verify database URL
-- Check .env file DATABASE_URL
```

### Issue: AI not responding

**Symptoms:**
- Message sent successfully
- No AI response appears
- Request hangs or times out

**Possible Causes:**
1. OpenAI API key invalid
2. OpenAI API rate limit
3. Network timeout
4. Agent error not handled

**Solutions:**
```bash
# 1. Test OpenAI API key
curl https://api.openai.com/v1/chat/completions \
  -H "Authorization: Bearer $OPENAI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"gpt-3.5-turbo","messages":[{"role":"user","content":"Hello"}]}'

# 2. Check OpenAI dashboard for rate limits
# https://platform.openai.com/account/rate-limits

# 3. Add timeout to OpenAI client
# In backend/src/agents/agent.py:
self.client = OpenAI(api_key=api_key, timeout=30.0)

# 4. Add error handling to agent (see research.md R004)
```

## Integration Testing

### End-to-End Test Script

**Create test script** (backend/test_integration.py):
```python
import requests
import time

BASE_URL = "http://localhost:8000"

def test_chat_flow():
    # 1. Signup
    signup_response = requests.post(
        f"{BASE_URL}/api/auth/signup",
        json={"email": "test@example.com", "password": "password123"}
    )
    assert signup_response.status_code == 200
    token = signup_response.json()["token"]
    user_id = signup_response.json()["user"]["id"]

    # 2. Send chat message
    chat_response = requests.post(
        f"{BASE_URL}/api/chat/{user_id}/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={"message": "Hello"}
    )
    assert chat_response.status_code == 200
    data = chat_response.json()
    assert "response" in data
    assert "conversation_id" in data
    conversation_id = data["conversation_id"]

    # 3. Continue conversation
    chat_response2 = requests.post(
        f"{BASE_URL}/api/chat/{user_id}/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "message": "Add task to test integration",
            "conversation_id": conversation_id
        }
    )
    assert chat_response2.status_code == 200
    data2 = chat_response2.json()
    assert len(data2["tool_calls"]) > 0
    assert data2["tool_calls"][0]["tool"] == "add_task"

    print("✅ Integration test passed!")

if __name__ == "__main__":
    test_chat_flow()
```

**Run test:**
```bash
cd backend
python test_integration.py
```

### Load Testing

**Install locust:**
```bash
pip install locust
```

**Create load test** (backend/locustfile.py):
```python
from locust import HttpUser, task, between

class ChatUser(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        # Signup and get token
        response = self.client.post("/api/auth/signup", json={
            "email": f"user{self.user_id}@example.com",
            "password": "password123"
        })
        self.token = response.json()["token"]
        self.user_id = response.json()["user"]["id"]

    @task
    def send_message(self):
        self.client.post(
            f"/api/chat/{self.user_id}/chat",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"message": "Hello"}
        )
```

**Run load test:**
```bash
locust -f locustfile.py --host http://localhost:8000
# Open http://localhost:8089 to configure test
```

## Performance Monitoring

### Response Time Tracking

**Add timing middleware** (backend/src/main.py):
```python
import time
from fastapi import Request

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    print(f"{request.method} {request.url.path} - {process_time:.3f}s")
    return response
```

### Database Query Performance

**Enable query timing:**
```python
# In backend/src/database.py
import logging
logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)
```

**Analyze slow queries:**
```sql
-- In PostgreSQL
SELECT query, mean_exec_time, calls
FROM pg_stat_statements
WHERE mean_exec_time > 100  -- queries taking >100ms
ORDER BY mean_exec_time DESC
LIMIT 10;
```

## Next Steps

After completing manual testing:

1. **Fix identified issues** (see research.md for priority list)
2. **Run `/sp.tasks`** to generate implementation task breakdown
3. **Implement fixes** in priority order (P0 → P1 → P2)
4. **Re-test** using this checklist
5. **Document findings** in implementation notes
6. **Prepare demo** for hackathon presentation

## Support

**Documentation:**
- Specification: specs/001-stabilize-chatbot/spec.md
- Implementation Plan: specs/001-stabilize-chatbot/plan.md
- Research Findings: specs/001-stabilize-chatbot/research.md
- Data Model: specs/001-stabilize-chatbot/data-model.md
- API Contract: specs/001-stabilize-chatbot/contracts/chat-api.yaml

**Logs:**
- Backend: uvicorn console output
- Frontend: Browser DevTools console
- Database: PostgreSQL logs (if enabled)

**Need Help?**
- Check "Common Issues & Solutions" section above
- Review research.md for known issues and fixes
- Add logging to identify specific failure point
- Test each layer independently (frontend → backend → database → AI)
