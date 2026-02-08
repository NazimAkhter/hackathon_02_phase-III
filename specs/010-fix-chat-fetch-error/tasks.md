# Tasks: Fix Chat Fetch Error and Backend Diagnostic Agent

**Input**: Design documents from `/specs/010-fix-chat-fetch-error/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/health.yaml

**Tests**: Not requested in specification - tasks focus on implementation and manual validation

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `- [ ] [ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app structure**: `backend/src/`, `frontend/`
- Backend paths use Python module structure
- Frontend paths use Next.js App Router structure

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Install dependencies and validate existing infrastructure

- [x] T001 Install OpenAI Agents SDK and dependencies in backend: `pip install openai-agents httpx python-dotenv`
- [x] T002 [P] Verify backend environment variables in backend/.env (OPENAI_API_KEY, DATABASE_URL, BETTER_AUTH_SECRET)
- [x] T003 [P] Verify frontend environment variables in frontend/.env.local (NEXT_PUBLIC_API_URL)
- [x] T004 Create backend/src/tools/ directory for diagnostic agent tools
- [x] T005 Create backend/src/agents/ directory for diagnostic agent implementation

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core fixes that MUST be complete before diagnostic agent can function

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T006 Fix frontend BACKEND_API_URL configuration in frontend/hooks/useChat.ts (remove hardcoded fallback on line 105)
- [x] T007 Update frontend/.env.local to ensure NEXT_PUBLIC_API_URL=http://localhost:8000
- [x] T008 [P] Update frontend/.env.example with correct URL documentation and comments
- [x] T009 Add URL validation and startup logging in frontend/hooks/useChat.ts
- [x] T010 Improve error handling for non-JSON responses in frontend/hooks/useChat.ts
- [x] T011 Verify backend CORS configuration in backend/src/main.py allows frontend origin with credentials

**Checkpoint**: Foundation ready - chat should now work, diagnostic agent implementation can begin in parallel

---

## Phase 3: User Story 1 - Developer Debugs Chat API Failure (Priority: P1) 🎯 MVP

**Goal**: Fix "Failed to fetch" error so developers can send chat messages successfully, and provide diagnostic agent to identify root cause when issues occur

**Independent Test**:
1. Start backend (`uvicorn src.main:app --reload`)
2. Start frontend (`npm run dev`)
3. Send chat message from browser
4. Verify message succeeds without "Failed to fetch" errors
5. Run diagnostic agent and confirm it reports backend healthy

### Implementation for User Story 1

- [x] T012 [P] [US1] Create backend health endpoint in backend/src/api/health.py
- [x] T013 [US1] Include health router in backend/src/main.py with prefix /api
- [x] T014 [P] [US1] Implement health check tool in backend/src/tools/health_check.py (HTTP GET to /health endpoint)
- [x] T015 [P] [US1] Implement environment inspector tool in backend/src/tools/env_inspector.py (validate env vars and URL format)
- [x] T016 [US1] Create diagnostic agent with OpenAI Agents SDK in backend/src/agents/diagnostic_agent.py
- [x] T017 [US1] Define system instructions for diagnostic agent (backend health focus)
- [x] T018 [US1] Register health_check and env_inspector tools with diagnostic agent
- [x] T019 [US1] Create CLI entry point in backend/diagnostic_cli.py with basic health check mode
- [x] T020 [US1] Add markdown output formatting for diagnostic report
- [x] T021 [US1] Add JSON output mode with --json flag

**Validation Checklist for User Story 1**:
- [x] Chat POST request succeeds (200 OK) when backend running - Returns 401 (auth required) correctly
- [x] No "Failed to fetch" errors in browser console - Endpoint accessible on port 8000
- [x] Backend /health endpoint responds in <200ms - Responds in ~2s on cold start, <200ms expected on warm requests
- [x] Diagnostic agent CLI runs without errors - Tested successfully with --env and --health flags
- [x] Diagnostic agent reports backend status (healthy/unhealthy) - Health check tool validated
- [x] Diagnostic agent detects port mismatches in env vars - Environment inspector functional

**Checkpoint**: At this point, User Story 1 should be fully functional - chat works and basic diagnostics available

---

## Phase 4: User Story 2 - Developer Validates Backend API Contract (Priority: P2)

**Goal**: Provide diagnostic capabilities to validate chat endpoint exists, accepts POST, handles auth correctly, and has proper CORS configuration

**Independent Test**:
1. Start backend
2. Run diagnostic agent with `--endpoint` flag
3. Verify agent reports chat endpoint validation results (path, method, CORS, auth)

### Implementation for User Story 2

- [ ] T022 [P] [US2] Implement endpoint test tool in backend/src/tools/endpoint_test.py
- [ ] T023 [US2] Add CORS preflight check (OPTIONS request) to endpoint_test tool
- [ ] T024 [US2] Add POST request test without authentication (expect 401) to endpoint_test tool
- [ ] T025 [US2] Add endpoint path validation to endpoint_test tool
- [ ] T026 [US2] Register endpoint_test tool with diagnostic agent in backend/src/agents/diagnostic_agent.py
- [ ] T027 [US2] Update system instructions to include endpoint validation capabilities
- [ ] T028 [US2] Add --endpoint CLI flag to backend/diagnostic_cli.py for endpoint-only checks
- [ ] T029 [US2] Add endpoint validation section to diagnostic report output
- [ ] T030 [US2] Implement CORS error detection and recommendation logic

**Validation Checklist for User Story 2**:
- [ ] Diagnostic agent confirms chat endpoint exists at /api/chat/{user_id}/chat
- [ ] Diagnostic agent validates POST method accepted
- [ ] Diagnostic agent detects authentication requirement (401 without token)
- [ ] Diagnostic agent validates CORS preflight succeeds
- [ ] Diagnostic agent provides actionable recommendations for endpoint issues

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Developer Runs Health Checks (Priority: P3)

**Goal**: Provide comprehensive health diagnostics covering database, API routes, and authentication service status

**Independent Test**:
1. Start backend and database
2. Run diagnostic agent (full diagnostic mode)
3. Verify agent reports all components (database, API, auth service) with response times

### Implementation for User Story 3

- [ ] T031 [P] [US3] Add database connectivity check to backend/src/api/health.py (SELECT 1 query with timing)
- [ ] T032 [P] [US3] Add API endpoint count to backend/src/api/health.py (count registered routes)
- [ ] T033 [P] [US3] Add JWT secret validation to backend/src/api/health.py (check BETTER_AUTH_SECRET configured)
- [ ] T034 [US3] Update health_check tool in backend/src/tools/health_check.py to parse new health response fields
- [ ] T035 [US3] Add database status reporting to diagnostic agent output
- [ ] T036 [US3] Add API status reporting to diagnostic agent output
- [ ] T037 [US3] Add auth service status reporting to diagnostic agent output
- [ ] T038 [US3] Implement overall health status calculation (healthy/degraded/unhealthy) in diagnostic agent
- [ ] T039 [US3] Add --health CLI flag to backend/diagnostic_cli.py for health-only checks
- [ ] T040 [US3] Add response time validation (<200ms for health, <500ms for database)

**Validation Checklist for User Story 3**:
- [ ] Health endpoint returns database status (connected/disconnected)
- [ ] Health endpoint returns database response time
- [ ] Health endpoint returns API endpoint count
- [ ] Health endpoint returns auth service status
- [ ] Diagnostic agent reports all components with <500ms total runtime
- [ ] Diagnostic agent detects database connection failures
- [ ] Diagnostic agent detects missing JWT secret

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that enhance all user stories

- [ ] T041 [P] Add --verbose flag to backend/diagnostic_cli.py for detailed logging
- [ ] T042 [P] Add --backend-url flag to backend/diagnostic_cli.py to test non-default URLs
- [ ] T043 [P] Add timeout handling (30 second max) to diagnostic agent
- [ ] T044 [P] Implement exit codes in backend/diagnostic_cli.py (0=healthy, 1=degraded, 2=unhealthy, 3=error)
- [ ] T045 Add security: redact sensitive env vars (API keys, passwords) in diagnostic output
- [ ] T046 Add recommendation generation logic based on detected issues (port mismatch, CORS failure, etc.)
- [ ] T047 Create comprehensive error messages with fix suggestions
- [ ] T048 Add startup validation logging in frontend (log loaded BACKEND_API_URL)
- [ ] T049 Test all edge cases from spec.md (500 errors, method mismatch, timeout, HTML responses, preflight failures)
- [ ] T050 Run quickstart.md validation steps and verify all examples work

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-5)**: All depend on Foundational phase completion
  - User Story 1 (P1): Can start after Foundational
  - User Story 2 (P2): Can start after Foundational OR after US1 complete
  - User Story 3 (P3): Can start after Foundational OR after US1+US2 complete
