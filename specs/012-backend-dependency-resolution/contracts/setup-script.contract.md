# Contract: Backend Environment Setup Script

**File**: `backend/setup.sh`
**Version**: 1.0.0
**Purpose**: Automated Python virtual environment creation and dependency installation for FastAPI backend
**Last Updated**: 2026-02-06

## Overview

This script provides a one-command solution for setting up the Python backend development environment. It handles virtual environment creation, activation, dependency installation, and verification.

## Interface

### Input

**Environment Variables** (optional):
- `PYTHON_CMD` - Python executable to use (default: `python3`)
- `VENV_DIR` - Virtual environment directory name (default: `.venv`)
- `SKIP_VERIFICATION` - Skip import verification if set to `1` (default: `0`)

**Arguments**: None

**Working Directory**: Must be run from `backend/` directory

### Output

**Exit Codes**:
- `0` - Success: Environment created and dependencies installed
- `1` - Error: Python version too old (< 3.11)
- `2` - Error: Virtual environment creation failed
- `3` - Error: Dependency installation failed
- `4` - Error: Import verification failed
- `5` - Error: Script not run from backend/ directory

**Console Output**:
```
🚀 Setting up Python backend environment...
✅ Python 3.11.5 detected
📦 Creating virtual environment...
⬆️  Upgrading pip...
📥 Installing dependencies from requirements.txt...
✅ Verifying installation...
✅ Setup complete! Backend environment ready.

Next steps:
  1. Activate environment: source .venv/bin/activate
  2. Configure .env: cp .env.example .env (and edit)
  3. Run backend: python -m uvicorn src.main:app --reload
```

**Side Effects**:
- Creates `.venv/` directory if not exists
- Installs Python packages into virtual environment
- May upgrade pip to latest version

## Behavior Specification

### 1. Preconditions

**MUST verify before proceeding**:
- Script is executed from `backend/` directory (contains `requirements.txt`)
- Python 3.11+ is installed and accessible via `python3` command
- User has write permissions to create directories

**Precondition Failures**:
- If not in backend/: Print error "Must run from backend/ directory", exit code 5
- If Python < 3.11: Print error "Python 3.11+ required (found X.Y)", exit code 1
- If no write permissions: Print error from venv creation, exit code 2

### 2. Virtual Environment Creation

**If `.venv/` does not exist**:
1. Print "📦 Creating virtual environment..."
2. Run `python3 -m venv .venv`
3. Verify creation succeeded (directory exists)
4. Print "✅ Virtual environment created"

**If `.venv/` already exists**:
1. Print "✅ Virtual environment already exists, skipping creation"
2. Proceed to activation step

**Error Handling**:
- If `python3 -m venv` fails: Print error, exit code 2

### 3. Activation

**Action**:
1. Activate virtual environment using platform-specific command:
   - Linux/macOS: `source .venv/bin/activate`
   - Windows (Git Bash/WSL): `source .venv/bin/activate`
   - Windows (PowerShell): `.venv\Scripts\Activate.ps1`

**Note**: Activation in script context only affects script's subshell. User must manually activate after script completes.

### 4. Pip Upgrade

**Action**:
1. Print "⬆️  Upgrading pip..."
2. Run `pip install --upgrade pip --quiet`
3. Suppress pip output (only show on error)

**Rationale**: Ensures latest pip features and security patches. Prevents warnings about outdated pip.

### 5. Dependency Installation

**Action**:
1. Print "📥 Installing dependencies from requirements.txt..."
2. Run `pip install -r requirements.txt`
3. Show installation progress (package names)

**Error Handling**:
- If `pip install` fails:
  - Print full error output
  - Print suggestion: "Try running: source .venv/bin/activate && pip install -r requirements.txt"
  - Exit code 3

### 6. Verification

**If `SKIP_VERIFICATION` is not set**:
1. Print "✅ Verifying installation..."
2. Run Python import test:
   ```python
   python3 -c "import tenacity; import fastapi; import sqlmodel; import openai; print('All critical imports successful')"
   ```
