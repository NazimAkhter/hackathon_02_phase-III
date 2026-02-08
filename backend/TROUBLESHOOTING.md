# AI Chatbot System - Troubleshooting Guide

**Feature**: 001-stabilize-chatbot
**Last Updated**: 2026-02-06

This guide provides solutions to common issues encountered when running the AI chatbot system.

---

## Table of Contents

1. [Backend Issues](#backend-issues)
2. [Frontend Issues](#frontend-issues)
3. [Database Issues](#database-issues)
4. [Authentication Issues](#authentication-issues)
5. [AI Service Issues](#ai-service-issues)
6. [Performance Issues](#performance-issues)
7. [Deployment Issues](#deployment-issues)

---

## Backend Issues

### Issue: Backend won't start

**Symptoms:**
- `uvicorn` command fails
- Import errors
- Module not found errors

**Solutions:**

```bash
# 1. Verify Python version (requires 3.11+)
python --version

# 2. Activate virtual environment
cd backend
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# 3. Reinstall dependencies
pip install -r requirements.txt

# 4. Check for syntax errors
python -m py_compile src/main.py

# 5. Verify environment variables
python -c "from src.config import settings; print('Config loaded')"
```

### Issue: "BETTER_AUTH_SECRET must be at least 32 characters"

**Symptoms:**
- Backend startup fails with validation error
- Error mentions BETTER_AUTH_SECRET length

**Solutions:**

```bash
# Generate a secure 64-character secret
openssl rand -hex 32

# Add to backend/.env
echo "BETTER_AUTH_SECRET=<generated-secret>" >> backend/.env

# Verify length
python -c "from src.config import settings; print(len(settings.BETTER_AUTH_SECRET))"
```

### Issue: "Failed to connect to database"

**Symptoms:**
- Backend starts but crashes on first request
- Database connection errors in logs
- SQLAlchemy errors

**Solutions:**

```bash
# 1. Verify DATABASE_URL format
# Correct: postgresql://user:password@host:port/database
# Neon: postgresql://user:password@ep-xxx.region.aws.neon.tech/neondb

# 2. Test connection
python -c "from src.database import engine; engine.connect(); print('Connected')"

# 3. Check Neon dashboard
# - Verify database is not suspended
# - Check connection limits
# - Verify IP allowlist (if configured)

# 4. Test with psql
psql "postgresql://user:password@host/database"
```

### Issue: Logging middleware not working

**Symptoms:**
- No request/response logs in console
- Missing `X-Process-Time` header

**Solutions:**

```python
# Verify middleware is registered in src/main.py
@app.middleware("http")
async def log_requests(request: Request, call_next):
    # ... middleware code

# Check log level
import logging
logging.getLogger().setLevel(logging.INFO)

# Test manually
curl -v http://localhost:8000/
# Should see X-Process-Time header
```

---

## Frontend Issues

### Issue: "NEXT_PUBLIC_API_URL is not configured"

**Symptoms:**
- Frontend shows error when sending messages
- Console error about missing API URL

**Solutions:**

```bash
# 1. Create .env.local file
cd frontend
touch .env.local

# 2. Add backend URL
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

# 3. Restart Next.js dev server
npm run dev

# 4. Verify in browser console
# Should see: [useChat] Sending message to backend: http://localhost:8000/...
```

### Issue: "Failed to fetch" error

**Symptoms:**
- Chat messages fail to send
- Network tab shows failed request
- CORS errors in console

**Solutions:**

```bash
# 1. Verify backend is running
curl http://localhost:8000/
# Expected: {"status":"ok",...}

# 2. Check CORS configuration in backend/src/main.py
# Should allow http://localhost:3000

# 3. Verify NEXT_PUBLIC_API_URL
cat frontend/.env.local
# Should be: NEXT_PUBLIC_API_URL=http://localhost:8000

# 4. Check for typos in URL (trailing slash, wrong port)
# Correct: http://localhost:8000
# Wrong: http://localhost:8000/ (trailing slash)
# Wrong: http://localhost:3000 (frontend port)
```

### Issue: Messages not appearing in UI

**Symptoms:**
- Message sent successfully (200 OK)
- No error in console
- Message doesn't appear in chat

**Solutions:**

```javascript
// 1. Check React state updates in useChat.ts
// Verify setConversationState is called

// 2. Check browser console for React errors
// Look for: "Cannot update component while rendering"

// 3. Verify message structure
// Response should have: { response, conversation_id, tool_calls }

// 4. Check ChatInterface component rendering
// Verify messages array is passed correctly
```

---

## Database Issues

### Issue: "invalid input value for enum message_role"

**Symptoms:**
- 500 error when sending messages
- Database error in backend logs
- Enum-related error message

**Solutions:**

```sql
-- 1. Verify enum exists
SELECT enumlabel FROM pg_enum
WHERE enumtypid = 'messagerole'::regtype;
-- Expected: user, assistant, system

-- 2. If enum missing, run migration
cd backend
alembic upgrade head

-- 3. Verify messages table uses enum
\d messages
-- role column should be: messagerole

-- 4. Test enum insertion
INSERT INTO messages (id, conversation_id, role, content, created_at)
VALUES (gen_random_uuid(), '<conversation-id>', 'user', 'test', NOW());
```

### Issue: Foreign key constraint violation

**Symptoms:**
- Error: "violates foreign key constraint"
- Cannot insert message
- References non-existent conversation

**Solutions:**

```sql
-- 1. Verify conversation exists
SELECT id, user_id, title FROM conversations
WHERE id = '<conversation-id>';

-- 2. Check foreign key constraint
SELECT conname, conrelid::regclass, confrelid::regclass
FROM pg_constraint
WHERE conname LIKE '%conversation%';

-- 3. Create conversation first
INSERT INTO conversations (id, user_id, title, created_at, updated_at)
VALUES (gen_random_uuid(), '<user-id>', 'Test', NOW(), NOW());

-- 4. Then insert message
INSERT INTO messages (id, conversation_id, role, content, created_at)
VALUES (gen_random_uuid(), '<conversation-id>', 'user', 'test', NOW());
```

### Issue: Database connection pool exhausted

**Symptoms:**
- "QueuePool limit exceeded" error
- Slow response times
- Timeouts under load

**Solutions:**

```python
# 1. Increase pool size in src/database.py
from sqlalchemy import create_engine

engine = create_engine(
    settings.DATABASE_URL,
    pool_size=20,        # Default: 5
    max_overflow=40,     # Default: 10
    pool_timeout=30,     # Default: 30
    pool_recycle=3600    # Recycle connections after 1 hour
)

# 2. Check for connection leaks
# Ensure all sessions are closed properly
with Session(engine) as session:
    # ... operations
    session.commit()
# Session automatically closed

# 3. Monitor active connections
SELECT count(*) FROM pg_stat_activity
WHERE datname = 'neondb';
```

---

## Authentication Issues

### Issue: 401 Unauthorized on chat requests

**Symptoms:**
- Chat request returns 401
- Error: "Missing authentication token"
- Cookie not found

**Solutions:**

```bash
# 1. Check cookie exists
# Browser DevTools → Application → Cookies
# Look for: better-auth.session.token

# 2. Verify cookie domain
# Cookie should be set for localhost (development)

# 3. Check JWT token validity
# Copy token from cookie, decode at jwt.io
# Verify: userId field exists, exp (expiration) is in future

# 4. Sign in again to get fresh token
# Navigate to /signin, enter credentials

# 5. Check backend JWT validation
# Add logging to src/auth/dependencies.py
logger.debug(f"Token: {token[:20]}...")
```

### Issue: 403 Forbidden - User ID mismatch

**Symptoms:**
- Chat request returns 403
- Error: "User ID mismatch"
- JWT user_id doesn't match URL user_id

**Solutions:**

```python
# 1. Add logging to see both user IDs
# In src/api/chat.py
logger.info(f"URL user_id={user_id}, JWT user_id={current_user}")

# 2. Verify JWT token contains correct userId
# Decode token at jwt.io, check userId field

# 3. Check frontend sends correct user_id
# In useChat.ts, verify:
# fetch(`${BACKEND_API_URL}/api/chat/${user.id}/chat`)

# 4. Sign out and sign in again
# This ensures JWT token matches current user
```

### Issue: JWT token expired

**Symptoms:**
- 401 error after some time
- Token was working, now fails
- Error: "Token expired"

**Solutions:**

```python
# 1. Check token expiration time
# Decode token at jwt.io, check exp field
# exp is Unix timestamp (seconds since 1970)

# 2. Implement token refresh (if needed)
# Better Auth handles this automatically

# 3. Sign in again to get fresh token

# 4. Adjust token expiration (if too short)
# Check Better Auth configuration in frontend
```

---

## AI Service Issues

### Issue: "AI service authentication failed"

**Symptoms:**
- 500 error when sending messages
- Error mentions OpenAI authentication
- Backend logs show AuthenticationError

**Solutions:**

```bash
# 1. Verify OPENAI_API_KEY is set
python -c "from src.config import settings; print(settings.OPENAI_API_KEY[:10])"

# 2. Test API key directly
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"

# 3. Check OpenAI dashboard
# https://platform.openai.com/api-keys
# Verify key is active and not revoked

# 4. Regenerate API key if needed
# Create new key in OpenAI dashboard
# Update backend/.env with new key
# Restart backend server
```

### Issue: "AI service is temporarily busy"

**Symptoms:**
- 500 error with rate limit message
- Error: "temporarily busy due to high demand"
- Backend logs show RateLimitError

**Solutions:**

```bash
# 1. Check OpenAI rate limits
# https://platform.openai.com/account/rate-limits
# Verify: Requests per minute (RPM), Tokens per minute (TPM)

# 2. Wait and retry
# Retry logic automatically handles this (3 attempts with backoff)

# 3. Upgrade OpenAI plan if needed
# Higher tiers have higher rate limits

# 4. Implement request queuing (if persistent)
# Use Celery or similar for background processing
```

### Issue: AI responses are slow (>10 seconds)

**Symptoms:**
- Chat requests take very long
- No error, just slow
- Users experience timeouts

**Solutions:**

```python
# 1. Check OpenAI model
# gpt-3.5-turbo is faster than gpt-4
# In src/config.py:
AGENT_MODEL = "gpt-3.5-turbo"  # Fast
# AGENT_MODEL = "gpt-4"  # Slower but better

# 2. Reduce conversation history
# In src/config.py:
CONVERSATION_HISTORY_LIMIT = 10  # Fewer messages = faster

# 3. Add timeout to OpenAI client
# In src/agents/agent.py:
self.client = OpenAI(api_key=api_key, timeout=30.0)

# 4. Monitor OpenAI API status
# https://status.openai.com/
```

### Issue: AI responses are empty or malformed

**Symptoms:**
- 500 error: "AI service returned an empty response"
- Response validation fails
- No content in AI message

**Solutions:**

```python
# 1. Check OpenAI API response
# Add logging in src/agents/agent.py:
logger.debug(f"OpenAI response: {response}")

# 2. Verify model supports chat completions
# Some models don't support chat format

# 3. Check message format
# Ensure messages array is correct:
# [{"role": "system", "content": "..."}, {"role": "user", "content": "..."}]

# 4. Test with simple message
# Try: "Hello" - should always get response
```

---

## Performance Issues

### Issue: High response times under load

**Symptoms:**
- Slow responses with multiple users
- Response time increases with concurrent requests
- Database connection errors

**Solutions:**

```bash
# 1. Run load test to identify bottleneck
locust -f backend/locustfile.py --users 10 --spawn-rate 2

# 2. Check database connection pool
# Increase pool_size in src/database.py

# 3. Monitor database query performance
# Enable SQLAlchemy logging:
engine = create_engine(DATABASE_URL, echo=True)

# 4. Add caching for conversation history
# Use Redis or in-memory cache

# 5. Optimize database queries
# Add indexes on frequently queried columns:
CREATE INDEX idx_messages_conversation_created
ON messages(conversation_id, created_at);
```

### Issue: Memory leaks

**Symptoms:**
- Backend memory usage grows over time
- Eventually crashes with OOM error
- Slow performance after running for hours

**Solutions:**

```python
# 1. Check for unclosed database sessions
# Always use context manager:
with Session(engine) as session:
    # ... operations

# 2. Monitor memory usage
import psutil
process = psutil.Process()
logger.info(f"Memory: {process.memory_info().rss / 1024 / 1024:.2f} MB")

# 3. Profile memory usage
# Use memory_profiler:
pip install memory-profiler
python -m memory_profiler src/main.py

# 4. Restart backend periodically (temporary fix)
# Use process manager like supervisor or systemd
```

---

## Deployment Issues

### Issue: Environment variables not loaded in production

**Symptoms:**
- Backend works locally, fails in production
- Missing environment variable errors
- Configuration validation fails

**Solutions:**

```bash
# 1. Verify .env file is deployed
# (Or environment variables are set in platform)

# 2. Check file permissions
ls -la backend/.env
# Should be readable by application user

# 3. Use platform-specific env var configuration
# Vercel: Environment Variables in dashboard
# Railway: Variables tab
# Docker: -e flags or env_file in docker-compose.yml

# 4. Test environment loading
python -c "from src.config import settings; print(settings.dict())"
```

### Issue: Database migrations not applied

**Symptoms:**
- Production database missing tables/columns
- Enum errors in production
- Schema mismatch errors

**Solutions:**

```bash
# 1. Run migrations in production
alembic upgrade head

# 2. Verify migration history
alembic current
alembic history

# 3. Check migration files are deployed
ls backend/migrations/versions/

# 4. Create migration if schema changed
alembic revision --autogenerate -m "description"
alembic upgrade head
```

---

## Quick Diagnostic Commands

### Backend Health Check
```bash
curl http://localhost:8000/
# Expected: {"status":"ok","environment":"development",...}
```

### Database Connection Test
```bash
python -c "from backend.src.database import engine; engine.connect(); print('✓ Connected')"
```

### Environment Variables Check
```bash
python -c "from backend.src.config import settings; print('✓ Config loaded')"
```

### OpenAI API Test
```bash
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY" | jq '.data[0].id'
```

### Frontend Build Test
```bash
cd frontend && npm run build
# Should complete without errors
```

---

## Getting Help

If you're still experiencing issues:

1. **Check logs**: Backend console output, browser DevTools console
2. **Enable debug logging**: Set `ENVIRONMENT=development` in backend/.env
3. **Run tests**: `pytest backend/tests/ -v` to identify failing components
4. **Review documentation**:
   - Specification: `specs/001-stabilize-chatbot/spec.md`
   - Quickstart: `specs/001-stabilize-chatbot/quickstart.md`
   - Success Criteria: `specs/001-stabilize-chatbot/SUCCESS_CRITERIA_VERIFICATION.md`
5. **Check GitHub issues**: Search for similar problems
6. **Create detailed bug report**: Include logs, steps to reproduce, environment details

---

**Document Version**: 1.0
**Last Updated**: 2026-02-06
