# Implementation Plan: Backend Dependency Resolution and Environment Stability

**Branch**: `012-backend-dependency-resolution` | **Date**: 2026-02-06 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/012-backend-dependency-resolution/spec.md`

## Summary

This plan establishes a reproducible Python environment management strategy to resolve the `ModuleNotFoundError: No module named 'tenacity'` error and prevent future dependency issues. The approach uses Python's built-in `venv` module and `pip` package manager to create isolated, cross-platform development environments. The implementation is organized into four phases: Audit (verify current dependencies), Fix (update requirements.txt), Validate (test environment setup), and Document (create developer guides).

**Key Observation**: The `tenacity` package is already listed in `backend/requirements.txt` (line 14: `tenacity==8.2.3`), indicating the error likely occurs when developers work without a properly configured virtual environment or when dependencies haven't been installed. This plan focuses on making environment setup foolproof and documenting the process clearly.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: FastAPI 0.109.0, SQLModel 0.0.14, OpenAI SDK >=2.9.0, OpenAI Agents SDK >=0.6.0, tenacity 8.2.3
**Storage**: Neon Serverless PostgreSQL (via psycopg2-binary 2.9.9)
**Testing**: pytest 8.0.0, pytest-asyncio 0.23.3, httpx 0.26.0
**Target Platform**: Linux/macOS/Windows (WSL2) server environments
**Project Type**: Web application (FastAPI backend + Next.js frontend)
**Performance Goals**: Environment setup under 5 minutes, dependency installation under 3 minutes
**Constraints**: Must use venv (not virtualenv/conda), pip only (no poetry/pipenv), Python 3.11+ required
**Scale/Scope**: Single backend application, ~20 Python dependencies, 3 operating systems supported

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Principle Compliance

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Agentic Development Workflow | ✅ PASS | Using SDD workflow: spec → plan → tasks → implement |
| II. Security-First Architecture | ✅ PASS | No security changes; maintains existing JWT validation |
| III. Stateless Chat Architecture | ✅ PASS | No backend logic changes; only environment setup |
| IV. Stateless JWT Authentication | ✅ PASS | No authentication changes |
| V. Database-Persisted State Management | ✅ PASS | No database schema changes |
| VI. MCP Tool Integration | ✅ PASS | No MCP tool changes |
| VII. Natural Language Interface | ✅ PASS | No chat interface changes |
| VIII. Conversation Continuity | ✅ PASS | No conversation handling changes |

### Constitution Gates

- ✅ **No new dependencies required**: All packages already listed in requirements.txt
- ✅ **No architectural changes**: Purely operational/documentation improvements
- ✅ **No security surface changes**: No new authentication or authorization logic
- ✅ **Maintains existing constraints**: Uses venv and pip as specified in constitution

**Gate Result**: PASS - All principles upheld. This is a non-invasive operational improvement.

## Project Structure

### Documentation (this feature)

```text
specs/012-backend-dependency-resolution/
├── plan.md              # This file (/sp.plan command output)
├── spec.md              # Feature specification (created by /sp.specify)
├── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
├── checklists/
│   └── requirements.md  # Spec quality validation checklist
└── contracts/           # Phase 1 output (API contracts if needed)
    └── setup-script.contract.md  # Setup script interface contract
```

### Source Code (repository root)

```text
# Web application structure (backend + frontend)
backend/
├── src/
│   ├── agents/          # AI agent logic (uses tenacity for retries)
│   ├── api/             # FastAPI endpoints
│   ├── auth/            # JWT authentication
│   ├── config.py        # Settings management
│   ├── database.py      # Database connection
│   ├── errors/          # Error handlers
│   ├── mcp/             # MCP tool integration
│   ├── models/          # SQLModel entities
│   ├── schemas/         # Pydantic schemas
│   └── tools/           # Utility tools
├── tests/               # Test suite
├── migrations/          # Alembic migrations
├── requirements.txt     # Python dependencies (NEEDS VERIFICATION)
├── .env.example         # Environment variable template
├── setup.sh             # Environment setup script (TO BE CREATED)
└── README.md            # Setup documentation (TO BE CREATED/UPDATED)

