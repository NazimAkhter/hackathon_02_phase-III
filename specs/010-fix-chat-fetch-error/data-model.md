# Data Model: Diagnostic Report

**Feature**: 010-fix-chat-fetch-error
**Date**: 2026-02-05
**Purpose**: Define structure for diagnostic agent output

## Overview

The diagnostic agent produces structured reports containing health status, endpoint validation results, environment checks, and actionable recommendations. All entities use JSON-serializable types for easy CLI output and programmatic consumption.

---

## Entities

### DiagnosticReport

Top-level container for all diagnostic results.

**Fields**:
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `timestamp` | string (ISO 8601) | Yes | When diagnostics were performed (e.g., "2026-02-05T14:30:00Z") |
| `status` | enum | Yes | Overall system health: "healthy" \| "degraded" \| "unhealthy" |
| `backend_health` | BackendHealthResult | Yes | Backend availability and component status |
| `endpoint_validation` | EndpointValidationResult | Yes | Chat endpoint validation results |
| `environment_check` | EnvironmentCheckResult | Yes | Environment variable validation |
| `recommendations` | List[string] | Yes | Actionable fix suggestions (empty if all healthy) |

**Example**:
```json
{
  "timestamp": "2026-02-05T14:30:00Z",
  "status": "degraded",
  "backend_health": { ... },
  "endpoint_validation": { ... },
  "environment_check": { ... },
  "recommendations": [
    "Update frontend/.env.local: NEXT_PUBLIC_API_URL=http://localhost:8000",
    "Remove hardcoded fallback in frontend/hooks/useChat.ts line 105"
  ]
}
```

---

### BackendHealthResult

Backend availability and component health status.

**Fields**:
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `is_reachable` | boolean | Yes | Backend responds to HTTP requests |
| `base_url` | string | Yes | Backend base URL tested (e.g., "http://localhost:8000") |
| `response_time_ms` | integer \| null | No | Response time for health check (null if unreachable) |
| `status_code` | integer \| null | No | HTTP status code from /health endpoint (null if unreachable) |
| `database_status` | enum | Yes | "connected" \| "disconnected" \| "unknown" |
| `database_response_time_ms` | integer \| null | No | Database query response time (null if unavailable) |
| `api_status` | enum | Yes | "healthy" \| "unhealthy" |
| `api_endpoints_count` | integer \| null | No | Number of registered API endpoints (null if unavailable) |
| `auth_service_status` | enum | Yes | "healthy" \| "unhealthy" |
| `jwt_secret_configured` | boolean \| null | No | Whether BETTER_AUTH_SECRET is set (null if unavailable) |
| `error_message` | string \| null | No | Error details if backend unreachable |

**Example (Healthy)**:
```json
{
  "is_reachable": true,
  "base_url": "http://localhost:8000",
  "response_time_ms": 45,
  "status_code": 200,
  "database_status": "connected",
  "database_response_time_ms": 28,
  "api_status": "healthy",
  "api_endpoints_count": 12,
  "auth_service_status": "healthy",
  "jwt_secret_configured": true,
  "error_message": null
}
```

**Example (Unreachable)**:
```json
{
  "is_reachable": false,
  "base_url": "http://localhost:8001",
  "response_time_ms": null,
  "status_code": null,
  "database_status": "unknown",
  "database_response_time_ms": null,
  "api_status": "unhealthy",
  "api_endpoints_count": null,
  "auth_service_status": "unhealthy",
  "jwt_secret_configured": null,
  "error_message": "Connection refused: Backend not running on port 8001"
}
```

---

### EndpointValidationResult

Chat endpoint validation results (path, method, CORS, authentication).

**Fields**:
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `endpoint_path` | string | Yes | Full endpoint path tested (e.g., "/api/chat/{user_id}/chat") |
| `exists` | boolean | Yes | Endpoint returns non-404 response |
| `status_code` | integer \| null | No | HTTP status code from test request (null if connection failed) |
| `accepts_post` | boolean | Yes | POST method allowed (not 405 Method Not Allowed) |
| `requires_auth` | boolean | Yes | Returns 401 when Authorization header missing |
| `cors_enabled` | boolean | Yes | CORS preflight (OPTIONS) succeeds |
| `cors_allows_origin` | boolean | Yes | Response includes correct Access-Control-Allow-Origin header |
| `cors_allows_credentials` | boolean | Yes | Response includes Access-Control-Allow-Credentials: true |
| `sample_request` | object | Yes | Example request payload |
| `sample_response` | object \| null | No | Example response (null if endpoint failed) |
| `error_message` | string \| null | No | Error details if validation failed |

**Example (Valid)**:
```json
{
  "endpoint_path": "/api/chat/123e4567-e89b-12d3-a456-426614174000/chat",
  "exists": true,
  "status_code": 401,
  "accepts_post": true,
  "requires_auth": true,
  "cors_enabled": true,
  "cors_allows_origin": true,
  "cors_allows_credentials": true,
  "sample_request": {
    "message": "Test message",
    "conversation_id": null
  },
  "sample_response": null,
  "error_message": null
}
```

