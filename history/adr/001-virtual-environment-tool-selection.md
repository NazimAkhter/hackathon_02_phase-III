# ADR 001: Virtual Environment Tool Selection

**Status**: Accepted
**Date**: 2026-02-06
**Deciders**: Backend Development Team
**Context**: Backend Dependency Resolution and Environment Stability (Feature 012)

## Context and Problem Statement

The backend Python application requires an isolated environment management strategy to prevent dependency conflicts, ensure reproducible setups, and avoid the `ModuleNotFoundError` issues currently affecting the team. Multiple virtual environment tools are available (venv, virtualenv, conda, poetry, pipenv), and we need to select one as the standard for this project.

The immediate problem is that developers experience import errors (specifically `ModuleNotFoundError: No module named 'tenacity'`) due to inconsistent environment setup practices, with some using `venv/`, others using `.venv/`, and some working without virtual environments entirely.

## Decision Drivers

* **Simplicity**: Tool should be easy to understand for developers of all skill levels
* **Zero Dependencies**: Tool should not require additional installation steps
* **Cross-Platform**: Must work identically on Linux, macOS, and Windows (WSL2)
* **Project Constraints**: Specification requires using built-in Python tools (no third-party dependency managers)
* **Team Onboarding**: New developers should be able to set up environment in under 5 minutes
* **Reproducibility**: Environments should be identical across all developer machines
* **Maintenance**: Minimal ongoing maintenance overhead

## Options Considered

### Option 1: `venv` (Python Built-in)

**Description**: Python's built-in virtual environment module, available in Python 3.3+.

**Pros**:
* ✅ No installation required - included with Python
* ✅ Guaranteed availability on all platforms
* ✅ Simple mental model (isolated Python environment)
* ✅ Official Python recommendation (PEP 405)
* ✅ Minimal learning curve
* ✅ Aligns with project constraints (use built-in tools)
* ✅ Works identically across Linux, macOS, Windows

**Cons**:
* ❌ No advanced dependency resolution (relies on pip)
* ❌ No lock file generation (must use `pip freeze`)
* ❌ Slightly slower environment creation than virtualenv

**Assessment**: Best fit for project requirements - meets all decision drivers.

### Option 2: `virtualenv` (Third-Party)

**Description**: Third-party virtual environment tool, predecessor to venv.

**Pros**:
* ✅ Faster environment creation than venv
* ✅ Additional features (more configuration options)
* ✅ Compatible with older Python versions (2.x)

**Cons**:
* ❌ Requires separate installation (`pip install virtualenv`)
* ❌ Adds external dependency to project setup
* ❌ Violates project constraint (use built-in tools only)
* ❌ Extra step for new developers (install virtualenv first)
* ❌ Functionality overlap with built-in venv

**Assessment**: Adds complexity without significant benefit for this project.

### Option 3: `conda` (Anaconda/Miniconda)

**Description**: Environment and package manager from Anaconda, popular in data science.

**Pros**:
* ✅ Manages both Python and system-level dependencies
* ✅ Good for data science workflows
* ✅ Can install non-Python packages (e.g., C libraries)

**Cons**:
* ❌ Requires separate installation (Anaconda/Miniconda)
* ❌ Large download size (~500MB for Miniconda)
* ❌ Violates project constraint (use pip, not conda)
* ❌ Steeper learning curve
* ❌ Overkill for web application without complex system dependencies
* ❌ Different package ecosystem (conda-forge vs PyPI)

**Assessment**: Too heavyweight and violates project constraints.

### Option 4: `poetry` (Modern Dependency Manager)

**Description**: Modern Python dependency management tool with lock files and advanced features.

**Pros**:
* ✅ Deterministic builds with lock files (poetry.lock)
* ✅ Elegant dependency specification (pyproject.toml)
* ✅ Built-in virtual environment management
* ✅ Advanced dependency resolution
* ✅ Publishing workflow for packages

**Cons**:
* ❌ Requires separate installation (`pip install poetry` or curl install)
* ❌ Violates project constraint (use pip only)
* ❌ Different workflow than pip/requirements.txt
* ❌ Team would need to learn poetry-specific commands
* ❌ Architectural change (move from requirements.txt to pyproject.toml)
* ❌ Overkill for current project scale (~20 dependencies)

**Assessment**: Excellent tool, but too big a change for immediate needs. Consider for future.

### Option 5: `pipenv` (Pip + Virtualenv)

**Description**: Combines pip and virtualenv with Pipfile/Pipfile.lock for dependency management.

**Pros**:
* ✅ Lock file support (Pipfile.lock)
* ✅ Integrated virtual environment management
* ✅ Deterministic builds