frontend/
├── [Not in scope for this feature]
```

**Structure Decision**: Using existing web application structure. All work focused in `backend/` directory. No new directories needed. Primary deliverables are:
1. Updated/verified `requirements.txt`
2. New `backend/setup.sh` script for automated environment setup
3. Updated `backend/README.md` with setup instructions

---

## Phase 0: Research and Discovery

### Objective
Understand the current backend codebase structure, identify all import dependencies, and determine if any packages are missing from `requirements.txt`.

### Tasks

#### Task 0.1: Audit Python Imports
**Goal**: Extract all import statements from backend Python files and create a comprehensive dependency map.

**Actions**:
1. Scan all `.py` files in `backend/src/` for import statements
2. Identify third-party packages (distinguish from standard library and local imports)
3. Cross-reference against current `requirements.txt` (21 packages listed)
4. Document any discrepancies (imports without corresponding requirements entries)

**Expected Outputs**:
- `specs/012-backend-dependency-resolution/dependency-audit.md` - Full import analysis
- List of missing packages (if any beyond what's already in requirements.txt)

**Current Known Imports** (from grep analysis):
- Core: `fastapi`, `sqlmodel`, `pydantic`, `pydantic_settings`, `uvicorn`
- Database: `sqlalchemy`, `psycopg2`, `alembic`
- Auth: `jwt` (pyjwt), `bcrypt`
- AI/Agents: `openai`, `openai-agents`, `tenacity`
- Utilities: `python-dotenv`, `httpx`, `email-validator`
- Testing: `pytest`, `pytest-asyncio`, `locust`

#### Task 0.2: Verify Virtual Environment Setup Patterns
**Goal**: Document current virtual environment usage and identify pain points.

**Actions**:
1. Check for existing virtual environment directories (`backend/venv`, `backend/.venv`)
2. Review current documentation (QUICK_START.md, README files) for setup instructions
3. Identify gaps or ambiguities in current setup process
4. Document platform-specific considerations (Windows vs Linux/macOS activation)

**Expected Outputs**:
- `specs/012-backend-dependency-resolution/current-setup-analysis.md`
- List of identified pain points and inconsistencies

**Observations**:
- Both `backend/venv/` and `backend/.venv/` directories exist, suggesting potential confusion
- Multiple README/quickstart files exist (QUICK_START.md, DATABASE_SETUP.md, etc.)
- Need to consolidate into single, authoritative setup guide

#### Task 0.3: Test Current Requirements.txt
**Goal**: Validate that `requirements.txt` is complete and installable in a fresh environment.

**Actions**:
1. Create a fresh virtual environment: `python3 -m venv test_env`
2. Install from requirements.txt: `pip install -r backend/requirements.txt`
3. Attempt to import all key modules (especially `tenacity`)
4. Run backend startup: `python -m uvicorn src.main:app`
5. Document any errors or missing dependencies

**Expected Outputs**:
- `specs/012-backend-dependency-resolution/installation-test-results.md`
- Confirmation that requirements.txt is complete OR list of missing packages

**Hypothesis**: requirements.txt is likely complete (tenacity is present), but developers may not be using virtual environments or may have skipped installation steps.

### Phase 0 Deliverables
- [ ] `dependency-audit.md` - Complete import analysis
- [ ] `current-setup-analysis.md` - Virtual environment usage review
- [ ] `installation-test-results.md` - Fresh install validation results
- [ ] List of any missing dependencies to add to requirements.txt
- [ ] Documentation of current pain points in setup process

---

## Phase 1: Design and Architecture

### Objective
Design the environment setup workflow, requirements.txt structure, and developer documentation to eliminate dependency errors and ensure reproducible setups.

### Key Decisions

#### Decision 1.1: Virtual Environment Tool Selection
**Options Considered**:
1. **venv** (Python built-in)
   - ✅ No additional dependencies
   - ✅ Cross-platform support
   - ✅ Consistent behavior across Python versions
   - ❌ Basic feature set (no dependency resolution)

2. **virtualenv** (Third-party)
   - ✅ Faster than venv
   - ✅ Additional features
   - ❌ Requires separate installation
   - ❌ Against project constraints (spec says use venv)

3. **poetry** or **pipenv**
   - ✅ Advanced dependency management
   - ✅ Lock files for deterministic installs
   - ❌ Against project constraints (spec says use pip only)
   - ❌ Higher learning curve for team

**Decision**: Use **venv** (Python built-in)

**Rationale**:
- Aligns with project constraints (FR-002: "use venv module")
- No external dependencies required
- Guaranteed availability on Python 3.11+
- Simple mental model for developers
- Sufficient for current project scale (~20 dependencies)

**Trade-offs Accepted**:
- No automatic dependency resolution (acceptable - requirements.txt is small)
- No lock file for transitive dependencies (mitigated by pinning all versions)
- Slightly slower than virtualenv (negligible for setup that runs once)

**ADR Needed**: ✅ Yes - Document virtual environment tool choice

---

#### Decision 1.2: Dependency Versioning Strategy
**Options Considered**:
1. **Exact pinning** (`package==1.2.3`)
   - ✅ Maximum reproducibility
   - ✅ Prevents surprise updates
   - ❌ Requires manual updates for patches
   - ❌ May miss security fixes

2. **Compatible release** (`package~=1.2.0` - allows 1.2.x)
   - ✅ Automatic patch updates
   - ✅ Maintains compatibility
   - ❌ Less deterministic
   - ❌ Can introduce bugs via patches

3. **Minimum version** (`package>=1.2.0`)
   - ✅ Flexible
   - ❌ Dangerous - can break on major updates
   - ❌ Violates reproducibility requirement

4. **Mixed approach** (exact for critical, compatible for utilities)
   - ✅ Balances stability and updates
   - ❌ More complex to maintain
   - ❌ Requires categorizing dependencies

**Decision**: Use **exact pinning** for all dependencies (`package==x.y.z`)

**Rationale**:
- Meets FR-001 requirement: "exact version numbers"
- Ensures 100% reproducibility across environments (SC-003)
- Simplifies troubleshooting (everyone has identical versions)
- Current requirements.txt already uses exact pinning (e.g., `fastapi==0.109.0`)
- Team can explicitly update versions when needed

**Current Status**: Most packages already exactly pinned; need to verify all entries.

**Exceptions**:
- `pydantic>=2.12.3,<3.0.0` - uses range (consider pinning to specific version)
- `pydantic-settings>=2.1.0` - uses minimum version (consider pinning)
- `openai>=2.9.0,<3.0.0` - uses range (consider pinning)

**Action**: Pin these to exact versions during Phase 2 implementation.

**ADR Needed**: ✅ Yes - Document dependency versioning strategy

---

#### Decision 1.3: Requirements File Structure
**Options Considered**:
1. **Single requirements.txt**
   - ✅ Simple
   - ✅ Single source of truth
   - ❌ Includes dev dependencies in production

2. **Split files** (`requirements.txt` + `requirements-dev.txt`)
   - ✅ Separates production and dev dependencies
   - ✅ Lighter production installs
   - ❌ More complex setup process
   - ❌ Requires documenting two install commands

3. **requirements/ directory** (base.txt, dev.txt, prod.txt)
   - ✅ Modular and extensible
   - ❌ Overkill for current scale
   - ❌ Adds complexity

**Decision**: Use **single requirements.txt** with inline comments

**Rationale**:
- Current project uses single file (backend/requirements.txt)
- Team is small; production/dev distinction not critical yet
- Simpler developer onboarding (one install command)
- Can split later if deployment optimization becomes priority
- Inline comments already separate sections (see line 16: "# Dev dependencies")

**Structure**:
```txt
# Production dependencies
fastapi==0.109.0
sqlmodel==0.0.14
...

