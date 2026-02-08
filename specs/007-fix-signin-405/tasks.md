# Implementation Tasks: Fix "Failed to Fetch" Login Error

**Feature**: 007-fix-signin-405
**Branch**: `007-fix-signin-405`
**Created**: 2026-02-04

## Overview

This document organizes implementation tasks by user story to enable independent development and testing. Each user story represents a complete, testable increment of functionality.

**User Stories (Priority Order)**:
- **US1** (P1): Successful User Authentication Without Network Errors
- **US3** (P1): Network Configuration Issues Detection and Resolution
- **US2** (P2): Invalid Credentials Error Handling Without Fetch Failures
- **US4** (P2): OPTIONS Preflight Request Handling

**MVP Scope**: US1 + US3 (both P1) - Enables basic signin functionality with diagnostic capabilities

## Format: `- [ ] [ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3, US4)
- Include exact file paths in descriptions

---

## Phase 1: Setup & Environment Validation

**Goal**: Establish baseline environment and verify current system state before making changes.

**Tasks**:

- [X] T001 Verify backend FastAPI server is running on port 8000 using curl http://localhost:8000/ - **RESULT: Backend not running (root cause identified)**
- [ ] T002 [P] Verify frontend Next.js dev server is running on port 3000 - **NOT RUNNING**
- [X] T003 [P] Check NEXT_PUBLIC_API_URL in frontend/.env.local matches backend port - **FILE NOT FOUND: Needs creation**
- [ ] T004 [P] Verify database connectivity by checking backend startup logs - **CANNOT VERIFY: Backend not running**
- [ ] T005 [P] Create test user account via signup if not exists (email: test@example.com) - **BLOCKED: Backend must start first**
- [X] T006 Document current CORS configuration in backend/src/main.py (lines 32-39) - **VERIFIED: Configuration correct**
- [X] T007 [P] Document current allowed_origins in backend/src/config.py (lines 48-68) - **VERIFIED: Configuration correct**
- [X] T008 [P] Verify AuthProvider.tsx uses correct fetch config (lines 88-94) - **VERIFIED: Configuration correct**

**Acceptance Criteria**:
- All services running without errors
- Environment variables correctly configured
- Test account available for authentication testing
- Current system state documented

---

## Phase 2: Foundational Diagnostics

**Goal**: Create diagnostic infrastructure and baseline measurements before implementing fixes.

**Tasks**:

- [ ] T009 Create diagnostic script at backend/test_cors_diagnostics.sh with curl tests for CORS headers
- [ ] T010 [P] Test OPTIONS preflight manually: curl -X OPTIONS http://localhost:8000/api/auth/signin with Origin header
- [ ] T011 [P] Test POST to backend directly: curl -X POST http://localhost:8000/api/auth/signin with test credentials
- [ ] T012 Capture baseline browser DevTools Network tab screenshot showing current error state
- [ ] T013 [P] Document exact error message from browser console (CORS vs "Failed to fetch")
- [ ] T014 [P] Check if OPTIONS request appears in Network tab before POST request
- [ ] T015 [P] Verify Set-Cookie header presence in backend response using curl -v

**Acceptance Criteria**:
- Diagnostic scripts created and executable
- Current error state documented with screenshots
- CORS headers verified via curl
- Baseline established for comparison after fixes

---

## Phase 3: User Story 1 (P1) - Successful Authentication Without Network Errors

**Story Goal**: Enable users to sign in with valid credentials without encountering "Failed to fetch" errors.

**Independent Test**: Submit valid credentials (test@example.com / password) through signin form and verify successful authentication with 200 status, no console errors, cookie set, and dashboard redirect.

### Implementation Tasks

- [ ] T016 [US1] Review backend/src/main.py CORSMiddleware configuration (lines 32-39) for correctness
- [ ] T017 [US1] Verify allow_credentials=True is set in CORSMiddleware
- [ ] T018 [US1] Verify allow_methods includes POST and OPTIONS in CORSMiddleware
- [ ] T019 [US1] Check backend/src/config.py allowed_origins property (lines 48-68) includes localhost:3000
- [ ] T020 [US1] Verify backend/src/config.py includes both localhost and 127.0.0.1 in dev origins
- [ ] T021 [US1] Test signin with valid credentials via browser and check Network tab for successful POST
- [ ] T022 [US1] Verify POST request reaches http://localhost:8000/api/auth/signin (not blocked by CORS)
- [ ] T023 [US1] Confirm response status is 200 OK with valid JSON body (not HTML error page)
- [ ] T024 [US1] Verify Set-Cookie header includes better-auth.session.token in response
- [ ] T025 [US1] Check Application tab → Cookies shows better-auth.session.token stored
- [ ] T026 [US1] Confirm dashboard redirect occurs after successful signin
- [ ] T027 [US1] Verify no "Failed to fetch" errors appear in browser console
- [ ] T028 [US1] Test page refresh after signin maintains authenticated session
- [ ] T029 [US1] Verify subsequent API requests include cookie in request headers

