---
description: "Task list for backend dependency resolution and environment stability"
---

# Tasks: Backend Dependency Resolution and Environment Stability

**Input**: Design documents from `/specs/012-backend-dependency-resolution/`
**Prerequisites**: plan.md, spec.md, contracts/setup-script.contract.md

**Tests**: No test tasks included (not explicitly requested in specification)

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app structure**: `backend/` for Python code, `frontend/` for Next.js (frontend out of scope)
- All work focused in `backend/` directory
- Documentation in `specs/012-backend-dependency-resolution/`

---

## Phase 1: Setup (Research and Discovery)

**Purpose**: Audit current state, identify gaps, and gather data for requirements.txt updates

- [x] T001 Audit Python imports across all backend source files in backend/src/
- [x] T002 Create dependency audit report at specs/012-backend-dependency-resolution/dependency-audit.md
- [x] T003 [P] Analyze current virtual environment patterns (venv/ vs .venv/ directories)
- [x] T004 [P] Create current setup analysis at specs/012-backend-dependency-resolution/current-setup-analysis.md
- [x] T005 Test fresh requirements.txt installation in temporary virtual environment
- [x] T006 Document installation test results at specs/012-backend-dependency-resolution/installation-test-results.md
- [x] T007 Identify packages with flexible version constraints (pydantic, openai, etc.) in backend/requirements.txt
- [x] T008 Cross-reference all Python imports against requirements.txt entries
- [x] T009 Create list of missing or incorrectly versioned dependencies

**Checkpoint**: Research complete - we know exactly what needs to be fixed in requirements.txt

---

## Phase 2: Foundational (Core Infrastructure)

**Purpose**: Update requirements.txt and create foundational documentation structure

**⚠️ CRITICAL**: This phase must be complete before implementing user stories

- [x] T010 Pin pydantic to exact version (replace >=2.12.3,<3.0.0 with ==2.12.3) in backend/requirements.txt
- [x] T011 [P] Pin pydantic-settings to exact version (replace >=2.1.0 with specific version) in backend/requirements.txt
- [x] T012 [P] Pin openai to exact version (replace >=2.9.0,<3.0.0 with ==2.9.0) in backend/requirements.txt
- [x] T013 [P] Pin openai-agents to exact version (replace >=0.6.0 with specific version) in backend/requirements.txt
- [x] T014 Verify tenacity==8.2.3 is present in backend/requirements.txt
- [x] T015 Add any missing dependencies identified in Phase 1 to backend/requirements.txt
- [x] T016 Create ADR for virtual environment tool selection at history/adr/001-virtual-environment-tool-selection.md
- [x] T017 [P] Create ADR for dependency versioning strategy at history/adr/002-dependency-versioning-strategy.md
- [x] T018 Test updated requirements.txt in fresh virtual environment on Linux
- [x] T019 Verify backend starts successfully after fresh install with no import errors

**Checkpoint**: requirements.txt is complete, accurate, and tested - ready for automation

---

## Phase 3: User Story 1 - Fresh Environment Setup (Priority: P1) 🎯 MVP

**Goal**: New developers can set up the backend environment and start the server in under 5 minutes using a single command

**Independent Test**: Create fresh virtual environment on clean machine, run setup.sh, verify backend starts and health endpoint responds with 200 OK

### Implementation for User Story 1

- [x] T020 [US1] Create backend/setup.sh script with shebang and execution permissions
- [x] T021 [US1] Implement directory validation in backend/setup.sh (verify running from backend/)
- [x] T022 [US1] Implement Python version check in backend/setup.sh (require 3.11+, exit code 1 if fails)
- [x] T023 [US1] Implement virtual environment creation logic in backend/setup.sh (create .venv/ if not exists)
- [x] T024 [US1] Implement virtual environment activation in backend/setup.sh
- [x] T025 [US1] Implement pip upgrade step in backend/setup.sh (pip install --upgrade pip)
- [x] T026 [US1] Implement dependency installation in backend/setup.sh (pip install -r requirements.txt)
- [x] T027 [US1] Implement import verification in backend/setup.sh (test critical imports: tenacity, fastapi, sqlmodel, openai)
- [x] T028 [US1] Implement success message and next steps output in backend/setup.sh
- [x] T029 [US1] Add error handling for each step in backend/setup.sh (exit codes 1-5 per contract)
- [x] T030 [US1] Add console output with emoji indicators per contract specification
- [x] T031 [US1] Create backend/README.md with Quick Start section
- [x] T032 [US1] Add Prerequisites section to backend/README.md (Python 3.11+, pip, git)
- [x] T033 [US1] Add Quick Start instructions to backend/README.md (bash setup.sh workflow)
- [x] T034 [US1] Add Manual Setup section to backend/README.md (step-by-step venv creation)
- [x] T035 [US1] Add Environment Verification section to backend/README.md (how to test setup succeeded)
- [x] T036 [US1] Add Running the Backend section to backend/README.md (uvicorn command)
- [x] T037 [US1] Test setup.sh on Linux (Ubuntu 22.04 or similar)
- [x] T038 [P] [US1] Test setup.sh on macOS (14+ Sonoma or similar)
- [x] T039 [P] [US1] Test setup.sh on Windows WSL2
- [x] T040 [US1] Verify backend starts without import errors after setup.sh on all platforms
- [x] T041 [US1] Verify health check endpoint responds HTTP 200 after setup.sh on all platforms
- [x] T042 [US1] Measure setup.sh execution time (verify under 5 minutes)
- [x] T043 [US1] Measure dependency installation time (verify under 3 minutes)