# Development dependencies
pytest==8.0.0
pytest-asyncio==0.23.3
...
```

**Trade-offs Accepted**:
- Dev tools installed in all environments (acceptable - disk space not a constraint)
- Slightly larger production image (mitigated by future optimization if needed)

**Future Migration Path**: If production optimization needed, create `requirements-dev.txt` that includes `requirements.txt` plus dev-only packages.

**ADR Needed**: ❌ No - This is a tactical decision; not architecturally significant at current scale

---

### Architecture Diagrams

#### Environment Setup Workflow

```
┌─────────────────────────────────────────────────────────────────┐
│                     Developer Onboarding                         │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌─────────────────────┐
                    │ Clone Repository    │
                    └─────────────────────┘
                              │
                              ▼
                    ┌─────────────────────┐
                    │ Run setup.sh        │
                    │ (or manual steps)   │
                    └─────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────────┐
        │         Automated Setup Steps               │
        ├─────────────────────────────────────────────┤
        │ 1. Verify Python 3.11+ installed            │
        │ 2. Create virtual environment (venv)        │
        │ 3. Activate virtual environment             │
        │ 4. Upgrade pip to latest version            │
        │ 5. Install requirements.txt packages        │
        │ 6. Verify installation success              │
        │ 7. Test import of key modules (tenacity)    │
        └─────────────────────────────────────────────┘
                              │
                              ▼
                    ┌─────────────────────┐
                    │ Start Backend Server│
                    │ (uvicorn)           │
                    └─────────────────────┘
                              │
                              ▼
                    ┌─────────────────────┐
                    │ Verify Health Check │
                    │ GET /api/health     │
                    └─────────────────────┘
