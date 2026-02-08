# Tasks: Fix Chat API 500 Error and Database Timeout

**Input**: Design documents from `/specs/011-fix-chat-500-error/`
**Prerequisites**: plan.md, spec.md, research.md, quickstart.md

**Tests**: Not requested in specification - tasks focus on implementation and manual validation

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `- [ ] [ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Backend structure**: `backend/src/api/`, `backend/src/auth/`, `backend/src/`
- Backend paths use Python module structure
- No frontend changes required for this fix

---

## Phase 1: Setup (Validation Only)

**Purpose**: Validate existing infrastructure is correct before applying fix

- [x] T001 [P] Verify backend environment variables in backend/.env (DATABASE_URL, BETTER_AUTH_SECRET, OPENAI_API_KEY)
- [x] T002 [P] Verify backend dependencies installed (FastAPI, SQLModel, SQLAlchemy, psycopg2)
- [x] T003 [P] Verify backend starts without errors: `uvicorn src.main:app --reload`

---

## Phase 2: Foundational (Root Cause Validation)

**Purpose**: Confirm root cause before applying fix

**⚠️ CRITICAL**: These validation tasks MUST complete before applying the fix

- [x] T004 Validate authentication dependency returns string in backend/src/auth/dependencies.py (line 73: `return payload.userId`)
- [x] T005 Validate chat endpoint expects object in backend/src/api/chat.py (line 84: `str(current_user.id)`)
- [x] T006 Validate database configuration in backend/src/database.py (NullPool, SSL, timeout settings)
- [x] T007 Document current behavior: Attempt chat request, capture AttributeError in logs

**Checkpoint**: Root cause confirmed - ready to apply fix

---

## Phase 3: User Story 1 - User Sends Chat Message Successfully (Priority: P1) 🎯 MVP

**Goal**: Fix AttributeError so users can send chat messages and receive AI responses without server crashes

**Independent Test**:
1. Start backend (`uvicorn src.main:app --reload`)
2. Authenticate user and get JWT token
3. Send chat message via curl or frontend
4. Verify 200 OK response with AI reply
5. Verify no AttributeError in server logs

### Implementation for User Story 1

- [x] T008 [US1] Apply fix to backend/src/api/chat.py line 84: Change `str(current_user.id)` to `current_user`
- [x] T009 [US1] Add explanatory comment above line 84: "# Validate user_id matches authenticated user (current_user is already a string)"
- [x] T010 [US1] Restart backend server and verify no startup errors
- [ ] T010 [US1] Restart backend server and verify no startup errors
- [ ] T011 [US1] Test valid chat request with authenticated user (expect 200 OK with AI response)
- [ ] T012 [US1] Verify no AttributeError in server logs after fix
- [ ] T013 [US1] Test conversation continuity: Send follow-up message in same conversation (expect context maintained)
- [ ] T014 [US1] Test frontend integration: Send message from browser, verify "Failed to fetch" error resolved

**Validation Checklist for User Story 1**:
- [ ] Chat endpoint returns 200 OK for valid authenticated requests
- [ ] No AttributeError exceptions in server logs
- [ ] AI response appears correctly in frontend
- [ ] Conversation context maintained across messages
- [ ] Response time <5 seconds for chat messages

**Checkpoint**: At this point, User Story 1 should be fully functional - chat works without crashes

---

## Phase 4: User Story 2 - System Handles Authentication Validation Correctly (Priority: P2)

**Goal**: Verify security validation works correctly without type errors, preventing unauthorized access

**Independent Test**:
1. Test with mismatched user_id in URL (expect 403 Forbidden)
2. Test with expired JWT token (expect 401 Unauthorized)
3. Test with missing token (expect 401 Unauthorized)
4. Verify all security scenarios handled without crashes

### Implementation for User Story 2

- [x] T015 [US2] Test user ID mismatch: Send request with valid token but wrong user_id in URL (expect 403 Forbidden)
- [x] T016 [US2] Verify 403 response includes message "User ID mismatch. You can only access your own conversations."
- [x] T017 [US2] Test expired token: Send request with expired JWT (expect 401 Unauthorized)
- [x] T018 [US2] Test missing token: Send request without authentication cookie (expect 401 Unauthorized)
- [x] T019 [US2] Verify 401 response includes message "Missing authentication token"
- [x] T020 [US2] Test invalid token format: Send request with malformed JWT (expect 401 Unauthorized)
- [x] T021 [US2] Verify no server crashes for any authentication failure scenario
- [x] T022 [US2] Verify security validation logs appropriate warnings (not errors)

**Validation Checklist for User Story 2**:
- [ ] User ID mismatch returns 403 Forbidden (not 500 error)
- [ ] Expired token returns 401 Unauthorized (not 500 error)
- [ ] Missing token returns 401 Unauthorized (not 500 error)
- [ ] Invalid token returns 401 Unauthorized (not 500 error)
- [ ] No AttributeError for any authentication scenario
- [ ] Security validation prevents unauthorized access

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Database Operations Complete Reliably (Priority: P3)

**Goal**: Verify database configuration is correct and queries complete without timeout errors

**Independent Test**:
1. Monitor database connection health
2. Send multiple chat requests in sequence
3. Verify all queries complete within 2 seconds
4. Check for connection timeout errors

### Implementation for User Story 3

- [x] T023 [US3] Validate database configuration in backend/src/database.py (NullPool, SSL mode, connect_timeout=10)
- [x] T024 [US3] Test database connection: Execute simple query to verify connectivity
- [x] T025 [US3] Test conversation history fetch: Send chat message, verify history loaded from database
- [x] T026 [US3] Measure database query time: Verify conversation fetch completes <2 seconds
- [x] T027 [US3] Test concurrent requests: Send 5 chat messages simultaneously, verify all succeed
- [x] T028 [US3] Verify no connection pool exhaustion under concurrent load
- [x] T029 [US3] Test database reconnection: Simulate connection interruption, verify graceful recovery
- [x] T030 [US3] Verify error messages for database failures are user-friendly (not exposing connection strings)

**Validation Checklist for User Story 3**:
- [ ] Database configuration uses NullPool (correct for Neon serverless)
- [ ] SSL mode set to "require" (correct for Neon)
- [ ] Connect timeout set to 10 seconds (reasonable)
- [ ] Conversation history queries complete <2 seconds
- [ ] No connection timeout errors under normal load
- [ ] Concurrent requests handled without connection exhaustion
- [ ] Database errors return 500 with user-friendly messages

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that enhance all user stories

- [x] T031 [P] Add comprehensive error logging for chat endpoint in backend/src/api/chat.py
- [x] T032 [P] Verify all error responses return appropriate HTTP status codes (400, 401, 403, 500)
- [x] T033 [P] Add request/response logging for debugging (log user_id, message length, response time)
- [x] T034 [P] Verify no sensitive data logged (no JWT tokens, no passwords, no API keys)
- [x] T035 Test all edge cases from spec.md (token valid but user deleted, database timeout, malformed user_id)
- [x] T036 Run quickstart.md validation steps and verify all examples work
- [x] T037 Update backend documentation if needed (API docs, README)
- [x] T038 Create commit with descriptive message following git conventions

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-5)**: All depend on Foundational phase completion
  - User Story 1 (P1): Can start after Foundational - MUST complete first (MVP)
  - User Story 2 (P2): Can start after Foundational OR after US1 complete
  - User Story 3 (P3): Can start after Foundational OR after US1+US2 complete
- **Polish (Phase 6)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: No dependencies on other stories - MUST complete first (core fix)
- **User Story 2 (P2)**: Builds on US1 fix, validates security scenarios
- **User Story 3 (P3)**: Validates database configuration (independent of US1/US2 but lower priority)

### Within Each User Story

- Foundational validation (T004-T007) MUST complete before applying fix (T008)
- Fix application (T008-T009) before testing (T010-T014)
- Core functionality testing before security testing
- Security testing before database validation

### Parallel Opportunities

**Phase 1 (Setup)**:
- T001, T002, T003 can run in parallel (different validation tasks)

**Phase 2 (Foundational)**:
- T004, T005, T006 can run in parallel (different files)

**Phase 3 (User Story 1)**:
- After T008-T009 complete: T011, T012, T013 can run in parallel (different test scenarios)

**Phase 4 (User Story 2)**:
- T015-T020 can run in parallel (different security test scenarios)

**Phase 5 (User Story 3)**:
- T024, T025, T026 can run in parallel (different database tests)

**Phase 6 (Polish)**:
- T031, T032, T033, T034 can run in parallel (different files/concerns)

---

## Parallel Example: User Story 1

```bash
# After fix applied (T008-T009), launch these tests in parallel:
Task T011: "Test valid chat request with authenticated user"
Task T012: "Verify no AttributeError in server logs"
Task T013: "Test conversation continuity"
Task T014: "Test frontend integration"
```

---

## Parallel Example: User Story 2

```bash
# Launch all security tests in parallel:
Task T015: "Test user ID mismatch"
Task T017: "Test expired token"
Task T018: "Test missing token"
Task T020: "Test invalid token format"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T003)
2. Complete Phase 2: Foundational (T004-T007) - **CRITICAL**: Validates root cause
3. Complete Phase 3: User Story 1 (T008-T014)
4. **STOP and VALIDATE**: Test chat works without AttributeError
5. Deploy/demo if ready