3. If imports succeed: Continue
4. If imports fail: Print error, exit code 4

**Critical Imports to Verify**:
- `tenacity` - Retry mechanism (primary fix target)
- `fastapi` - Web framework
- `sqlmodel` - Database ORM
- `openai` - AI client library

**Rationale**: Catches installation issues early before developer tries to run backend.

### 7. Success Message

**Action**:
1. Print success banner
2. Print "Next steps" guide with activation command and next actions

**Format**:
```
✅ Setup complete! Backend environment ready.

Next steps:
  1. Activate environment: source .venv/bin/activate
  2. Configure .env: cp .env.example .env (and edit)
  3. Run backend: python -m uvicorn src.main:app --reload
```

## Platform Support

### Linux (Ubuntu 20.04+, Debian 11+)
- ✅ Fully supported
- Tested on Ubuntu 22.04 LTS

### macOS (12+)
- ✅ Fully supported
- Tested on macOS 14 Sonoma
- Note: ARM (M1/M2) and Intel both supported

### Windows
- ✅ WSL2 (recommended): Fully supported via Bash
- ⚠️ Git Bash: Supported with minor activation differences
- ⚠️ PowerShell: Requires separate `.ps1` script (optional deliverable)
- ❌ CMD.exe: Not supported (recommend WSL2)

## Error Messages

### Error 1: Wrong Directory
```
❌ Error: Must run from backend/ directory
   Current: /path/to/wrong/dir
   Expected: /path/to/project/backend
```

### Error 2: Python Version Too Old
```
❌ Error: Python 3.11+ required (found 3.9.12)
   Please upgrade Python: https://www.python.org/downloads/
```

### Error 3: Virtual Environment Creation Failed
```
❌ Error: Failed to create virtual environment
   Command: python3 -m venv .venv
   Output: [error details]
```

### Error 4: Dependency Installation Failed
```
❌ Error: Failed to install dependencies
   Try running manually:
     source .venv/bin/activate
     pip install -r requirements.txt

   If error persists, check:
     - Network connectivity
     - Disk space
     - requirements.txt syntax
```

### Error 5: Import Verification Failed
```
❌ Error: Critical import failed
   Missing package: tenacity

   Try reinstalling:
     source .venv/bin/activate
     pip install --force-reinstall -r requirements.txt
```

## Performance Requirements

- **Execution Time**: Complete in under 5 minutes on standard broadband
- **Disk Space**: Require <500 MB for virtual environment
- **Network**: Download ~50-100 MB of packages from PyPI

## Security Considerations

- Script does not require elevated privileges (no `sudo`)
- Only installs packages from `requirements.txt` (no arbitrary execution)
- Virtual environment isolation prevents global package pollution
- Pip installs from PyPI (trusted source)

## Testing Contract

### Test Case 1: Fresh Install
```bash
# Setup
rm -rf backend/.venv
cd backend

# Execute
bash setup.sh

# Assertions
test $? -eq 0
test -d .venv
source .venv/bin/activate
python -c "import tenacity" # Should succeed
```

### Test Case 2: Existing Environment
```bash
# Setup
cd backend
python3 -m venv .venv

# Execute
bash setup.sh

# Assertions
test $? -eq 0  # Should skip creation, proceed to install
```

### Test Case 3: Python Version Check
```bash
# Setup (requires Python 3.9 or older installed as python3.9)
export PYTHON_CMD=python3.9

# Execute
bash setup.sh

# Assertions
test $? -eq 1  # Should fail with version error
```

### Test Case 4: Missing requirements.txt
```bash
# Setup
cd backend
mv requirements.txt requirements.txt.bak

# Execute
bash setup.sh

# Assertions
test $? -eq 3  # Should fail during pip install
```

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2026-02-06 | Initial contract definition |

## References

- Python venv documentation: https://docs.python.org/3/library/venv.html
- pip user guide: https://pip.pypa.io/en/stable/user_guide/
- Feature spec: [spec.md](../spec.md)
- Implementation plan: [plan.md](../plan.md)