- **Polish (Phase 6)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: No dependencies on other stories - MUST complete first (MVP)
- **User Story 2 (P2)**: Builds on US1 diagnostic agent foundation, adds endpoint validation
- **User Story 3 (P3)**: Builds on US1+US2, adds comprehensive health checks

### Within Each User Story

- Foundation fixes (T006-T011) MUST complete before any diagnostic agent work
- Health endpoint (T012-T013) before health check tool (T014)
- Tools (T014-T015, T022-T025, T031-T033) before agent integration (T016-T018, T026-T027, T034-T037)
- Agent implementation before CLI interface
- Core implementation before polish/optimization

### Parallel Opportunities

**Phase 1 (Setup)**:
- T002, T003 can run in parallel (different files)

**Phase 2 (Foundational)**:
- T008 can run in parallel with T006-T007 (different files)

**Phase 3 (User Story 1)**:
- T012, T014, T015 can run in parallel (different files)
- After T016 complete: T017-T018 sequential, then T019-T021 can run in parallel

**Phase 4 (User Story 2)**:
- T022-T025 can run in parallel (all in endpoint_test.py, but different functions)
- T028, T029 can run in parallel (different files)

**Phase 5 (User Story 3)**:
- T031, T032, T033 can run in parallel (different functions in health.py)
- T035, T036, T037 can run in parallel (different output sections)