**Acceptance Criteria**:
- ✅ POST request reaches backend without "Failed to fetch"
- ✅ Response is valid JSON with 200 status
- ✅ Session cookie set and stored in browser
- ✅ User redirected to dashboard
- ✅ Session persists across page refresh
- ✅ No network or CORS errors in console

**Test Command**:
```bash
# Manual test: Open browser to http://localhost:3000/signin
# Enter: test@example.com / password
# Expected: Successful signin, redirect to /dashboard, no errors
```

---

## Phase 4: User Story 3 (P1) - Network Configuration Diagnostics

**Story Goal**: Provide clear diagnostic information when network configuration issues occur (backend down, CORS misconfigured, wrong URL).

**Independent Test**: Stop backend server and attempt signin - verify frontend shows meaningful error (not just "Failed to fetch"). Restart backend and verify signin works.

### Implementation Tasks

- [ ] T030 [US3] Test signin with backend stopped and document exact error message shown
- [ ] T031 [US3] Review frontend/components/auth/AuthProvider.tsx login function (lines 83-133) error handling
- [ ] T032 [US3] Enhance AuthProvider.tsx login function to catch and classify network errors
- [ ] T033 [US3] Add try-catch around fetch in AuthProvider.tsx to distinguish network vs auth errors
- [ ] T034 [US3] Update error message when fetch fails to indicate "Unable to connect to server"
- [ ] T035 [US3] Test signin with wrong NEXT_PUBLIC_API_URL (e.g., port 9999) and verify helpful error
- [ ] T036 [US3] Add console.error logging in AuthProvider.tsx for network errors with diagnostic info
- [ ] T037 [US3] Create frontend/lib/auth/diagnostics.ts utility for network error classification
- [ ] T038 [US3] Implement isCORSError(), isNetworkError(), isTimeoutError() helper functions
- [ ] T039 [US3] Update SigninForm.tsx error display to show diagnostic hints for developers
- [ ] T040 [US3] Test with CORS misconfigured (remove localhost:3000 from allowed_origins temporarily)
- [ ] T041 [US3] Verify browser console shows clear CORS policy error when CORS misconfigured
- [ ] T042 [US3] Document common "Failed to fetch" troubleshooting steps in specs/007-fix-signin-405/TROUBLESHOOTING.md
- [ ] T043 [US3] Create runbook with diagnostic flowchart: backend down → CORS issue → wrong URL → timeout

**Acceptance Criteria**:
- ✅ Backend unavailable shows "Unable to connect to server" (not generic "Failed to fetch")
- ✅ Wrong URL shows helpful error indicating configuration issue
- ✅ CORS misconfiguration shows CORS policy error in console
- ✅ Developers can quickly identify root cause from error messages
- ✅ Troubleshooting documentation created

**Test Command**:
```bash
# Stop backend: pkill -f "uvicorn src.main:app"
# Attempt signin in browser
# Expected: "Unable to connect to server" error displayed
# Restart backend: cd backend && uvicorn src.main:app --reload
# Expected: Signin works normally
```

---

## Phase 5: User Story 2 (P2) - Invalid Credentials Error Handling

**Story Goal**: Ensure invalid credentials return structured 401 error (not "Failed to fetch"), allowing users to retry.

**Independent Test**: Submit wrong password and verify frontend displays "Invalid email or password" from JSON response (not network error).

### Implementation Tasks

- [ ] T044 [US2] Test signin with wrong password and verify backend returns 401 status
- [ ] T045 [US2] Verify backend/src/api/auth.py signin function (lines 250-256) returns 401 for invalid credentials
- [ ] T046 [US2] Confirm backend response is valid JSON with {"detail": "Invalid email or password"}
- [ ] T047 [US2] Test signin with non-existent email and verify same generic 401 error (no email enumeration)
- [ ] T048 [US2] Verify AuthProvider.tsx properly handles 401 response in catch block
- [ ] T049 [US2] Confirm SigninForm.tsx displays error message from backend JSON response
- [ ] T050 [US2] Test that form remains usable after error (email preserved, can retry)
- [ ] T051 [US2] Verify no "Failed to fetch" appears when credentials are wrong (only auth error)
- [ ] T052 [US2] Check that error message is user-friendly and doesn't expose security details
- [ ] T053 [US2] Test rapid retry after invalid credentials works without network errors

**Acceptance Criteria**:
- ✅ Wrong password returns 401 with JSON error (not "Failed to fetch")
- ✅ Error message is "Invalid email or password" (generic, secure)
- ✅ Non-existent email returns same error (no enumeration)
- ✅ Form allows immediate retry without page refresh
- ✅ No network errors when authentication fails