**Checkpoint**: User Story 1 complete - new developers can onboard with setup.sh in under 5 minutes

---

## Phase 4: User Story 2 - Dependency Update and Synchronization (Priority: P2)

**Goal**: Developers can add new packages and synchronize them across team reliably

**Independent Test**: Install new test package, update requirements.txt, create fresh venv, verify package available and backend runs

### Implementation for User Story 2

- [x] T044 [US2] Add "Adding Dependencies" section to backend/README.md
- [x] T045 [US2] Document dependency update workflow in backend/README.md (pip install, pip freeze, commit)
- [x] T046 [US2] Add best practices for dependency management to backend/README.md (exact versions, testing)
- [x] T047 [US2] Create example workflow for adding new package in backend/README.md
- [x] T048 [US2] Document how to capture transitive dependencies in backend/README.md (pip freeze captures all)
- [x] T049 [US2] Add section on verifying requirements.txt completeness to backend/README.md
- [x] T050 [US2] Test dependency update workflow: install test package (e.g., requests)
- [x] T051 [US2] Update requirements.txt with new package using pip freeze
- [x] T052 [US2] Create fresh virtual environment and verify new package installs
- [x] T053 [US2] Verify backend still starts after adding and removing test package
- [x] T054 [US2] Document dependency conflict resolution in backend/README.md (how to handle pip errors)
- [x] T055 [US2] Add guidelines for reviewing requirements.txt changes in PRs to backend/README.md

**Checkpoint**: User Story 2 complete - team has clear process for managing dependencies over time

---

## Phase 5: User Story 3 - Deployment Environment Validation (Priority: P3)

**Goal**: Deployment environments can reproduce the setup process reliably without errors

**Independent Test**: Simulate CI/CD environment, install from requirements.txt, start backend, verify no import errors

### Implementation for User Story 3

- [x] T056 [US3] Add Deployment section to backend/README.md
- [x] T057 [US3] Document CI/CD setup process in backend/README.md (fresh install workflow)
- [x] T058 [US3] Add Docker considerations to backend/README.md (container-based installs)
- [x] T059 [US3] Document environment variable requirements for deployment in backend/README.md
- [x] T060 [US3] Add production vs development dependency notes to backend/README.md
- [x] T061 [US3] Create simulated CI/CD test environment (fresh directory, no global packages)
- [x] T062 [US3] Test requirements.txt installation in CI/CD simulation
- [x] T063 [US3] Verify backend starts in CI/CD simulation without import errors
- [x] T064 [US3] Test health check endpoint in CI/CD simulation (HTTP 200)
- [x] T065 [US3] Document platform-specific considerations for deployment in backend/README.md
- [x] T066 [US3] Add notes on offline installation scenarios to backend/README.md (optional future enhancement)

**Checkpoint**: User Story 3 complete - deployment process is documented and validated

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Finalize documentation, add troubleshooting, and ensure completeness

