---
id: 0002
title: Backend Dependency Resolution Planning
stage: plan
date: 2026-02-06
surface: agent
model: claude-sonnet-4-5-20250929
feature: 012-backend-dependency-resolution
branch: 012-backend-dependency-resolution
user: nazimakhter
command: /sp.plan
labels: ["backend", "dependencies", "environment-setup", "venv", "pip", "architecture"]
links:
  spec: specs/012-backend-dependency-resolution/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/012-backend-dependency-resolution/plan.md
 - specs/012-backend-dependency-resolution/contracts/setup-script.contract.md
tests:
 - Fresh environment installation test (integration)
 - Backend startup test (integration)
 - Health check validation test (integration)
 - Cross-platform setup test (system)
 - Dependency update workflow test (system)
---

## Prompt

/sp.plan

Create:

* Environment setup workflow (venv creation, activation, install).
* Dependency structure and `requirements.txt` update process.
* Backend startup and validation checklist.
* Simple setup instructions for new developers.

Decisions needing documentation:

* Virtual environment tool: venv vs. alternatives (poetry, pipenv).
* Dependency versioning: pinned vs. flexible versions.
* Single `requirements.txt` vs. split dev/prod requirements.

Testing strategy:

* Create fresh virtual environment.
* Install dependencies using `requirements.txt`.
* Start FastAPI server.
* Verify no import or startup errors.
* Call a test endpoint to confirm backend functionality.

Technical details:

* Use step-by-step environment setup.
* Sync installed packages using `pip freeze`.
* Ensure `tenacity` and all transitive dependencies are included.
* Organize work into phases: Audit → Fix → Validate → Document.

## Response snapshot

Created comprehensive implementation plan for backend dependency resolution organized into 4 phases:

**Phase 0: Research and Discovery**
- Audit Python imports across backend codebase
- Verify virtual environment setup patterns
- Test current requirements.txt in fresh environment
- Identified that tenacity==8.2.3 is already in requirements.txt

**Phase 1: Design and Architecture**
Made 3 key architectural decisions with rationale:
1. **Virtual Environment Tool**: Selected venv (built-in) over virtualenv/poetry/pipenv
   - Rationale: No external dependencies, guaranteed availability, meets spec constraints
   - ADR needed: Yes

2. **Dependency Versioning**: Exact pinning (package==x.y.z) for all dependencies
   - Rationale: Maximum reproducibility, meets FR-001 requirement
   - Identified 4 packages using ranges that need pinning: pydantic, pydantic-settings, openai, openai-agents
   - ADR needed: Yes

3. **Requirements File Structure**: Single requirements.txt with inline comments
   - Rationale: Simpler onboarding, current pattern, acceptable trade-offs
   - ADR needed: No (tactical decision)

Created architecture diagrams for:
- Environment setup workflow (developer onboarding flow)
- Dependency resolution flow (package update process)

**Phase 2: Implementation Planning**
Organized into 4 sub-phases:
- Phase 2.1: Audit and Fix (verify requirements.txt completeness)
- Phase 2.2: Automation (create setup.sh script)
- Phase 2.3: Documentation (README.md with troubleshooting)
- Phase 2.4: Validation (test on Linux, macOS, Windows/WSL2)

**Phase 3: Testing Strategy**
Defined 5 test cases:
- Test 3.1: Fresh environment installation
- Test 3.2: Backend startup
- Test 3.3: Health check validation
- Test 3.4: Cross-platform setup (Linux, macOS, WSL2)
- Test 3.5: Dependency update workflow

7 acceptance criteria mapped to spec success criteria (SC-001 through SC-007)

**Phase 4: Documentation and Handoff**
Deliverables:
- backend/README.md with Quick Start, Manual Setup, Troubleshooting (6+ scenarios)
- backend/setup.sh automated setup script
- Dependency update workflow documentation

**Risk Analysis**: Identified and mitigated 4 key risks:
1. Platform-specific installation failures
2. Version conflicts in transitive dependencies
3. Developer bypasses virtual environment
4. requirements.txt becomes stale

**Contract Created**: setup-script.contract.md
- Specifies setup.sh interface (inputs, outputs, behavior)
- Defines error codes (0-5) and error messages
- Platform support matrix (Linux ✅, macOS ✅, WSL2 ✅, PowerShell ⚠️)
- Testing contract with 4 test cases

**Key Insight**: The tenacity error likely occurs because developers aren't using virtual environments properly, not because the package is missing from requirements.txt. Plan focuses on making environment setup foolproof.

## Outcome

- ✅ Impact: Created detailed implementation plan with architectural decisions, phased approach, testing strategy, and risk mitigation. Identified that tenacity is already in requirements.txt - issue is operational (environment setup), not missing dependency.
- 🧪 Tests: Defined 5 integration/system tests and 7 acceptance criteria; created setup-script.contract.md with 4 test cases
- 📁 Files: Created plan.md (900+ lines), setup-script.contract.md (350+ lines)
- 🔁 Next prompts: /sp.tasks to generate detailed task breakdown, /sp.adr to document virtual environment and versioning decisions
- 🧠 Reflection: Plan emphasizes automation (setup.sh) and documentation (README.md troubleshooting) over code changes. Made informed architectural decisions with clear rationale. Trade-offs explicitly documented (exact pinning vs auto-updates, single file vs split requirements).

## Evaluation notes (flywheel)

- Failure modes observed: None - planning succeeded with comprehensive coverage
- Graders run and results (PASS/FAIL): Constitution check PASS (all 8 principles upheld), Spec alignment PASS (all 10 functional requirements addressed)
- Prompt variant (if applicable): Standard /sp.plan workflow with detailed technical guidance from user
- Next experiment (smallest change to try): Proceed to /sp.tasks phase to generate actionable task list from this plan