**Example (Invalid - CORS failure)**:
```json
{
  "endpoint_path": "/api/chat/123e4567-e89b-12d3-a456-426614174000/chat",
  "exists": true,
  "status_code": 200,
  "accepts_post": true,
  "requires_auth": true,
  "cors_enabled": false,
  "cors_allows_origin": false,
  "cors_allows_credentials": false,
  "sample_request": { ... },
  "sample_response": null,
  "error_message": "CORS preflight failed: No 'Access-Control-Allow-Origin' header"
}
```

---

### EnvironmentCheckResult

Environment variable validation for both frontend and backend.

**Fields**:
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `frontend_backend_url` | string \| null | Yes | Value of NEXT_PUBLIC_API_URL (null if not set) |
| `frontend_backend_url_valid` | boolean | Yes | URL format is valid (protocol + host + port) |
| `backend_port_matches` | boolean | Yes | Frontend URL port matches backend actual port |
| `openai_api_key_present` | boolean | Yes | OPENAI_API_KEY is set (value not exposed) |
| `database_url_present` | boolean | Yes | DATABASE_URL is set (value not exposed) |
| `better_auth_secret_present` | boolean | Yes | BETTER_AUTH_SECRET is set (value not exposed) |
| `missing_vars` | List[string] | Yes | List of required env vars not found (empty if all present) |
| `invalid_vars` | List[object] | Yes | Vars with invalid formats: [{"name": "X", "issue": "Y"}] |

**Example (Valid)**:
```json
{
  "frontend_backend_url": "http://localhost:8000",
  "frontend_backend_url_valid": true,
  "backend_port_matches": true,
  "openai_api_key_present": true,
  "database_url_present": true,
  "better_auth_secret_present": true,
  "missing_vars": [],
  "invalid_vars": []
}
```

**Example (Invalid - Port mismatch)**:
```json
{
  "frontend_backend_url": "http://localhost:8001",
  "frontend_backend_url_valid": true,
  "backend_port_matches": false,
  "openai_api_key_present": true,
  "database_url_present": true,
  "better_auth_secret_present": true,
  "missing_vars": [],
  "invalid_vars": [
    {
      "name": "NEXT_PUBLIC_API_URL",
      "issue": "Port 8001 does not match backend port 8000"
    }
  ]
}
```

**Example (Missing vars)**:
```json
{
  "frontend_backend_url": null,
  "frontend_backend_url_valid": false,
  "backend_port_matches": false,
  "openai_api_key_present": false,
  "database_url_present": true,
  "better_auth_secret_present": true,
  "missing_vars": ["NEXT_PUBLIC_API_URL", "OPENAI_API_KEY"],
  "invalid_vars": []
}
```

---

## Validation Rules

### URL Validation

**Valid URLs**:
- Must include protocol: `http://` or `https://`
- Must include host: `localhost`, `127.0.0.1`, or domain name
- Must include port: `:8000`, `:3000`, etc.
- Examples: `http://localhost:8000`, `https://api.example.com:443`

**Invalid URLs**:
- Missing protocol: `localhost:8000` ❌
- Missing port: `http://localhost` ❌ (port required for local development)
- Trailing slash: `http://localhost:8000/` ⚠️ (acceptable but not recommended)

**Regex Pattern**:
```python
import re
url_pattern = r'^https?://[a-zA-Z0-9.-]+(:\d+)?$'
is_valid = bool(re.match(url_pattern, url))
```

### Port Matching

**Comparison**:
1. Extract port from frontend `NEXT_PUBLIC_API_URL`
2. Determine backend actual port (from `/health` endpoint response or process inspection)
3. Compare: `frontend_port == backend_port`

**Example**:
- Frontend: `http://localhost:8001` → port 8001
- Backend: Running on 8000 (from `uvicorn ... --port 8000`)
- Result: `backend_port_matches = false`

### Status Determination

**Overall Status Logic**:
```python
if all components healthy:
    status = "healthy"
elif critical components down:
    status = "unhealthy"
else:
    status = "degraded"
```

**Critical Components**:
- Backend reachable
- Database connected
- Chat endpoint exists

**Non-Critical Components**:
- API endpoint count
- Auth service (degraded if JWT secret missing but backend running)

---

## CLI Output Format

### JSON Output

When called with `--json` flag, output raw JSON:

```bash
$ python diagnostic_cli.py --json
{"timestamp": "2026-02-05T14:30:00Z", "status": "healthy", ...}
```

### Markdown Output (Default)

Human-readable format for terminal:

```bash
$ python diagnostic_cli.py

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

**With Issues**:

```bash
Overall Status: ⚠️  Degraded

Backend Health:
  ❌ Reachable: Connection refused (port 8001)

Endpoint Validation:
  ❌ Path: Not tested (backend unreachable)

Environment Configuration:
  ⚠️  NEXT_PUBLIC_API_URL: http://localhost:8001 (port mismatch)
  ✅ OPENAI_API_KEY: Present

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💡 Recommendations:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. Fix port mismatch:
   Update frontend/.env.local:
   NEXT_PUBLIC_API_URL=http://localhost:8000

2. Remove hardcoded fallback:
   Edit frontend/hooks/useChat.ts line 105
   Change: const BACKEND_API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001"
   To:     const BACKEND_API_URL = process.env.NEXT_PUBLIC_API_URL

3. Restart frontend dev server:
   cd frontend && npm run dev
```

---

**Document Version**: 1.0
**Last Updated**: 2026-02-05