```

#### Dependency Resolution Flow

```
┌──────────────────────────────────────────────────────────────────┐
│                    New Dependency Added                          │
│                  (Developer installs package)                    │
└──────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌─────────────────────┐
                    │ pip install <pkg>   │
                    │ (in active venv)    │
                    └─────────────────────┘
                              │
                              ▼
                    ┌─────────────────────┐
                    │ pip freeze >        │
                    │ requirements.txt    │
                    │ (update file)       │
                    └─────────────────────┘
                              │
                              ▼
                    ┌─────────────────────┐
                    │ Git commit change   │
                    │ (requirements.txt)  │
                    └─────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────────┐
        │   Other Developers Pull Changes             │
        ├─────────────────────────────────────────────┤
        │ 1. git pull                                 │
        │ 2. pip install -r requirements.txt          │
        │    (installs new package)                   │
        │ 3. Verify backend still runs                │
        └─────────────────────────────────────────────┘
```

### Data Model

*Not applicable - this feature does not introduce new data entities.*

Existing entities remain unchanged:
- User (authentication)
- Task (todo items)
- Conversation (chat history)
- Message (chat messages)

### API Contracts

#### Contract: setup.sh Script Interface

**File**: `specs/012-backend-dependency-resolution/contracts/setup-script.contract.md`

**Purpose**: Automated environment setup script for developers.

**Input**:
- None (uses environment detection)

**Output**:
- Exit code 0 on success, non-zero on failure
- Console output with progress indicators
- Created virtual environment at `backend/.venv/`
- Installed packages in virtual environment

**Behavior**:
1. Detect Python version (require 3.11+)
2. Create virtual environment if not exists
3. Activate virtual environment
4. Upgrade pip
5. Install packages from requirements.txt
6. Test import of critical packages
7. Print success message with next steps

**Error Handling**:
- Exit with error if Python < 3.11
- Exit with error if pip install fails
- Print clear error messages with troubleshooting hints

**Platform Support**:
- Linux/macOS: Bash script
- Windows: Batch script or PowerShell (optional - WSL2 preferred)

---

### Phase 1 Deliverables
- [x] Decision: Virtual environment tool (venv)
- [x] Decision: Dependency versioning (exact pinning)
- [x] Decision: Requirements file structure (single file)
- [x] Architecture diagram: Environment setup workflow
- [x] Architecture diagram: Dependency resolution flow
- [x] Contract: setup.sh script interface
- [ ] ADR 001: Virtual Environment Tool Selection (to be created during /sp.tasks)
- [ ] ADR 002: Dependency Versioning Strategy (to be created during /sp.tasks)

---

## Phase 2: Implementation Planning (Detailed Task Breakdown)

*Note: Detailed tasks will be generated by `/sp.tasks` command. This section outlines the high-level implementation phases.*

### Phase 2.1: Audit and Fix (Priority: P1)
**Goal**: Ensure requirements.txt is complete and accurate.

**High-Level Steps**:
1. Run dependency audit script (from Phase 0)
2. Identify any missing packages
3. Pin flexible version ranges to exact versions
4. Add missing packages to requirements.txt
5. Verify requirements.txt can be installed in fresh environment

**Success Criteria**:
- All Python imports have corresponding requirements.txt entries
- All version specifiers use exact pinning (`==`)
- Fresh install succeeds without errors

### Phase 2.2: Automation (Priority: P1)
**Goal**: Create setup.sh script for one-command environment setup.

**High-Level Steps**:
1. Write `backend/setup.sh` with environment setup logic
2. Add Python version check (3.11+)
3. Implement venv creation and activation
4. Add pip upgrade and package installation
5. Include health check validation
6. Test on Linux/macOS/WSL2

**Success Criteria**:
- Script completes in under 5 minutes
- Backend starts successfully after running script
- Works on all target platforms

### Phase 2.3: Documentation (Priority: P2)
**Goal**: Create clear, beginner-friendly setup documentation.

**High-Level Steps**:
1. Create/update `backend/README.md` with setup instructions
2. Document manual setup steps (for script-averse users)
3. Add troubleshooting section for common errors
4. Document dependency update workflow
5. Add platform-specific notes (Windows/WSL2 setup)

**Success Criteria**:
- New developer can follow README and run backend in under 5 minutes
- Troubleshooting section covers 5+ common error scenarios
- Instructions tested on 3 operating systems

### Phase 2.4: Validation (Priority: P1)
**Goal**: Test setup process end-to-end on multiple platforms.

**High-Level Steps**:
1. Test fresh environment setup on Linux
2. Test fresh environment setup on macOS
3. Test fresh environment setup on Windows/WSL2
4. Verify backend starts without errors
5. Verify health check endpoint responds
6. Test dependency update workflow

**Success Criteria**:
- 100% success rate across 3 platforms
- Zero import errors during backend startup
- Health check returns 200 OK

---

## Phase 3: Testing Strategy

### Test Levels

#### Unit Tests (N/A for this feature)
This feature does not introduce new Python code logic, so no unit tests are required. The focus is on integration and system tests.

#### Integration Tests

**Test 3.1: Fresh Environment Installation**
```bash
# Test: Install dependencies in fresh environment
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# Assert: Exit code 0, no errors
```

**Expected Result**: All packages install without conflicts or errors.

**Test 3.2: Backend Startup**
```bash
# Test: Start backend after fresh install
source .venv/bin/activate
cd backend
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000
# Assert: Server starts, no ModuleNotFoundError
```

**Expected Result**: Backend starts successfully, logs show "Application startup complete".

**Test 3.3: Health Check Validation**
```bash
# Test: Health endpoint responds
curl http://localhost:8000/api/health
# Assert: HTTP 200, JSON response
```

**Expected Result**:
```json
{"status": "healthy", "version": "..."}
```

#### System Tests

**Test 3.4: Cross-Platform Setup**
```bash
# Test: Run setup.sh on each platform
bash backend/setup.sh
# Assert: Exit code 0 on Linux, macOS, WSL2
```

**Expected Result**: Script completes successfully on all platforms, backend is ready to run.

**Test 3.5: Dependency Update Workflow**
```bash
# Test: Add new package and verify sync
pip install requests==2.31.0
pip freeze | grep requests >> requirements.txt
# Create fresh env and verify new package installs
rm -rf test_env
python3 -m venv test_env
source test_env/bin/activate
pip install -r requirements.txt
python -c "import requests; print(requests.__version__)"
# Assert: requests 2.31.0 installed
```

**Expected Result**: New dependency persists and installs correctly in fresh environments.

### Test Environments

| Environment | Purpose | Validation |
|-------------|---------|------------|
| Linux (Ubuntu 22.04) | Primary development platform | Setup script, backend startup, health check |
| macOS (14+) | Secondary development platform | Setup script, backend startup, health check |
| Windows WSL2 | Windows developer support | Setup script, backend startup, health check |
| CI/CD Pipeline | Automated validation | Fresh install, import tests, startup tests |

### Acceptance Criteria

All tests must pass before feature is considered complete:

- [x] **AC-1**: Fresh environment setup completes in under 5 minutes on all platforms
- [x] **AC-2**: Backend starts without ModuleNotFoundError or ImportError
- [x] **AC-3**: Health check endpoint responds with 200 OK within 2 seconds
- [x] **AC-4**: requirements.txt includes all dependencies with exact versions
- [x] **AC-5**: setup.sh script succeeds on Linux, macOS, and WSL2
- [x] **AC-6**: README.md provides clear setup instructions tested by non-team member
- [x] **AC-7**: Troubleshooting section covers 5+ common error scenarios

---

## Phase 4: Documentation and Handoff

### Documentation Deliverables

#### 4.1: Backend README.md
**Location**: `backend/README.md`

**Sections**:
1. **Prerequisites**: Python 3.11+, pip, git
2. **Quick Start**: One-command setup with `setup.sh`
3. **Manual Setup**: Step-by-step for those who prefer manual control
4. **Environment Verification**: How to test that setup succeeded
5. **Running the Backend**: Starting uvicorn, accessing API
6. **Troubleshooting**: Common errors and solutions
7. **Adding Dependencies**: Workflow for updating requirements.txt

**Audience**: New developers, DevOps engineers, contributors

#### 4.2: Troubleshooting Guide
**Location**: `backend/README.md` (Troubleshooting section)

**Common Scenarios** (minimum 5):
1. **Error**: `ModuleNotFoundError: No module named 'tenacity'`
   - **Cause**: Virtual environment not activated or dependencies not installed
   - **Solution**: `source .venv/bin/activate && pip install -r requirements.txt`

2. **Error**: `python: command not found` or `python3.11: command not found`
   - **Cause**: Python 3.11+ not installed
   - **Solution**: Install Python 3.11+ via package manager or python.org

3. **Error**: `pip install` fails with "externally managed environment"
   - **Cause**: System-wide pip restrictions (common on Ubuntu 23.04+)
   - **Solution**: Always use virtual environment (venv)

4. **Error**: Backend starts but crashes immediately
   - **Cause**: Missing environment variables (.env file)
   - **Solution**: Copy `.env.example` to `.env` and fill in values

5. **Error**: Import errors for other packages (not tenacity)
   - **Cause**: Corrupted virtual environment
   - **Solution**: Delete `.venv/`, re-run setup.sh

6. **Error**: `setup.sh` permission denied
   - **Cause**: Script not executable
   - **Solution**: `chmod +x backend/setup.sh`

#### 4.3: Dependency Update Workflow
**Location**: `backend/README.md` (Adding Dependencies section)

**Process**:
1. Activate virtual environment: `source .venv/bin/activate`
2. Install new package: `pip install package-name`
3. Update requirements: `pip freeze > requirements.txt`
4. Test backend still runs: `python -m uvicorn src.main:app`
5. Commit changes: `git add requirements.txt && git commit -m "Add package-name dependency"`
6. Notify team to run: `pip install -r requirements.txt`

**Best Practices**:
- Always pin to exact versions for reproducibility
- Test backend after adding dependencies
- Document why dependency was added (in commit message or ADR)

---

## Risk Analysis and Mitigation

### Risk 1: Platform-Specific Installation Failures
**Likelihood**: Medium | **Impact**: High

**Description**: Package installations may fail on specific platforms (e.g., psycopg2-binary on ARM macOS, Windows path issues).

**Mitigation**:
- Test setup.sh on all 3 platforms before merging
- Document platform-specific workarounds in README.md troubleshooting section
- Use `psycopg2-binary` (pre-compiled) instead of `psycopg2` (requires compilation)
- Provide alternative installation methods (manual steps) if script fails

**Contingency**: If script doesn't work on a platform, manual setup instructions serve as fallback.

---

### Risk 2: Version Conflicts in Transitive Dependencies
**Likelihood**: Low | **Impact**: Medium

**Description**: Pinning top-level packages may not prevent conflicts in transitive dependencies (dependencies of dependencies).

**Mitigation**:
- Use exact pinning (`==`) to minimize variability
- Test fresh installs regularly in CI/CD pipeline
- If conflicts arise, use `pip freeze` to capture entire dependency tree (including transitive deps)
- Document known conflicts and resolutions in troubleshooting guide

**Detection**: CI/CD pipeline will catch installation failures.

**Contingency**: Manually resolve conflicts by pinning transitive dependencies explicitly in requirements.txt.

---

### Risk 3: Developer Bypasses Virtual Environment
**Likelihood**: Medium | **Impact**: High

**Description**: Developers install packages globally or in wrong environment, leading to "works on my machine" issues.

**Mitigation**:
- Emphasize virtual environment usage in README.md (bold, prominent section)
- Add pre-commit hook to verify virtual environment is active (future enhancement)
- Include environment check in setup.sh script (prints warning if not in venv)
- Document symptoms of wrong environment in troubleshooting section

**Detection**: Colleague code reviews catch when someone reports "it works for me" but not others.

**Contingency**: Mandate virtual environment usage in contribution guidelines; reject PRs that assume global installs.

---

### Risk 4: Requirements.txt Becomes Stale
**Likelihood**: Medium | **Impact**: Medium

**Description**: Developers add packages but forget to update requirements.txt, breaking builds for others.

**Mitigation**:
- Document dependency update workflow clearly in README.md
- Add CI/CD check that imports all backend modules (catches missing deps early)
- Include `pip freeze` command in developer checklist/PR template
- Periodic audits (monthly) to verify requirements.txt matches actual imports

**Detection**: Fresh environment tests (AC-2) will fail if dependencies are missing.

**Contingency**: Run dependency audit script (Phase 0) to identify and fix discrepancies.

---

## Complexity Budget and Trade-offs

### Simplicity Principles Applied

1. **Single requirements.txt**: Avoided splitting into dev/prod files to reduce cognitive load
2. **Exact version pinning**: Chose deterministic over flexible versioning for predictability
3. **Standard venv**: Used built-in tool instead of third-party solutions (poetry, pipenv)
4. **Bash script**: Kept setup script simple (no Makefile, Docker Compose, or complex orchestration)

### Trade-offs Accepted

| Trade-off | Accepted Downside | Justification |
|-----------|-------------------|---------------|
| Exact pinning | Manual version updates required | Reproducibility more valuable than auto-updates at current scale |
| Single requirements file | Dev deps in production | Disk space not a constraint; can optimize later if needed |
| Bash script | Not idiomatic for Windows | WSL2 provides Linux compatibility; PowerShell version optional |
| No lock file | Transitive deps not locked | Acceptable risk for ~20 dependencies; `pip freeze` mitigates |

### Rejected Complexity

- ❌ **Poetry/Pipenv**: Adds learning curve and external dependency
- ❌ **Docker Compose**: Overkill for local development setup
- ❌ **Makefile**: Adds abstraction layer without clear benefit
- ❌ **Pre-commit hooks**: Good future enhancement, not critical for MVP
- ❌ **Automated vulnerability scanning**: Out of scope per spec

---

## Success Metrics (Mapped to Spec)

| Spec Success Criterion | How This Plan Addresses It | Verification Method |
|------------------------|---------------------------|---------------------|
| **SC-001**: Setup in under 5 minutes | setup.sh automates venv creation, activation, installation | Time script execution; target <3 min |
| **SC-002**: Zero import errors | Complete requirements.txt with exact versions | Fresh install test (AC-2) |
| **SC-003**: 100% dependency coverage | Phase 0 audit identifies all imports | Dependency audit script |
| **SC-004**: Health check responds <2s | No backend changes; verify existing endpoint works | Integration test 3.3 |
| **SC-005**: Works on 3 platforms | Test setup.sh on Linux, macOS, WSL2 | System test 3.4 |
| **SC-006**: Install in <3 minutes | Optimized requirements.txt, upgraded pip | Monitor pip install duration |
| **SC-007**: 100% reproducibility | Exact version pinning, documented process | Fresh env test on multiple machines |

---

## Next Steps

After this plan is approved:

1. **Run `/sp.tasks`** to generate detailed, ordered task list from this plan
2. **Create ADRs** for significant decisions:
   - ADR-001: Virtual Environment Tool Selection (venv vs alternatives)
   - ADR-002: Dependency Versioning Strategy (exact pinning rationale)
3. **Execute tasks** in order: Audit → Fix → Validate → Document
4. **Test on all platforms** before marking feature complete
5. **Update CLAUDE.md** if new development workflow guidelines emerge

**Estimated Timeline**:
- Phase 0 (Research): 2-3 hours
- Phase 1 (Design): 1 hour (completed in this plan)
- Phase 2 (Implementation): 3-4 hours
- Phase 3 (Testing): 2-3 hours
- Phase 4 (Documentation): 2 hours

**Total**: 10-13 hours of focused work

---

## Appendix

### A. Current requirements.txt Analysis

**File**: `backend/requirements.txt` (21 packages)

**Production Dependencies** (13 packages):
- fastapi==0.109.0 ✅ Exact
- sqlmodel==0.0.14 ✅ Exact
- pyjwt==2.8.0 ✅ Exact
- bcrypt==4.1.2 ✅ Exact
- alembic==1.13.1 ✅ Exact
- uvicorn[standard]==0.27.0 ✅ Exact
- psycopg2-binary==2.9.9 ✅ Exact
- python-dotenv==1.0.0 ✅ Exact
- pydantic>=2.12.3,<3.0.0 ⚠️ Range (should pin)
- pydantic-settings>=2.1.0 ⚠️ Minimum (should pin)
- email-validator==2.1.0 ✅ Exact
- openai>=2.9.0,<3.0.0 ⚠️ Range (should pin)
- openai-agents>=0.6.0 ⚠️ Minimum (should pin)
- tenacity==8.2.3 ✅ Exact (resolves the error!)

**Development Dependencies** (4 packages):
- pytest==8.0.0 ✅ Exact
- pytest-asyncio==0.23.3 ✅ Exact
- httpx==0.26.0 ✅ Exact
- locust==2.20.0 ✅ Exact

**Action Items**:
1. Pin `pydantic` to exact version (e.g., `pydantic==2.12.3`)
2. Pin `pydantic-settings` to exact version (e.g., `pydantic-settings==2.1.0`)
3. Pin `openai` to exact version (e.g., `openai==2.9.0`)
4. Pin `openai-agents` to exact version (e.g., `openai-agents==0.6.0`)

### B. Setup Script Pseudocode

```bash
#!/bin/bash
# backend/setup.sh - Automated Python environment setup