**Test Command**:
```bash
# Manual test: Enter test@example.com / wrongpassword
# Expected: "Invalid email or password" displayed, no "Failed to fetch"
```

---

## Phase 6: User Story 4 (P2) - OPTIONS Preflight Handling

**Story Goal**: Ensure browser OPTIONS preflight requests receive proper 204 No Content response with CORS headers.

**Independent Test**: Monitor Network tab during signin and verify OPTIONS request (if present) returns 204 before POST request proceeds.

### Implementation Tasks

- [ ] T054 [US4] Clear browser cache and perform signin to trigger fresh preflight request
- [ ] T055 [US4] Check Network tab for OPTIONS request to /api/auth/signin before POST
- [ ] T056 [US4] Verify OPTIONS returns 204 No Content status
- [ ] T057 [US4] Confirm OPTIONS response includes Access-Control-Allow-Origin: http://localhost:3000
- [ ] T058 [US4] Verify OPTIONS response includes Access-Control-Allow-Credentials: true
- [ ] T059 [US4] Confirm OPTIONS response includes Access-Control-Allow-Methods with POST
- [ ] T060 [US4] Verify OPTIONS response includes Access-Control-Allow-Headers with content-type
- [ ] T061 [US4] Test that POST request proceeds immediately after successful OPTIONS
- [ ] T062 [US4] Verify FastAPI CORSMiddleware handles OPTIONS automatically (no manual handler needed)
- [ ] T063 [US4] Document that frontend/app/api/auth/signin/route.ts is UNUSED (direct backend calls)

**Acceptance Criteria**:
- ✅ OPTIONS preflight returns 204 with CORS headers
- ✅ POST request proceeds after successful preflight
- ✅ Access-Control-Allow-Credentials: true in OPTIONS response
- ✅ No preflight failures causing "Failed to fetch"

**Test Command**:
```bash
# Clear browser cache: Chrome DevTools → Network → "Disable cache" checkbox
# Perform signin and check for OPTIONS request
# Expected: OPTIONS → 204, then POST → 200
```

---

## Phase 7: Polish & Documentation

**Goal**: Finalize documentation, cleanup, and ensure maintainability.

**Tasks**:

- [ ] T064 [P] Update specs/007-fix-signin-405/TROUBLESHOOTING.md with final diagnostic steps
- [ ] T065 [P] Create backend/docs/CORS_CONFIGURATION.md explaining CORS setup for future developers
- [ ] T066 [P] Document environment variable requirements in backend/README.md
- [ ] T067 [P] Add comments in backend/src/main.py explaining CORS configuration choices
- [ ] T068 [P] Add comments in frontend/components/auth/AuthProvider.tsx explaining direct backend calls
- [ ] T069 [P] Update frontend/app/api/auth/signin/route.ts with comment indicating it's UNUSED
- [ ] T070 [P] Create test script backend/scripts/test_signin_flow.sh for automated regression testing
- [ ] T071 [P] Run full quality validation checklist from plan.md (17 tests)
- [ ] T072 [P] Verify all acceptance criteria met for each user story
- [ ] T073 Create summary report of fixes applied and verification results

**Acceptance Criteria**:
- Documentation updated and clear
- Code includes explanatory comments
- Automated test script created
- All user story acceptance criteria met

---

## Dependencies & Execution Order

### User Story Dependencies

```
Setup (Phase 1)
    ↓
Foundational Diagnostics (Phase 2)
    ↓
┌───────────────────────────────────────┐
│ P1 Stories (Can run in parallel)     │
├───────────────┬───────────────────────┤
│ US1: Auth     │ US3: Diagnostics      │
│ (T016-T029)   │ (T030-T043)           │
└───────────────┴───────────────────────┘
    ↓
┌───────────────────────────────────────┐
│ P2 Stories (Can run in parallel)     │
├───────────────┬───────────────────────┤
│ US2: Errors   │ US4: Preflight        │
│ (T044-T053)   │ (T054-T063)           │
└───────────────┴───────────────────────┘
    ↓
Polish & Documentation (Phase 7)
```

### Critical Path (Blocking Tasks)

**MUST complete before any user story work**:
- T001-T008: Environment validation
- T009-T015: Baseline diagnostics

**User stories are independent after foundation**:
- US1 does NOT block US2, US3, or US4
- US3 does NOT block US1, US2, or US4
- US2 and US4 can run in parallel with each other

### Parallel Execution Opportunities

**Phase 1 (Setup) - Parallelizable**:
- T002, T003, T004, T005, T007, T008 can run simultaneously (marked [P])

**Phase 2 (Diagnostics) - Parallelizable**:
- T010, T011, T013, T014, T015 can run simultaneously (marked [P])

**Phase 3 (US1) - Sequential within story**:
- Tasks T016-T029 must run in order (verification → testing → validation)

