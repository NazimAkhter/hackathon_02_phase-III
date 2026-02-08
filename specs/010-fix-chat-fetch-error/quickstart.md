# Quickstart: Backend Diagnostic Agent

**Feature**: 010-fix-chat-fetch-error
**Last Updated**: 2026-02-05

## What is the Diagnostic Agent?

An AI-powered CLI tool that automatically diagnoses backend API issues, CORS misconfigurations, and environment variable problems. Built with OpenAI Agents SDK, it provides actionable recommendations to fix common development issues.

**Use Cases**:
- Debug "Failed to fetch" errors in chat feature
- Validate backend API is running and accessible
- Check CORS configuration for frontend-backend communication
- Inspect environment variables for correct URLs and API keys
- Verify database connectivity and health

---

## Prerequisites

### System Requirements

- **Backend**: Running on `http://localhost:8000`
- **Python**: 3.11 or higher
- **OpenAI API Key**: Required for AI-powered diagnostics (stored in `backend/.env`)

### Environment Setup

1. **Backend `.env` file** (must exist):
   ```bash
   OPENAI_API_KEY=sk-proj-...
   DATABASE_URL=postgresql://...
   BETTER_AUTH_SECRET=your-secret-key
   FRONTEND_URL=http://localhost:3000
   ENVIRONMENT=development
   ```

2. **Frontend `.env.local` file** (must exist):
   ```bash
   NEXT_PUBLIC_API_URL=http://localhost:8000
   ```

---

## Installation

### Step 1: Install Python Dependencies

```bash
cd backend
pip install openai-agents httpx python-dotenv
```

**Package Purposes**:
- `openai-agents`: OpenAI Agents SDK for AI-powered diagnostics
- `httpx`: HTTP client for health checks and endpoint testing
- `python-dotenv`: Load environment variables from `.env` files

### Step 2: Verify Installation

```bash
python -c "import openai_agents, httpx, dotenv; print('✅ Dependencies installed')"
```

Expected output: `✅ Dependencies installed`

---

## Usage

### Run Full Diagnostic

Run all checks (backend health + endpoint validation + environment inspection):

```bash
cd backend
python diagnostic_cli.py
```

**Sample Output**:

```
🔍 Backend Diagnostics Report
Generated: 2026-02-05 14:30:00

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Overall Status: ✅ Healthy
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Backend Health:
  ✅ Reachable: http://localhost:8000 (45ms)
  ✅ Database: Connected (28ms)
  ✅ API: Healthy (12 endpoints registered)
  ✅ Auth Service: Healthy (JWT secret configured)

Endpoint Validation:
  ✅ Path: POST /api/chat/{user_id}/chat
  ✅ CORS: Enabled (allows http://localhost:3000)
  ✅ Authentication: Required (401 without token)

Environment Configuration:
  ✅ NEXT_PUBLIC_API_URL: http://localhost:8000
  ✅ OPENAI_API_KEY: Present
  ✅ DATABASE_URL: Present
  ✅ BETTER_AUTH_SECRET: Present

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
No issues detected. System is healthy.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### Run Specific Checks

**Health Check Only** (backend availability + component status):

```bash
python diagnostic_cli.py --health
```

**Endpoint Validation Only** (chat endpoint + CORS):

```bash
python diagnostic_cli.py --endpoint
```

**Environment Check Only** (env vars validation):

```bash
python diagnostic_cli.py --env
```

### JSON Output

For programmatic consumption (e.g., CI/CD pipelines):

```bash
python diagnostic_cli.py --json
```

Output:
```json
{
  "timestamp": "2026-02-05T14:30:00Z",
  "status": "healthy",
  "backend_health": { ... },
  "endpoint_validation": { ... },
  "environment_check": { ... },
  "recommendations": []
}
```

### Verbose Mode

Show detailed logs and AI agent reasoning:

```bash
python diagnostic_cli.py --verbose
```

---

## Common Issues and Fixes

### Issue 1: "Backend not reachable"

**Symptoms**:
```
❌ Backend Health: Connection refused at http://localhost:8000
```

**Diagnosis**:
- Backend is not running
- Backend is running on wrong port
- Firewall blocking localhost connections

**Fixes**:

1. **Start backend**:
   ```bash
   cd backend
   uvicorn src.main:app --reload
   ```

2. **Verify port**:
   ```bash
   # Check if backend is listening on port 8000
   curl http://localhost:8000/health

   # If backend is on different port, update .env.local:
   echo "NEXT_PUBLIC_API_URL=http://localhost:8001" > frontend/.env.local
   ```

3. **Check firewall**:
   ```bash
   # Windows: Ensure localhost is allowed
   # macOS: Check System Preferences > Security & Privacy > Firewall
   ```

### Issue 2: "Port mismatch"

**Symptoms**:
```
⚠️  Environment Issues:
   - NEXT_PUBLIC_API_URL uses port 8001, but backend runs on 8000
```

**Diagnosis**:
- Frontend configured to call wrong port
- Hardcoded fallback in `useChat.ts` overrides `.env.local`

**Fixes**:

1. **Update `.env.local`**:
   ```bash
   echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > frontend/.env.local
   ```

2. **Remove hardcoded fallback** (if present):
   ```typescript
   // frontend/hooks/useChat.ts line 105
   // ❌ Before:
   const BACKEND_API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001";

   // ✅ After:
   const BACKEND_API_URL = process.env.NEXT_PUBLIC_API_URL;
   if (!BACKEND_API_URL) {
     throw new Error("NEXT_PUBLIC_API_URL is not configured. Please check .env.local");
   }
   ```

3. **Restart frontend dev server**:
   ```bash
   cd frontend
   npm run dev
   ```

### Issue 3: "CORS error"

**Symptoms**:
```
❌ Endpoint Validation: CORS preflight failed
   - Access-Control-Allow-Origin header missing