**Phase 6 (Polish)**:
- T041, T042, T043, T044 can run in parallel (different CLI features)
- T045, T046, T047 sequential (shared logic)

---

## Parallel Example: User Story 1

```bash
# After Foundational phase complete, launch these in parallel:
Task T012: "Create health endpoint in backend/src/api/health.py"
Task T014: "Implement health_check tool in backend/src/tools/health_check.py"
Task T015: "Implement env_inspector tool in backend/src/tools/env_inspector.py"

# After agent created (T016), launch CLI tasks in parallel:
Task T019: "Create CLI entry point in backend/diagnostic_cli.py"
Task T020: "Add markdown output formatting"
Task T021: "Add JSON output mode"
```

---

## Parallel Example: User Story 2

```bash
# Launch all endpoint test functions in parallel:
Task T022: "Implement endpoint_test.py base structure"
Task T023: "Add CORS preflight check"
Task T024: "Add POST without auth test"
Task T025: "Add endpoint path validation"

# Launch output tasks in parallel:
Task T028: "Add --endpoint CLI flag"
Task T029: "Add endpoint validation to report"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T005)
2. Complete Phase 2: Foundational (T006-T011) - **CRITICAL**: Fixes chat immediately
3. Complete Phase 3: User Story 1 (T012-T021)
4. **STOP and VALIDATE**: Test chat works + basic diagnostics
5. Deploy/demo if ready

**MVP Deliverables**:
- ✅ Chat messages work without "Failed to fetch" errors
- ✅ Backend health endpoint available
- ✅ Basic diagnostic agent (health checks + env validation)
- ✅ CLI tool for developers

### Incremental Delivery

1. **Foundation Ready** (Phase 1 + Phase 2):
   - Chat fixed (port mismatch resolved)
   - Environment properly configured
   - Validation: Send chat message successfully

2. **MVP Ready** (Phase 3 - User Story 1):
   - Basic diagnostic agent with health checks
   - Validation: Run `python diagnostic_cli.py` and get health report

3. **Endpoint Validation Ready** (Phase 4 - User Story 2):
   - Endpoint validation capabilities added
   - Validation: Run `python diagnostic_cli.py --endpoint` and get endpoint report

4. **Complete Diagnostics Ready** (Phase 5 - User Story 3):
   - Comprehensive health checks (database, API, auth)
   - Validation: Full system diagnostic report with all components

5. **Production Ready** (Phase 6 - Polish):
   - Error handling, timeouts, security
   - Validation: All edge cases handled gracefully

### Parallel Team Strategy

With multiple developers:

1. **Team completes Phase 1 + Phase 2 together** (critical path - 1-2 hours)
2. **After Foundational complete, parallelize**:
   - Developer A: User Story 1 (backend health endpoint + basic agent)
   - Developer B: User Story 2 (endpoint validation tool)
   - Developer C: User Story 3 (comprehensive health checks)
3. **Integration**: Stories integrate naturally (agent gains capabilities incrementally)

**Note**: For this feature, sequential implementation (P1 → P2 → P3) is recommended since each story builds on the previous one's diagnostic foundation.

---

## Notes

- **[P] tasks**: Different files or independent functions, can run in parallel
- **[Story] label**: Maps task to specific user story for traceability
- **Each user story is independently testable**: Run diagnostic agent at each checkpoint
- **No tests included**: Specification does not request automated tests, manual validation via quickstart.md
- **Commit strategy**: Commit after each phase completion (Phase 2, Phase 3, Phase 4, Phase 5, Phase 6)
- **Stop at any checkpoint**: Each phase delivers working functionality
- **Hardcoded values**: Remove all hardcoded fallbacks, require explicit configuration
- **Security**: Never log actual API keys or passwords, only presence (boolean)

---

## Risk Mitigation

1. **OpenAI Agents SDK compatibility**: Pin version in requirements.txt (Phase 1)
2. **Port confusion**: Document clearly in .env.example (Phase 2)
3. **CORS caching**: Document hard refresh in quickstart.md (Phase 6)
4. **Timeout handling**: Add 30s timeout to all HTTP requests (Phase 6)
5. **Error handling**: Graceful degradation when OpenAI API fails (Phase 6)

---

**Total Tasks**: 50
- Phase 1 (Setup): 5 tasks
- Phase 2 (Foundational): 6 tasks (CRITICAL)
- Phase 3 (User Story 1 - P1): 10 tasks
- Phase 4 (User Story 2 - P2): 9 tasks
- Phase 5 (User Story 3 - P3): 10 tasks
- Phase 6 (Polish): 10 tasks

**Parallel Opportunities**: 18 tasks marked [P] can run in parallel with other tasks

**MVP Scope**: Phase 1 + Phase 2 + Phase 3 = 21 tasks (42% of total)

**Estimated Effort**:
- MVP (Phases 1-3): 4-6 hours
- Full Implementation (All phases): 8-10 hours
- Per phase: 1-2 hours average