**Phase 4 (US3) - Partially parallel**:
- After T031 completes, T032-T039 can be implemented in parallel
- T040-T043 are sequential testing/documentation

**Phases 3 & 4 (US1 + US3) - Stories run in parallel**:
- US1 and US3 can be developed simultaneously by different developers
- No shared file modifications between stories

**Phases 5 & 6 (US2 + US4) - Stories run in parallel**:
- US2 and US4 independent, can run concurrently

**Phase 7 (Polish) - All parallelizable**:
- All documentation tasks (T064-T073) can run simultaneously

---

## Implementation Strategy

### MVP Scope (Recommended First Iteration)

**Implement**: US1 + US3 (both P1)
- Enables core signin functionality without "Failed to fetch"
- Provides diagnostic capabilities for troubleshooting
- Delivers immediate value to users and developers

**Defer**: US2 + US4 (both P2)
- Error handling improvements (nice-to-have)
- Preflight verification (usually works automatically)

### Incremental Delivery Plan

**Iteration 1: MVP (US1 + US3)**
- Tasks: T001-T043
- Outcome: Users can sign in successfully, developers can diagnose issues
- Test: Valid credentials → signin works, backend down → clear error

**Iteration 2: Error Handling (US2)**
- Tasks: T044-T053
- Outcome: Better error messages for invalid credentials
- Test: Wrong password → user-friendly error, can retry

**Iteration 3: Preflight & Polish (US4 + Phase 7)**
- Tasks: T054-T073
- Outcome: Verified CORS preflight, complete documentation
- Test: All 17 quality validation checks pass

### Testing Strategy

**Manual Testing via Browser DevTools**:
- Primary method for CORS and network diagnostics
- Network tab for request/response inspection
- Console tab for error messages
- Application tab for cookie verification

**Automated Testing via curl**:
- Backend endpoint validation
- CORS header verification
- OPTIONS preflight testing
- Supplementary to browser testing

**No Unit Tests Required**:
- This is a diagnostic/configuration fix, not new feature code
- Manual verification is more appropriate for network layer issues
- Quality validation checklist provides test coverage

---

## Task Execution Checklist

Before marking a task complete, verify:

- [ ] Task action performed as described
- [ ] File paths mentioned in task were actually modified/verified
- [ ] Test command (if provided) was executed and passed
- [ ] Related acceptance criteria checked off
- [ ] Any errors encountered were resolved or documented
- [ ] Changes committed to git with descriptive message referencing task ID

---

## Success Metrics

**Primary Success Criteria**:
- Zero "Failed to fetch" errors during normal signin flow
- Backend CORS configuration verified and documented
- Frontend error handling distinguishes network vs auth errors
- All 4 user stories have passing acceptance tests

**Quantitative Metrics**:
- 100% of signin attempts with valid credentials succeed (US1)
- 100% of network errors show diagnostic information (US3)
- 100% of authentication errors show structured JSON responses (US2)
- 100% of OPTIONS preflight requests (if present) return 204 (US4)

**Qualitative Metrics**:
- Developers can quickly identify root cause of signin issues
- Error messages are clear and actionable
- Documentation enables future troubleshooting

---

## Notes

**Architecture Decisions**:
- Current system uses **direct backend API calls** from AuthProvider (NOT Next.js API route proxy)
- frontend/app/api/auth/signin/route.ts exists but is UNUSED in production signin flow
- CORS must be configured on FastAPI backend (not Next.js)
- Session cookies managed by backend with SameSite=Lax for CSRF protection

**Most Likely Root Causes** (from research.md):
1. Backend not running (70% probability)
2. Wrong port/URL configuration (20% probability)
3. Environment variable not loaded (5% probability)
4. Database connection issue (3% probability)
5. CORS configuration issue (2% probability)

**Key Files**:
- `backend/src/main.py` (lines 32-39): CORSMiddleware configuration
- `backend/src/config.py` (lines 48-68): allowed_origins property
- `frontend/components/auth/AuthProvider.tsx` (lines 88-94): Direct backend fetch
- `backend/src/api/auth.py` (lines 210-323): Signin endpoint implementation

---

## Task Count Summary

**Total tasks**: 73
- Setup phase: 8 tasks
- Foundational phase: 7 tasks
- US1 (P1): 14 tasks
- US3 (P1): 14 tasks
- US2 (P2): 10 tasks
- US4 (P2): 10 tasks
- Polish phase: 10 tasks
- Parallelizable tasks: 25 (marked with [P])

**Format Validation**: ✅ ALL tasks follow required format
- All tasks have checkboxes `- [ ]`
- All tasks have sequential IDs (T001-T073)
- [P] markers on parallelizable tasks
- [US1], [US2], [US3], [US4] markers on user story tasks
- File paths included in task descriptions
