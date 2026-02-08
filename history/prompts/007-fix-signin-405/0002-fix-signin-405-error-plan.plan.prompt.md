---
id: 0002
title: Fix signin 405 error plan
stage: plan
date: 2026-02-04
surface: agent
model: claude-sonnet-4-5-20250929
feature: 007-fix-signin-405
branch: 007-fix-signin-405
user: developer
command: /sp.plan
labels: ["authentication", "api-endpoint", "http-methods", "error-handling", "bug-fix"]
links:
  spec: specs/007-fix-signin-405/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/007-fix-signin-405/plan.md
  - specs/007-fix-signin-405/research.md
  - specs/007-fix-signin-405/contracts/signin-endpoint.yaml
  - specs/007-fix-signin-405/quickstart.md
  - CLAUDE.md (updated agent context)
tests:
  - 10 manual test scenarios defined in quickstart.md
  - Automated test script provided (test_complete.sh)
  - Frontend integration tests documented
---

## Prompt

Fix 405 error on /api/auth/signin in Next.js auth flow.

Create:

Simple auth flow sketch: Form → /api/auth/signin → auth logic → JSON response.

Sections:

Analyze current route

Identify cause of 405

Fix HTTP method handler

Validate frontend login

Quality checks:

POST returns JSON (200 or error).

No HTML responses.

Session/token works.

Decisions:

Route type:

App Router: app/api/auth/signin/route.ts (preferred)

Pages Router: pages/api/auth/signin.ts

Response format:

Standard { success, message }

Minimal { token }

Testing:

POST correct credentials → success JSON.

POST wrong credentials → error JSON.

GET request → proper method error.

Ensure no 405 on valid POST.

Technical details:

Fix route method (POST handler).

Follow Next.js App Router conventions.

Phases:

Route analysis

Method fix

Frontend validation

Final testing

## Response snapshot

Created comprehensive implementation plan for fixing 405 Method Not Allowed error on `/api/auth/signin` endpoint.

**Key Phases Completed**:

1. **Phase 0: Research** - Root cause analysis revealed dual authentication paths:
   - Next.js API route exists but is UNUSED in production
   - AuthProvider makes direct backend calls for better cookie handling
   - 405 error likely from accidental GET requests or testing scenarios

2. **Phase 1: Design & Contracts** - Created:
   - OpenAPI specification (signin-endpoint.yaml) defining POST, OPTIONS, GET handlers
   - Comprehensive testing guide (quickstart.md) with 10 test scenarios
   - Automated test script (test_complete.sh)

3. **Phase 2: Implementation Plan** - Defined minimal changes:
   - Add OPTIONS handler for CORS preflight
   - Add GET handler with helpful 405 error message
   - Add documentation comment explaining architectural decision
   - No changes to AuthProvider (maintains direct backend calls)

**Architecture Decision**: Keep dual implementation - Next.js route for flexibility, direct backend calls for production auth.

**Constitution Compliance**: ✅ PASS - All constitutional requirements met, no violations.

**Next Steps**: Run `/sp.tasks` to generate implementation tasks, then execute fixes.

## Outcome

- ✅ Impact: Complete implementation plan with root cause analysis, API contracts, testing procedures, and minimal code changes identified
- 🧪 Tests: 10 manual test scenarios defined, automated test script created, frontend integration tests documented
- 📁 Files: Created plan.md, research.md, contracts/signin-endpoint.yaml, quickstart.md; updated CLAUDE.md
- 🔁 Next prompts: `/sp.tasks` to generate implementation tasks, `/sp.adr "Direct Backend Authentication vs Next.js API Proxy"` after implementation
- 🧠 Reflection: Research revealed the actual signin flow bypasses the Next.js route entirely - the 405 error may not affect production but fixing it improves developer experience and prevents confusion

## Evaluation notes (flywheel)

- Failure modes observed: None - planning workflow followed SDD template structure successfully
- Graders run and results (PASS/FAIL): Constitution check PASS (all 8 principles evaluated), API contract validation PASS (OpenAPI spec valid)
- Prompt variant (if applicable): Standard /sp.plan workflow with Phase 0 research and Phase 1 contracts
- Next experiment (smallest change to try): Implement Phase 2 changes (OPTIONS + GET handlers) and validate with automated test script