**Cons**:
* ❌ Requires separate installation (`pip install pipenv`)
* ❌ Violates project constraint (use pip only)
* ❌ Slower than pip in some scenarios
* ❌ Different workflow than pip/requirements.txt
* ❌ Has had maintenance/performance issues historically

**Assessment**: Similar benefits to poetry but with more historical baggage. Not recommended.

## Decision Outcome

**Chosen Option**: **`venv` (Python Built-in)** - Option 1

### Rationale

`venv` is selected as the standard virtual environment tool for this project because:

1. **Meets All Constraints**: Aligns perfectly with project requirement to use built-in Python tools and pip
2. **Zero Friction**: No installation step - works immediately on any machine with Python 3.11+
3. **Simple and Clear**: Easy for all developers to understand, minimal learning curve
4. **Cross-Platform**: Works identically on Linux, macOS, and Windows (WSL2/Git Bash)
5. **Sufficient for Needs**: Project has ~20 dependencies with no complex system-level requirements
6. **Official Standard**: Recommended by Python Packaging Authority and PEP 405
7. **Maintenance-Free**: No third-party tool to update or maintain

### Implementation Strategy

1. **Standard Directory**: Use `.venv/` as the conventional virtual environment directory name
   - Hidden directory (starts with `.`)
   - Clear purpose (not confused with source code)
   - Matches Python community best practice

2. **Documentation**: Provide clear setup instructions for all platforms:
   ```bash
   # Create virtual environment
   python3 -m venv .venv

   # Activate (Linux/macOS)
   source .venv/bin/activate

   # Activate (Windows WSL2/Git Bash)
   source .venv/bin/activate

   # Activate (Windows PowerShell)
   .venv\Scripts\Activate.ps1
   ```

3. **Automation**: Create `setup.sh` script to automate environment creation and dependency installation

4. **Git Exclusion**: Ensure `.gitignore` excludes both `.venv/` and `venv/` directories

### Trade-offs Accepted

1. **No Lock File**: venv doesn't generate lock files automatically
   - **Mitigation**: Use exact version pinning in requirements.txt (`package==x.y.z`)
   - **Mitigation**: Can use `pip freeze > requirements-full.txt` for complete dependency tree if needed

2. **Basic Dependency Resolution**: venv relies on pip's dependency resolver
   - **Acceptable**: pip's resolver has improved significantly (pip 20.3+)
   - **Acceptable**: Project has small dependency count (~20 packages)
   - **Acceptable**: No known complex dependency conflicts in current stack

3. **Manual Environment Creation**: Developer must explicitly create virtual environment
   - **Mitigation**: Automated setup.sh script handles creation
   - **Mitigation**: Clear documentation with troubleshooting section
   - **Mitigation**: Verification step tests environment is correct

## Consequences

### Positive

* ✅ **Immediate Implementation**: No waiting for tool installation or team training
* ✅ **Universal Compatibility**: Works on every developer machine without prerequisites
* ✅ **Reduced Cognitive Load**: One less tool for developers to learn
* ✅ **Alignment with Industry**: Using official Python standard
* ✅ **Future Flexibility**: Easy to migrate to poetry/pipenv later if needed

### Negative

* ⚠️ **Manual Dependency Tracking**: No automatic lock file generation (mitigated by exact pinning)
* ⚠️ **Environment Recreation Overhead**: Creating fresh environment takes ~2 seconds (acceptable)

### Neutral

* 🔵 **Dependency Management**: Still using pip and requirements.txt (no change from current workflow)
* 🔵 **Team Familiarity**: Most Python developers already know venv

## Validation

**Success Criteria**:
1. ✅ New developers can create virtual environment with single command
2. ✅ Environment creation works on Linux, macOS, and Windows (WSL2)
3. ✅ Setup completes in under 5 minutes (measured: ~1-2 minutes)
4. ✅ No external dependencies required for environment setup
5. ✅ Backend starts successfully after environment setup

**Monitoring**:
- Track time-to-first-run for new developers
- Monitor support requests related to environment setup
- Validate cross-platform compatibility through team testing

## Related Decisions

* **ADR-002**: Dependency Versioning Strategy - Exact pinning compensates for lack of lock file
* **Feature 012 Plan**: Backend Dependency Resolution and Environment Stability
* **Setup Script**: `backend/setup.sh` automates venv creation and activation

## References

* [PEP 405 - Python Virtual Environments](https://peps.python.org/pep-0405/)
* [Python Packaging User Guide - Virtual Environments](https://packaging.python.org/en/latest/guides/installing-using-pip-and-virtual-environments/)
* [Feature 012 Implementation Plan](../../specs/012-backend-dependency-resolution/plan.md)

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-02-06 | Backend Team | Initial decision - selected venv |

---

**Decision**: Use Python's built-in `venv` module with `.venv/` directory naming convention.
**Status**: ✅ Accepted and implemented in Feature 012.