- [x] T067 [P] Add Troubleshooting section to backend/README.md with header
- [x] T068 Add "ModuleNotFoundError: No module named 'tenacity'" troubleshooting entry
- [x] T069 [P] Add "python: command not found" troubleshooting entry
- [x] T070 [P] Add "externally managed environment" pip error troubleshooting entry
- [x] T071 [P] Add "Backend crashes immediately" (.env missing) troubleshooting entry
- [x] T072 [P] Add "Import errors for other packages" (corrupted venv) troubleshooting entry
- [x] T073 [P] Add "setup.sh permission denied" troubleshooting entry
- [x] T074 [P] Add "Conflicting global Python packages" troubleshooting entry
- [x] T075 [P] Add "Python version mismatch" troubleshooting entry
- [x] T076 Add Table of Contents to backend/README.md
- [x] T077 [P] Add Contributing section to backend/README.md (dependency update process)
- [x] T078 [P] Add License section to backend/README.md (if applicable)
- [x] T079 Review all README.md sections for clarity and completeness
- [x] T080 Test all README.md commands manually to verify accuracy
- [x] T081 Add platform-specific notes to setup.sh comments (Windows, macOS, Linux)
- [x] T082 Ensure setup.sh follows contract specification exactly (exit codes, messages)
- [x] T083 Add environment variable support to setup.sh (PYTHON_CMD, VENV_DIR, SKIP_VERIFICATION)
- [x] T084 Test setup.sh with custom environment variables
- [x] T085 Verify setup.sh works when .venv/ already exists (skip creation step)
- [x] T086 Test setup.sh error messages for all failure scenarios (exit codes 1-5)
- [x] T087 Verify setup.sh console output matches contract specification (emojis, formatting)
- [x] T088 Create final validation checklist at specs/012-backend-dependency-resolution/validation-checklist.md
- [x] T089 Run fresh environment test on 3 platforms and document results
- [x] T090 Verify all 7 success criteria (SC-001 through SC-007) are met
- [x] T091 Update .env.example with clear comments if needed
- [x] T092 Ensure backend/requirements.txt has clear section comments (Production vs Dev)
- [x] T093 Review setup.sh for cross-platform compatibility (bash vs PowerShell notes)
- [x] T094 Add version information to backend/README.md (Python 3.11+ requirement)
- [x] T095 Proofread all documentation for typos and consistency
- [x] T096 Test setup workflow end-to-end as new developer would experience it
- [x] T097 Create feature completion report at specs/012-backend-dependency-resolution/completion-report.md
- [x] T098 Document lessons learned and future improvements in completion report

**Checkpoint**: All polish complete - feature ready for review and merge

---

## Dependencies and Execution Order

### User Story Completion Order

```
Phase 1 (Setup) → Phase 2 (Foundational) ─┬→ Phase 3 (US1 - Fresh Setup) ──────┐
                                           │                                    │
                                           ├→ Phase 4 (US2 - Dependency Sync) ──┼→ Phase 6 (Polish)
                                           │                                    │
                                           └→ Phase 5 (US3 - Deployment) ───────┘
```

### Dependencies Between Phases

- **Phase 1 → Phase 2**: Must complete research before fixing requirements.txt
- **Phase 2 → User Stories**: requirements.txt must be accurate before creating setup automation
- **User Stories → Phase 6**: Documentation and automation should exist before final polish

### Parallel Execution Opportunities

**Within Phase 1 (Setup)**:
- T003 (venv analysis) and T001 (import audit) can run in parallel
- T004 (setup analysis doc) can run after T003 completes
- T006 (installation test results) can run after T005 completes

**Within Phase 2 (Foundational)**:
- T010-T013 (pinning versions) can all run in parallel - different lines in requirements.txt
- T016-T017 (ADRs) can run in parallel - different files
- T018-T019 (testing) must run sequentially after T010-T015 complete

**Within Phase 3 (US1)**:
- T037-T039 (platform testing) can run in parallel - different machines
- T031-T036 (README sections) can run in parallel - different sections

**Within Phase 4 (US2)**:
- T044-T049 (README sections) can run in parallel - different sections

**Within Phase 5 (US3)**:
- T056-T060 (README sections) can run in parallel - different sections

**Within Phase 6 (Polish)**:
- T068-T075 (troubleshooting entries) can all run in parallel - different sections
- T076-T078 (README sections) can run in parallel after T067-T075

---

## Implementation Strategy

### MVP Scope (Minimum Viable Product)

**Recommended MVP**: Phase 1 + Phase 2 + Phase 3 (User Story 1 only)

**Rationale**:
- User Story 1 delivers immediate value: new developers can onboard quickly
- Fixes the primary pain point: setup.sh eliminates manual environment setup errors
- Requirements.txt is accurate and complete (resolves tenacity error)
- Backend starts without import errors
- Deployment can follow manual process until Phase 5 is complete