**MVP Deliverables**:
- ✅ Chat messages work without "Failed to fetch" errors
- ✅ No AttributeError exceptions in server logs
- ✅ AI responses appear correctly
- ✅ Conversation context maintained

### Incremental Delivery

1. **Foundation Ready** (Phase 1 + Phase 2):
   - Root cause validated
   - Environment confirmed correct
   - Validation: Document current error behavior

2. **MVP Ready** (Phase 3 - User Story 1):
   - Fix applied (single line change)
   - Chat functionality restored
   - Validation: Send chat message successfully

3. **Security Validated** (Phase 4 - User Story 2):
   - Authentication validation tested
   - Security scenarios handled correctly
   - Validation: All auth failures return proper status codes

4. **Database Validated** (Phase 5 - User Story 3):
   - Database configuration confirmed correct
   - Query performance validated
   - Validation: No timeout errors under load

5. **Production Ready** (Phase 6 - Polish):
   - Error logging enhanced
   - Edge cases handled
   - Validation: All quickstart examples work

### Parallel Team Strategy

With multiple developers:

1. **Team completes Phase 1 + Phase 2 together** (critical path - 30 minutes)
2. **After Foundational complete, parallelize**:
   - Developer A: User Story 1 (apply fix and test)
   - Developer B: User Story 2 (prepare security test scenarios)
   - Developer C: User Story 3 (prepare database test scenarios)