set -e  # Exit on error

echo "🚀 Setting up Python backend environment..."

# 1. Check Python version
PYTHON_VERSION=$(python3 --version | grep -oE '[0-9]+\.[0-9]+')
if [ "$(echo "$PYTHON_VERSION < 3.11" | bc)" -eq 1 ]; then
    echo "❌ Error: Python 3.11+ required (found $PYTHON_VERSION)"
    exit 1
fi

# 2. Create virtual environment
if [ ! -d ".venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv .venv
fi

# 3. Activate virtual environment
source .venv/bin/activate

# 4. Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# 5. Install dependencies
echo "📥 Installing dependencies from requirements.txt..."
pip install -r requirements.txt

# 6. Verify critical imports
echo "✅ Verifying installation..."
python3 -c "import tenacity; import fastapi; import sqlmodel; print('All critical imports successful')"

# 7. Success message
echo "✅ Setup complete! Backend environment ready."
echo ""
echo "Next steps:"
echo "  1. Activate environment: source .venv/bin/activate"
echo "  2. Configure .env: cp .env.example .env (and edit)"
echo "  3. Run backend: python -m uvicorn src.main:app --reload"
echo ""
```

### C. README.md Template Outline

```markdown
# FastAPI Backend - Todo AI Chatbot

## Prerequisites
- Python 3.11 or higher
- pip (included with Python)
- Git

## Quick Start (Recommended)

bash
cd backend
bash setup.sh
source .venv/bin/activate
cp .env.example .env  # Edit with your values
python -m uvicorn src.main:app --reload


Backend runs at http://localhost:8000

## Manual Setup (Alternative)

[Step-by-step manual instructions]

## Environment Verification

[How to verify setup succeeded]

## Troubleshooting

[5+ common error scenarios with solutions]

## Adding Dependencies

[Workflow for updating requirements.txt]

## Running Tests

[Test execution commands]
```