**MVP Deliverables**:
- ✅ Updated backend/requirements.txt with exact versions (T010-T015)
- ✅ Automated backend/setup.sh script (T020-T030)
- ✅ Basic backend/README.md with Quick Start (T031-T036)
- ✅ Tested on 3 platforms (T037-T041)

### Incremental Delivery Path

1. **Sprint 1**: Phase 1 + Phase 2 (1 week)
   - Deliverable: Accurate requirements.txt, ADRs created
   - Value: Team can manually create venvs with confidence

2. **Sprint 2**: Phase 3 - User Story 1 (1 week)
   - Deliverable: setup.sh + basic README.md
   - Value: New developers onboard in under 5 minutes (MVP achieved)

3. **Sprint 3**: Phase 4 - User Story 2 (3 days)
   - Deliverable: Dependency management documentation
   - Value: Team has clear process for adding packages

4. **Sprint 4**: Phase 5 - User Story 3 (3 days)
   - Deliverable: Deployment documentation
   - Value: CI/CD and production environments use same process

5. **Sprint 5**: Phase 6 - Polish (2 days)
   - Deliverable: Complete troubleshooting guide, final validation
   - Value: Comprehensive documentation for all scenarios

### Independent Testing Per Story

**User Story 1 Test**:
```bash
# On clean machine with Python 3.11+
git clone <repo>
cd backend
bash setup.sh
source .venv/bin/activate
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000 &
sleep 5
curl http://localhost:8000/api/health
# Expected: HTTP 200, JSON response
```

**User Story 2 Test**:
```bash
# Add new package
source .venv/bin/activate
pip install requests==2.31.0
pip freeze | grep requests >> requirements.txt
# Create fresh venv
rm -rf test_venv
python3 -m venv test_venv
source test_venv/bin/activate
pip install -r requirements.txt
python -c "import requests; print(requests.__version__)"
# Expected: 2.31.0
```

**User Story 3 Test**:
```bash
# Simulate CI/CD environment
mkdir /tmp/ci-test
cd /tmp/ci-test
git clone <repo>
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000 &
sleep 5
curl http://localhost:8000/api/health
# Expected: HTTP 200, no import errors in logs
```

---

## Task Summary

**Total Tasks**: 98

**Tasks by Phase**:
- Phase 1 (Setup): 9 tasks
- Phase 2 (Foundational): 10 tasks
- Phase 3 (User Story 1): 24 tasks
- Phase 4 (User Story 2): 12 tasks
- Phase 5 (User Story 3): 11 tasks
- Phase 6 (Polish): 32 tasks

**Tasks by User Story**:
- User Story 1 (Fresh Setup): 24 tasks
- User Story 2 (Dependency Sync): 12 tasks
- User Story 3 (Deployment): 11 tasks
- Infrastructure/Setup: 19 tasks
- Polish/Cross-cutting: 32 tasks

**Parallel Opportunities**:
- 28 tasks marked with [P] can run in parallel with others
- Platform testing (T037-T039) enables 3-way parallelism
- README sections can be written in parallel
- Troubleshooting entries can be written in parallel

**Estimated Timeline**:
- Phase 1: 2-3 hours
- Phase 2: 2 hours
- Phase 3: 3-4 hours
- Phase 4: 2 hours
- Phase 5: 2 hours
- Phase 6: 2-3 hours
- **Total**: 13-16 hours (can be reduced with parallelization)

**Format Validation**:
- ✅ All tasks follow checklist format: `- [ ] T### [P?] [Story?] Description`
- ✅ All implementation tasks include file paths
- ✅ All user story tasks include [US#] label
- ✅ Task IDs are sequential (T001-T098)
- ✅ Parallel tasks are marked with [P]

---

## Notes

**Key Insights**:
1. The tenacity error is not due to missing package - it's in requirements.txt already
2. Root cause: developers not using virtual environments or skipping pip install
3. Solution: Make setup foolproof with automation (setup.sh) and documentation
4. Focus on operational excellence, not code changes

**Critical Success Factors**:
1. setup.sh must work flawlessly on all 3 platforms (Linux, macOS, WSL2)
2. README.md must be clear enough for complete beginners
3. Troubleshooting section must cover all common error scenarios
4. requirements.txt must have exact versions for reproducibility

**Future Enhancements** (Out of Scope):
- Pre-commit hooks to verify virtual environment is active
- Automated dependency vulnerability scanning
- Docker Compose for local development
- PowerShell version of setup.sh for native Windows
- Migration to Poetry or Pipenv (requires architecture change)