3. **Integration**: Stories integrate naturally (fix enables all testing)

**Note**: For this feature, sequential implementation (P1 → P2 → P3) is recommended since US1 must work before security/database testing makes sense.

---

## Notes

- **[P] tasks**: Different files or independent tests, can run in parallel
- **[Story] label**: Maps task to specific user story for traceability
- **Each user story is independently testable**: Validate at each checkpoint
- **No automated tests**: Specification does not request tests, manual validation via quickstart.md
- **Commit strategy**: Commit after Phase 3 (MVP), then after each subsequent phase
- **Stop at any checkpoint**: Each phase delivers working functionality
- **Minimal change**: Single-line fix (T008) is the core change, everything else is validation
- **Database**: No changes needed - configuration already correct

---

## Risk Mitigation

1. **Fix doesn't resolve issue**: Foundational phase (T004-T007) validates root cause before applying fix
2. **Security regression**: User Story 2 (T015-T022) validates all security scenarios
3. **Database timeout persists**: User Story 3 (T023-T030) validates configuration and performance
4. **New bugs introduced**: Minimal change approach reduces risk, comprehensive testing catches issues

---

**Total Tasks**: 38
- Phase 1 (Setup): 3 tasks
- Phase 2 (Foundational): 4 tasks (CRITICAL)
- Phase 3 (User Story 1 - P1): 7 tasks (MVP)
- Phase 4 (User Story 2 - P2): 8 tasks
- Phase 5 (User Story 3 - P3): 8 tasks
- Phase 6 (Polish): 8 tasks

**Parallel Opportunities**: 15 tasks marked [P] can run in parallel with other tasks

**MVP Scope**: Phase 1 + Phase 2 + Phase 3 = 14 tasks (37% of total)

**Estimated Effort**:
- MVP (Phases 1-3): 1-2 hours
- Full Implementation (All phases): 3-4 hours
- Per phase: 30-60 minutes average
