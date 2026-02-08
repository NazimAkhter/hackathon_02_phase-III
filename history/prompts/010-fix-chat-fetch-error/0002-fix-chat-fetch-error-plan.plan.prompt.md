---
id: 0002
title: Fix Chat Fetch Error Plan
stage: plan
date: 2026-02-05
surface: agent
model: claude-sonnet-4-5-20250929
feature: 010-fix-chat-fetch-error
branch: 010-fix-chat-fetch-error
user: developer
command: /sp.plan
labels: ["architecture", "diagnostic-agent", "openai-agents-sdk", "root-cause-analysis", "cors", "health-endpoint"]
links:
  spec: specs/010-fix-chat-fetch-error/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/010-fix-chat-fetch-error/plan.md
 - specs/010-fix-chat-fetch-error/research.md
 - specs/010-fix-chat-fetch-error/data-model.md
 - specs/010-fix-chat-fetch-error/quickstart.md
 - specs/010-fix-chat-fetch-error/contracts/health.yaml
tests:
 - Constitution check validation (all gates passed)
---

## Prompt

User provided context:

Create:

* Architecture sketch showing frontend (Next.js), backend (FastAPI), and diagnostic agent.
* Chat request flow: UI → useChat hook → backend API → response.
* Agent structure: instructions, tools, and execution flow.
* Quality validation checklist.

Decisions needing documentation:

* Source of `BACKEND_API_URL` (env vs hardcoded).
* CORS configuration strategy in FastAPI.
* Chat endpoint contract (URL, method, payload, response).
* Agent execution mode (CLI script vs integrated dev tool).
* Tool design for agent (HTTP health check, route test, env validation).

Testing strategy:

* Start backend and confirm `/docs` loads.
* Test chat POST endpoint via curl/Postman.
* Run frontend and verify message send works.
* Run diagnostic agent and confirm it reports backend/API status.
* Ensure no "Failed to fetch" errors in browser console.

Technical details:

* Frontend:
  * Validate `BACKEND_API_URL` env variable.
  * Add fetch error handling and logging.
* Backend:
  * Verify chat route exists and accepts POST.
  * Configure CORS to allow frontend origin.
  * Add health-check endpoint if missing.
* Agent (OpenAI Agents SDK, Python):
  * Define system instructions for diagnostics.
  * Implement tools:
    1. Backend health check
    2. Chat endpoint test
    3. Env/config validation
  * Output actionable diagnostic results.

Phases:

1. Root cause analysis of fetch failure
2. Frontend configuration and error handling fixes
3. Backend route and CORS validation
4. Agent implementation using OpenAI Agents SDK
5. End-to-end testing and verification

## Response snapshot

Created comprehensive implementation plan for fixing the "Failed to fetch" error and implementing a Backend Diagnostic Agent.

**Root Cause Identified**: Port mismatch - frontend hardcoded fallback uses port 8001 (`useChat.ts` line 105), but backend runs on port 8000.

**Plan Highlights**:
- **Phase 0**: Root cause analysis documented in research.md (port mismatch, CORS validation, env var issues)
- **Phase 1**: Design artifacts created:
  - data-model.md: Diagnostic report structure (DiagnosticReport, BackendHealthResult, EndpointValidationResult, EnvironmentCheckResult)
  - contracts/health.yaml: OpenAPI spec for new `/health` endpoint
  - quickstart.md: CLI usage guide with troubleshooting steps
- **Phase 2**: Implementation phases (5 sub-phases):
  1. Frontend fixes (remove hardcoded fallback, validate env var)
  2. Backend health endpoint (GET /health with database/API/auth status)
  3. Diagnostic agent tools (3 Python functions: health_check, endpoint_test, env_inspector)
  4. OpenAI agent integration (GPT-4 with system instructions)
  5. End-to-end testing (manual test steps documented)

**Architecture Decisions**:
1. CLI tool (not web service) - simpler for dev-only usage
2. GPT-4 model - better reasoning for complex debugging
3. Remove hardcoded fallback - fail fast on misconfiguration

**Key Technologies**:
- OpenAI Agents SDK for diagnostic agent
- httpx for HTTP health checks
- python-dotenv for env variable inspection

## Outcome

- ✅ Impact: Complete architectural plan with root cause analysis and implementation roadmap
- 🧪 Tests: Constitution check validated (all 8 principles compliant), manual test steps documented for end-to-end validation
- 📁 Files: Created plan.md, research.md, data-model.md, quickstart.md, contracts/health.yaml
- 🔁 Next prompts: Run `/sp.tasks` to generate implementation tasks, then use specialized agents (nextjs-ui-builder, fastapi-backend) for implementation
- 🧠 Reflection: Thorough root cause analysis revealed simple port mismatch issue. Diagnostic agent adds long-term value for debugging similar issues. Plan balances immediate fix (frontend port) with developer tooling (diagnostic agent).

## Evaluation notes (flywheel)

- Failure modes observed: None - planning completed successfully with comprehensive research and design artifacts
- Graders run and results (PASS/FAIL): Constitution check - PASS (all 8 principles validated, no violations)
- Prompt variant (if applicable): Standard /sp.plan workflow with Phase 0 research and Phase 1 design
- Next experiment (smallest change to try): Proceed to task generation (/sp.tasks) to break down implementation into testable units