```

**Diagnosis**:
- Backend CORS not configured for frontend origin
- Frontend origin not in `allowed_origins` list

**Fixes**:

1. **Verify `FRONTEND_URL` in backend `.env`**:
   ```bash
   # backend/.env
   FRONTEND_URL=http://localhost:3000
   ```

2. **Check CORS middleware** (should already be configured):
   ```python
   # backend/src/main.py
   app.add_middleware(
       CORSMiddleware,
       allow_origins=settings.allowed_origins,  # Must include http://localhost:3000
       allow_credentials=True,
       allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
       allow_headers=["*"],
   )
   ```

3. **Restart backend**:
   ```bash
   cd backend
   uvicorn src.main:app --reload
   ```

4. **Clear browser cache** (CORS responses may be cached):
   - Chrome/Edge: Ctrl+Shift+R (Windows/Linux) or Cmd+Shift+R (macOS)
   - Firefox: Ctrl+F5 (Windows/Linux) or Cmd+Shift+R (macOS)

### Issue 4: "Missing OpenAI API key"

**Symptoms**:
```
❌ Diagnostic agent failed: OpenAI API key not found
```

**Diagnosis**:
- `OPENAI_API_KEY` not set in `backend/.env`
- `.env` file not loaded by diagnostic agent

**Fixes**:

1. **Add API key to `.env`**:
   ```bash
   # backend/.env
   OPENAI_API_KEY=sk-proj-your-key-here
   ```

2. **Verify `.env` file location**:
   ```bash
   # Must be in backend directory, not project root
   ls backend/.env
   ```

3. **Test API key**:
   ```bash
   python -c "import os; from dotenv import load_dotenv; load_dotenv('backend/.env'); print(os.getenv('OPENAI_API_KEY')[:10])"
   ```

   Expected output: `sk-proj-XX` (first 10 characters)

### Issue 5: "Database disconnected"

**Symptoms**:
```
❌ Database: Disconnected
   - Error: Connection refused to Neon PostgreSQL
```

**Diagnosis**:
- `DATABASE_URL` incorrect or expired
- Neon database not running or deleted
- Network issue connecting to Neon

**Fixes**:

1. **Verify `DATABASE_URL` in `.env`**:
   ```bash
   # backend/.env
   DATABASE_URL=postgresql://user:pass@ep-xxx.neon.tech/dbname?sslmode=require
   ```

2. **Test database connection**:
   ```bash
   cd backend
   python -c "from sqlmodel import create_engine; engine = create_engine(open('.env').read().split('DATABASE_URL=')[1].split('\n')[0]); print('✅ Connected')"
   ```

3. **Check Neon dashboard**:
   - Visit https://console.neon.tech
   - Verify database is running
   - Regenerate connection string if needed

---

## Advanced Usage

### Custom Backend URL

Test a different backend URL (e.g., staging):

```bash
python diagnostic_cli.py --backend-url https://api.staging.example.com
```

### Save Report to File

Save diagnostic report for later review:

```bash
python diagnostic_cli.py --json > diagnostic_report.json
```

### CI/CD Integration

Use in GitHub Actions or similar:

```yaml
- name: Run Backend Diagnostics
  run: |
    cd backend
    python diagnostic_cli.py --json | tee diagnostic.json
    if [ $(jq -r '.status' diagnostic.json) != "healthy" ]; then
      echo "❌ Backend unhealthy"
      exit 1
    fi
```

### Exit Codes

The diagnostic agent returns specific exit codes for automation:

- `0`: All healthy
- `1`: Degraded (some issues but system functional)
- `2`: Unhealthy (critical failures)
- `3`: Diagnostic agent error (OpenAI API failure, etc.)

Example:
```bash
python diagnostic_cli.py
if [ $? -eq 0 ]; then
  echo "✅ All systems healthy"
else
  echo "⚠️  Issues detected. Review output above."
fi
```

---

## Troubleshooting the Diagnostic Agent

### "ImportError: No module named 'openai_agents'"

**Fix**:
```bash
pip install openai-agents
```

### "OpenAI API rate limit exceeded"

**Fix**:
- Wait 60 seconds and retry
- Or use `--no-ai` flag to run basic checks without AI reasoning:
  ```bash
  python diagnostic_cli.py --no-ai
  ```

### "Permission denied: .env"

**Fix**:
```bash
# Ensure .env file has read permissions
chmod 644 backend/.env
```

### "Agent hangs or takes > 60 seconds"

**Possible Causes**:
- Network latency to OpenAI API
- Backend extremely slow (> 30s response time)
- OpenAI API outage

**Fix**:
```bash
# Set shorter timeout
python diagnostic_cli.py --timeout 15  # 15 second timeout
```

---

## Next Steps

After running diagnostics:

1. **All Healthy**: Test chat feature in browser at `http://localhost:3000`
2. **Issues Found**: Follow recommendations in diagnostic report
3. **Still Broken**: Run with `--verbose` flag and share output with team

**Additional Resources**:
- Backend API docs: `http://localhost:8000/docs`
- Health endpoint: `http://localhost:8000/health`
- Feature spec: `specs/010-fix-chat-fetch-error/spec.md`
- Architecture plan: `specs/010-fix-chat-fetch-error/plan.md`

---

**Document Version**: 1.0
**Last Updated**: 2026-02-05
