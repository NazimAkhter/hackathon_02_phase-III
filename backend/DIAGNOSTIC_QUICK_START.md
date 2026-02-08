# Backend Diagnostics - Quick Start Guide

**Purpose**: Diagnose backend and API issues using AI-powered diagnostics

## Prerequisites

1. Python virtual environment activated
2. Dependencies installed (`pip install -r requirements.txt`)
3. Environment variables configured (`.env` file)

## Quick Commands

### 1. Check Environment Configuration

```bash
python diagnostic_cli.py --env
```

**What it checks**:
- `NEXT_PUBLIC_API_URL` format and validity
- Required backend env vars (`OPENAI_API_KEY`, `DATABASE_URL`, `BETTER_AUTH_SECRET`)
- Port matching between frontend and backend

**Use when**:
- Frontend can't connect to backend
- "Connection refused" errors
- Port mismatch suspected

### 2. Check Backend Health

```bash
python diagnostic_cli.py --health
```

**What it checks**:
- Backend reachability (HTTP connection)
- Database connectivity (SELECT 1 query)
- API service status
- Authentication configuration (JWT secret)

**Use when**:
- Backend server won't start
- Database connection errors
- Authentication failures

**Requires**: Backend server running on port 8000

### 3. Full AI-Powered Diagnostics

```bash
python diagnostic_cli.py
```

**What it does**:
- Runs all health checks
- Validates environment configuration
- Uses AI agent to analyze results
- Provides actionable recommendations

**Use when**:
- Debugging complex issues
- Need step-by-step fix instructions
- Unsure what's wrong

**Requires**:
- Backend server running (recommended)
- `OPENAI_API_KEY` configured

### 4. JSON Output (Machine-Readable)

```bash
python diagnostic_cli.py --json
```

**Use when**:
- Integrating with CI/CD pipelines
- Parsing results programmatically
- Saving diagnostics to file

### 5. Verbose Output

```bash
python diagnostic_cli.py --verbose
```

**Use when**:
- Need detailed diagnostic data
- Debugging the diagnostic tool itself
- Reporting issues

## Common Scenarios

### Scenario 1: Frontend Can't Connect to Backend

**Symptom**: Chat interface shows "Failed to send message"

**Steps**:
```bash
# 1. Check environment
python diagnostic_cli.py --env

# 2. If port mismatch detected, fix frontend/.env.local:
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > frontend/.env.local

# 3. Restart frontend dev server
cd frontend && npm run dev
```

### Scenario 2: Backend Server Won't Start

**Symptom**: `uvicorn` command fails or exits immediately

**Steps**:
```bash
# 1. Check environment variables
python diagnostic_cli.py --env

# 2. Fix missing variables in .env
# Add: DATABASE_URL, BETTER_AUTH_SECRET, OPENAI_API_KEY

# 3. Try starting server again
uvicorn src.main:app --reload --port 8000
```

### Scenario 3: Database Connection Errors

**Symptom**: "Database disconnected" or "Connection timeout"

**Steps**:
```bash
# 1. Start backend server
uvicorn src.main:app --reload --port 8000

# 2. In another terminal, check health
python diagnostic_cli.py --health

# 3. If database disconnected:
# - Verify DATABASE_URL in .env
# - Check Neon PostgreSQL connection string
# - Ensure database is accessible
```

### Scenario 4: Authentication Failures

**Symptom**: JWT token errors, "Invalid signature"

**Steps**:
```bash
# 1. Check auth service health
python diagnostic_cli.py --health

# 2. If JWT secret not configured:
# - Verify BETTER_AUTH_SECRET in backend/.env
# - Ensure it matches frontend configuration
# - Secret must be at least 32 characters

# 3. Restart backend server
uvicorn src.main:app --reload --port 8000
```

## Exit Codes

Use exit codes in scripts:

```bash
python diagnostic_cli.py
EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
  echo "System healthy"
elif [ $EXIT_CODE -eq 1 ]; then
  echo "System degraded - check recommendations"
elif [ $EXIT_CODE -eq 2 ]; then
  echo "System unhealthy - critical failure"
else
  echo "Diagnostic error"
fi
```

## CI/CD Integration

### GitHub Actions Example

```yaml
- name: Run Backend Diagnostics
  run: |
    cd backend
    source venv/bin/activate
    python diagnostic_cli.py --health --json > diagnostic_report.json

- name: Upload Diagnostic Report
  uses: actions/upload-artifact@v3
  with:
    name: diagnostic-report
    path: backend/diagnostic_report.json
```

### Pre-Commit Hook Example

```bash
#!/bin/bash
# .git/hooks/pre-commit

cd backend
source venv/bin/activate

# Run environment check
python diagnostic_cli.py --env --json > /tmp/env_check.json

# Parse results
MISSING_VARS=$(jq -r '.missing_vars | length' /tmp/env_check.json)

if [ "$MISSING_VARS" -gt 0 ]; then
  echo "ERROR: Missing required environment variables"
  python diagnostic_cli.py --env
  exit 1
fi

exit 0
```

## API Usage

### Direct Health Check (No CLI)

```python
import httpx

async def check_backend():
    async with httpx.AsyncClient() as client:
        response = await client.get("http://localhost:8000/api/health")
        health_data = response.json()

        if health_data["status"] == "healthy":
            print("✅ Backend healthy")
        else:
            print(f"⚠️  Backend {health_data['status']}")
            print(f"Database: {health_data['database']['status']}")
```

### Programmatic Diagnostics

```python
import asyncio
from src.agents.diagnostic_agent import run_diagnostics

async def main():
    report = await run_diagnostics("http://localhost:8000")

    print(f"Status: {report['status']}")
    print(f"Recommendations: {len(report['recommendations'])}")

    for i, rec in enumerate(report['recommendations'], 1):
        print(f"{i}. {rec}")

asyncio.run(main())
```

## Troubleshooting

### "No module named 'src'"

**Solution**: Activate virtual environment
```bash
source venv/bin/activate
```

### "Connection refused"

**Solution**: Start backend server
```bash
uvicorn src.main:app --reload --port 8000
```

### "OPENAI_API_KEY not set"

**Solution**: Add to `.env` or use basic checks
```bash
# Use basic checks (no AI)
python diagnostic_cli.py --health
python diagnostic_cli.py --env

# Or add API key to .env
echo "OPENAI_API_KEY=sk-your-key-here" >> .env
```

## Help

View all CLI options:
```bash
python diagnostic_cli.py --help
```

Output:
```
usage: diagnostic_cli.py [-h] [--json] [--health] [--env] [--verbose] [--backend-url BACKEND_URL]

Backend Diagnostic Tool - AI-powered diagnostics for backend issues

optional arguments:
  -h, --help            show this help message and exit
  --json                Output results as JSON (machine-readable)
  --health              Run health check only (skip AI agent)
  --env                 Run environment check only (skip AI agent)
  --verbose             Verbose output with detailed information
  --backend-url BACKEND_URL
                        Backend URL to check (default: http://localhost:8000)
```

## Additional Resources

- **Full Documentation**: `DIAGNOSTIC_IMPLEMENTATION.md`
- **Data Model**: `/specs/010-fix-chat-fetch-error/data-model.md`
- **Health Contract**: `/specs/010-fix-chat-fetch-error/contracts/health.yaml`
- **Test Suite**: `test_diagnostic.py`
