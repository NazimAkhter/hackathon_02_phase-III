# FastAPI Backend - Todo AI Chatbot

**Version**: 1.0.0
**Python**: 3.11+
**Framework**: FastAPI 0.109.0
**Database**: Neon Serverless PostgreSQL

## Table of Contents

- [Prerequisites](#prerequisites)
- [Quick Start (Recommended)](#quick-start-recommended)
- [Manual Setup (Alternative)](#manual-setup-alternative)
- [Environment Verification](#environment-verification)
- [Running the Backend](#running-the-backend)
- [API Documentation](#api-documentation)
- [Project Structure](#project-structure)
- [Dependencies](#dependencies)
- [Adding Dependencies](#adding-dependencies)
- [Database Setup](#database-setup)
- [Deployment](#deployment)
- [Testing](#testing)
- [Common Commands](#common-commands)
- [Platform-Specific Instructions](#platform-specific-instructions)
- [Troubleshooting](#troubleshooting)
- [Development Workflow](#development-workflow)
- [Environment Variables](#environment-variables)
- [Contributing](#contributing)
- [Related Documentation](#related-documentation)
- [Support](#support)

## Prerequisites

Before setting up the backend, ensure you have the following installed:

- **Python 3.11 or higher** - [Download Python](https://www.python.org/downloads/)
  - Verify: `python3 --version` should show 3.11.x or higher
- **pip** - Python package installer (included with Python)
  - Verify: `pip --version`
- **Git** - Version control (for cloning repository)
  - Verify: `git --version`

### Platform-Specific Notes

- **Linux/macOS**: Python 3 usually pre-installed or available via package manager
- **Windows**: Install Python from official website or use WSL2 (recommended)
- **WSL2 (Windows Subsystem for Linux)**: Recommended for Windows users - provides Linux environment

## Quick Start (Recommended)

The fastest way to set up the backend environment:

```bash
cd backend
bash setup.sh
```

This automated script will:
1. ✅ Verify Python 3.11+ is installed
2. 📦 Create virtual environment (`.venv/`)
3. ⬆️  Upgrade pip to latest version
4. 📥 Install all dependencies from `requirements.txt`
5. ✅ Verify critical imports (including `tenacity`)
6. 🎉 Print next steps

**Expected Time**: 1-2 minutes

### After Setup Script Completes

1. **Activate the virtual environment**:
   ```bash
   source .venv/bin/activate
   ```

2. **Configure environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your values (database URL, OpenAI API key, JWT secret)
   ```

3. **Run database migrations** (if needed):
   ```bash
   alembic upgrade head
   ```

4. **Start the backend server**:
   ```bash
   python -m uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
   ```

5. **Verify it's running**:
   - Open browser: http://localhost:8000/api/health
   - Expected response: `{"status": "healthy"}`
   - API documentation: http://localhost:8000/docs

## Manual Setup (Alternative)

If you prefer to set up the environment manually or if the setup script doesn't work:

### Step 1: Create Virtual Environment

```bash
cd backend
python3 -m venv .venv
```

This creates an isolated Python environment in the `.venv/` directory.

### Step 2: Activate Virtual Environment

**Linux/macOS**:
```bash
source .venv/bin/activate
```

**Windows (PowerShell)**:
```powershell
.venv\Scripts\Activate.ps1
```

**Windows (Command Prompt)**:
```cmd
.venv\Scripts\activate.bat
```

**Windows (Git Bash)**:
```bash
source .venv/bin/activate
```

You should see `(.venv)` prefix in your terminal prompt.

### Step 3: Upgrade pip

```bash
pip install --upgrade pip
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs all 21 packages (13 production + 4 development dependencies):
- Web framework: FastAPI, Uvicorn
- Database: SQLModel, SQLAlchemy, psycopg2-binary, Alembic
- AI: OpenAI SDK, OpenAI Agents SDK, tenacity
- Authentication: PyJWT, bcrypt
- Validation: Pydantic, email-validator
- Utilities: python-dotenv, httpx
- Testing: pytest, pytest-asyncio, locust

**Expected Time**: 1-2 minutes

### Step 5: Verify Installation

Test critical imports:

```bash
python3 -c "import tenacity, fastapi, sqlmodel, openai; print('✅ All imports successful')"
```

If you see `✅ All imports successful`, you're ready to proceed!

### Step 6: Configure Environment

```bash
cp .env.example .env
```

Edit `.env` file with your configuration:
```env
# Database
DATABASE_URL=postgresql://user:password@host:5432/database

# Authentication
JWT_SECRET=your-secret-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=1440

# OpenAI
OPENAI_API_KEY=sk-your-key-here

# Application
ENVIRONMENT=development
CORS_ORIGINS=http://localhost:3000
```

### Step 7: Run Database Migrations

```bash
alembic upgrade head
```

### Step 8: Start the Server

```bash
python -m uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

- **`--reload`**: Auto-restart on code changes (development only)
- **`--host 0.0.0.0`**: Listen on all network interfaces
- **`--port 8000`**: Use port 8000 (default)

## Environment Verification

### How to Test Setup Succeeded

1. **Check virtual environment is active**:
   ```bash
   which python
   # Should show: /path/to/backend/.venv/bin/python
   ```

2. **Check tenacity is installed** (primary fix target):
   ```bash
   python -c "import tenacity; print(tenacity.__version__)"
   # Should show: 8.2.3
   ```

3. **Check all packages installed**:
   ```bash
   pip list | grep -E "fastapi|sqlmodel|openai|tenacity"
   ```

4. **Check backend starts**:
   ```bash
   python -m uvicorn src.main:app --host 0.0.0.0 --port 8000
   # Should see: "Application startup complete"
   ```

5. **Check health endpoint**:
   ```bash
   curl http://localhost:8000/api/health
   # Should return: {"status":"healthy","version":"..."}
   ```

## Running the Backend

### Development Mode (with auto-reload)

```bash
source .venv/bin/activate
python -m uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode (no auto-reload)

```bash
source .venv/bin/activate
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Using Specific Host/Port

```bash
python -m uvicorn src.main:app --host 127.0.0.1 --port 5000
```

### Background Mode

```bash
nohup python -m uvicorn src.main:app --host 0.0.0.0 --port 8000 > server.log 2>&1 &
```

## API Documentation

Once the server is running, interactive API documentation is available:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## Project Structure

```
backend/
├── src/
│   ├── main.py              # FastAPI application entry point
│   ├── config.py            # Configuration and settings
│   ├── database.py          # Database connection and session management
│   ├── models/              # SQLModel database models
│   │   ├── user.py          # User model
│   │   ├── task.py          # Task model
│   │   ├── conversation.py  # Conversation model
│   │   └── message.py       # Message model
│   ├── schemas/             # Pydantic request/response schemas
│   │   ├── auth.py          # Authentication schemas
│   │   └── task.py          # Task schemas
│   ├── api/                 # API route handlers
│   │   ├── auth.py          # Signup/signin endpoints
│   │   ├── chat.py          # Chat endpoint (AI agent)
│   │   ├── health.py        # Health check endpoint
│   │   └── tasks.py         # Task CRUD endpoints
│   ├── auth/                # Authentication logic
│   │   ├── jwt.py           # JWT token generation/verification
│   │   └── dependencies.py  # Auth dependencies for routes
│   ├── agents/              # AI agent logic
│   │   ├── agent.py         # Base Agent class (uses tenacity)
│   │   ├── chat_agent.py    # Chat agent implementation
│   │   └── prompts.py       # Agent prompts
│   ├── mcp/                 # MCP (Model Context Protocol) tools
│   │   └── tools/           # Tool implementations
│   ├── tools/               # Utility tools
│   └── errors/              # Error handlers
├── tests/                   # Test suite
├── migrations/              # Alembic database migrations
├── .venv/                   # Virtual environment (created by setup)
├── .env                     # Environment variables (create from .env.example)
├── .env.example             # Environment variable template
├── requirements.txt         # Python dependencies (21 packages)
├── setup.sh                 # Automated environment setup script
├── README.md                # This file
└── alembic.ini              # Alembic configuration
```

## Dependencies

### Production Dependencies (13 packages)

| Package | Version | Purpose |
|---------|---------|---------|
| fastapi | 0.109.0 | Web framework |
| uvicorn[standard] | 0.27.0 | ASGI server |
| sqlmodel | 0.0.14 | SQL ORM |
| psycopg2-binary | 2.9.9 | PostgreSQL adapter |
| alembic | 1.13.1 | Database migrations |
| pydantic | 2.12.3 | Data validation |
| pydantic-settings | 2.1.0 | Settings management |
| email-validator | 2.1.0 | Email validation |
| pyjwt | 2.8.0 | JWT tokens |
| bcrypt | 4.1.2 | Password hashing |
| openai | 2.9.0 | OpenAI API client |
| openai-agents | 0.6.0 | OpenAI Agents SDK |
| tenacity | 8.2.3 | Retry mechanism |
| python-dotenv | 1.0.0 | .env file loading |
| httpx | 0.26.0 | HTTP client |

### Development Dependencies (4 packages)

| Package | Version | Purpose |
|---------|---------|---------|
| pytest | 8.0.0 | Testing framework |
| pytest-asyncio | 0.23.3 | Async testing |
| locust | 2.20.0 | Load testing |

**Total**: 21 packages + ~30 transitive dependencies

All dependencies use **exact version pinning** (`==`) for maximum reproducibility.

## Adding Dependencies

### Dependency Update Workflow

When you need to add a new Python package to the project, follow this workflow to ensure team-wide consistency:

#### Step 1: Install the Package

```bash
# Activate virtual environment first
source .venv/bin/activate

# Install the new package
pip install package-name

# Example: Installing requests library
pip install requests
```

#### Step 2: Get the Exact Version

```bash
# Check which version was installed
pip show package-name | grep Version

# Example output: Version: 2.31.0
```

#### Step 3: Update requirements.txt

**Option A: Manual Addition (Recommended)**
```bash
# Edit requirements.txt and add the exact version
echo "requests==2.31.0" >> requirements.txt

# Then sort the file to maintain alphabetical order
sort requirements.txt -o requirements.txt
```

**Option B: Using pip freeze**
```bash
# Generate complete dependency list
pip freeze > requirements-full.txt

# Extract just the package you added
grep "package-name" requirements-full.txt >> requirements.txt
```

**⚠️ Important**: Always use **exact version pinning** with `==` operator:
- ✅ Correct: `requests==2.31.0`
- ❌ Wrong: `requests>=2.31.0`
- ❌ Wrong: `requests~=2.31.0`

#### Step 4: Test the Backend

```bash
# Verify the backend still starts
python -m uvicorn src.main:app --reload

# Run tests to ensure nothing broke
pytest
```

#### Step 5: Commit the Change

```bash
git add requirements.txt
git commit -m "Add requests==2.31.0 dependency for [purpose]"
git push
```

#### Step 6: Team Synchronization

Notify team members to update their environments:

```bash
# Team members should run:
source .venv/bin/activate
pip install -r requirements.txt
```

### Example: Adding a New Package

**Scenario**: You need to add the `python-jose` library for additional JWT features.

```bash
# 1. Activate environment
source .venv/bin/activate

# 2. Install package
pip install python-jose

# 3. Check installed version
pip show python-jose | grep Version
# Output: Version: 3.3.0

# 4. Update requirements.txt
echo "python-jose==3.3.0" >> requirements.txt

# 5. Sort requirements.txt (optional but recommended)
sort requirements.txt -o requirements.txt

# 6. Verify backend works
python -m uvicorn src.main:app --reload

# 7. Commit
git add requirements.txt
git commit -m "Add python-jose==3.3.0 for enhanced JWT handling"
git push
```

### Best Practices for Dependency Management

#### 1. Exact Version Pinning ✅

**Always use `==` for exact versions**:
```txt
# ✅ Good
fastapi==0.109.0
pydantic==2.12.3

# ❌ Bad
fastapi>=0.109.0
pydantic~=2.12.0
```

**Why?**: Ensures 100% reproducible builds across all environments.

#### 2. Test Before Committing ✅

**Always verify the backend works after adding dependencies**:
```bash
# Start backend
python -m uvicorn src.main:app --reload

# Run tests
pytest

# Check health endpoint
curl http://localhost:8000/api/health
```

#### 3. Document Why ✅

**Include rationale in commit message**:
```bash
# ✅ Good commit message
git commit -m "Add requests==2.31.0 for external API calls in health check"

# ❌ Bad commit message
git commit -m "Add requests"
```

#### 4. Capture Transitive Dependencies ✅

**Understanding transitive dependencies**:
- When you install `fastapi`, it automatically installs `starlette`, `pydantic`, etc.
- These are called "transitive" or "indirect" dependencies
- `pip freeze` captures ALL dependencies (direct + transitive)

**Example**:
```bash
# You install:
pip install fastapi==0.109.0

# pip also installs (automatically):
starlette==0.35.1
pydantic==2.5.3
anyio==4.2.0
...and more
```

**Current approach**: We only pin direct dependencies in `requirements.txt`. Pip resolves transitive dependencies automatically.

**Alternative approach** (if needed in future):
```bash
# Generate complete dependency tree
pip freeze > requirements-full.txt

# This captures every single package version
# Provides maximum reproducibility but harder to maintain
```

#### 5. Monthly Dependency Review ✅

**Schedule regular dependency audits**:
- Review security advisories (GitHub Dependabot, Snyk)
- Check for critical CVEs
- Update packages with security fixes
- Test thoroughly after updates

### Handling Dependency Conflicts

**Problem**: Two packages require incompatible versions of the same dependency.

**Example**:
```
Package A requires: pydantic>=2.0.0,<2.5.0
Package B requires: pydantic>=2.5.0,<3.0.0
```

**Solution Steps**:

1. **Check pip's error message**:
```bash
pip install package-a package-b
# Error: Cannot install package-a and package-b because these package versions have conflicting dependencies
```

2. **Identify the conflict**:
```bash
pip show package-a | grep Requires
pip show package-b | grep Requires
```

3. **Find compatible versions**:
   - Check if newer/older versions of either package are compatible
   - Review package changelogs on PyPI or GitHub

4. **Test with compatible versions**:
```bash
pip install package-a==1.0.0 package-b==2.0.0
```

5. **Update requirements.txt** with working versions

6. **Document the constraint** in requirements.txt:
```txt
# Note: package-a pinned to 1.0.0 due to pydantic version conflict with package-b
package-a==1.0.0
package-b==2.0.0
```

### Verifying requirements.txt Completeness

**How to verify all dependencies are captured**:

#### Method 1: Fresh Install Test

```bash
# Create test environment
cd /tmp
python3 -m venv test_check
source test_check/bin/activate

# Install from requirements.txt
pip install -r /path/to/backend/requirements.txt

# Try to run backend
cd /path/to/backend
python -m uvicorn src.main:app

# If successful → requirements.txt is complete ✅
# If ModuleNotFoundError → missing dependency ❌
```

#### Method 2: Import Test

```bash
# Test all critical imports
python3 -c "
import fastapi
import sqlmodel
import openai
import tenacity
import bcrypt
import jwt
print('✅ All imports successful')
"
```

#### Method 3: Compare with pip freeze

```bash
# In your active virtual environment
pip freeze > current-env.txt

# Extract package names from requirements.txt
grep -v '^#' requirements.txt | cut -d'=' -f1 > required-packages.txt

# Extract package names from pip freeze
cut -d'=' -f1 current-env.txt > installed-packages.txt

# Find packages in installed but not in required (these are transitive deps - OK)
comm -13 <(sort required-packages.txt) <(sort installed-packages.txt)
```

### Removing Dependencies

**When you no longer need a package**:

```bash
# 1. Remove from code (ensure no imports remain)
# 2. Remove from requirements.txt
grep -v "package-name" requirements.txt > requirements.tmp
mv requirements.tmp requirements.txt

# 3. Uninstall from current environment
pip uninstall package-name

# 4. Test backend still works
python -m uvicorn src.main:app --reload
pytest

# 5. Commit change
git add requirements.txt
git commit -m "Remove unused package-name dependency"
```

### PR Review Checklist for Dependencies

When reviewing pull requests that modify `requirements.txt`:

- [ ] All new packages use exact version pinning (`==`)
- [ ] Commit message explains why dependency was added
- [ ] Backend starts successfully after installing new dependencies
- [ ] Tests pass with new dependencies
- [ ] No security vulnerabilities in new package (check PyPI, Snyk)
- [ ] Package is from trusted source (official PyPI, verified maintainer)
- [ ] No duplicate or conflicting packages added
- [ ] requirements.txt remains sorted alphabetically (optional but nice)

### Security Considerations

**Before adding any dependency**:

1. **Check package reputation**:
   - Is it from a trusted maintainer?
   - Does it have many downloads?
   - Is it actively maintained?

2. **Review package code** (for critical dependencies):
   - Check GitHub repository
   - Review recent commits
   - Look for suspicious activity

3. **Check for known vulnerabilities**:
   ```bash
   # Use pip-audit (install separately)
   pip install pip-audit
   pip-audit
   ```

4. **Minimize dependencies**:
   - Only add packages when truly necessary
   - Consider if functionality can be implemented without external library
   - Each dependency increases attack surface

## Database Setup

### Neon PostgreSQL

This project uses Neon Serverless PostgreSQL. You need:

1. **Neon account**: Sign up at https://neon.tech
2. **Database URL**: Copy from Neon dashboard
3. **Add to .env**: Set `DATABASE_URL` variable

### Running Migrations

```bash
# Apply all migrations
alembic upgrade head

# Check current version
alembic current

# See migration history
alembic history

# Rollback one migration
alembic downgrade -1
```

## Deployment

### Deployment Environment Setup

The backend can be deployed to various environments (CI/CD, staging, production) using the same reproducible setup process.

#### CI/CD Setup Process

**For continuous integration and deployment pipelines**:

```yaml
# Example GitHub Actions workflow
name: Backend CI

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout code
        uses: actions/checkout@v3

      - name: Set up Python 3.11
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'

      - name: Create virtual environment
        run: |
          cd backend
          python -m venv .venv

      - name: Install dependencies
        run: |
          cd backend
          source .venv/bin/activate
          pip install --upgrade pip
          pip install -r requirements.txt

      - name: Verify imports
        run: |
          cd backend
          source .venv/bin/activate
          python -c "import tenacity, fastapi, sqlmodel, openai; print('Imports OK')"

      - name: Run tests
        run: |
          cd backend
          source .venv/bin/activate
          pytest
```

**Key Points for CI/CD**:
- ✅ Use exact Python version (3.11+)
- ✅ Create fresh virtual environment for each build
- ✅ Install from `requirements.txt` (ensures reproducibility)
- ✅ Verify critical imports before running tests
- ✅ Run full test suite
- ✅ Fail build if any step fails

#### Fresh Install Workflow (Production/Staging)

**Step 1: Prepare Environment**
```bash
# On deployment server
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip
```

**Step 2: Clone Repository**
```bash
git clone https://github.com/your-org/your-repo.git
cd your-repo/backend
```

**Step 3: Run Automated Setup**
```bash
bash setup.sh
```

**Step 4: Configure Environment**
```bash
# Create .env file with production values
cat > .env << EOF
DATABASE_URL=postgresql://user:pass@production-host:5432/prod_db
JWT_SECRET=production-secret-key-at-least-32-characters
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=1440
OPENAI_API_KEY=sk-production-key
ENVIRONMENT=production
DEBUG=false
LOG_LEVEL=INFO
CORS_ORIGINS=https://yourdomain.com
EOF
```

**Step 5: Run Migrations**
```bash
source .venv/bin/activate
alembic upgrade head
```

**Step 6: Start Backend (Production)**
```bash
# Using systemd service (recommended)
sudo systemctl start backend

# Or using uvicorn directly
source .venv/bin/activate
uvicorn src.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Docker Considerations

**Why Docker?**
- Consistent environment across all deployment targets
- Isolated from system-level packages
- Easy horizontal scaling
- Simplified deployment process

**Basic Dockerfile** (example):

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies (if needed)
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first (for layer caching)
COPY requirements.txt .

# Install Python dependencies
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Verify imports
RUN python -c "import tenacity, fastapi, sqlmodel, openai; print('Docker build: Imports OK')"

# Expose port
EXPOSE 8000

# Run application
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Build and Run**:
```bash
# Build image
docker build -t backend:latest .

# Run container
docker run -p 8000:8000 \
  -e DATABASE_URL=postgresql://... \
  -e JWT_SECRET=... \
  -e OPENAI_API_KEY=... \
  backend:latest
```

**Docker Compose** (example):
```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:postgres@db:5432/todo
      - JWT_SECRET=${JWT_SECRET}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    depends_on:
      - db

  db:
    image: postgres:15
    environment:
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=postgres
      - POSTGRES_DB=todo
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

### Environment Variable Requirements for Deployment

**Required Variables** (application will not start without these):

```env
# Database (REQUIRED)
DATABASE_URL=postgresql://user:password@host:port/database

# Authentication (REQUIRED)
JWT_SECRET=minimum-32-character-random-secret
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=1440

# OpenAI (REQUIRED for AI features)
OPENAI_API_KEY=sk-your-openai-api-key
```

**Optional Variables** (have sensible defaults):

```env
# Application Environment
ENVIRONMENT=production          # or development, staging
DEBUG=false                     # true only for development
LOG_LEVEL=INFO                  # DEBUG, INFO, WARNING, ERROR

# Server Configuration
API_HOST=0.0.0.0
API_PORT=8000

# CORS (adjust for your frontend domain)
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com

# Database Pool (for high-traffic deployments)
DB_POOL_SIZE=20
DB_MAX_OVERFLOW=10
```

**Security Best Practices**:
- ❌ Never commit `.env` files to git
- ✅ Use environment-specific `.env` files (`.env.production`, `.env.staging`)
- ✅ Store secrets in secure vaults (AWS Secrets Manager, Azure Key Vault, HashiCorp Vault)
- ✅ Rotate secrets regularly (especially JWT_SECRET)
- ✅ Use strong, random secrets (minimum 32 characters)
- ✅ Limit CORS_ORIGINS to specific domains (never use `*` in production)

### Production vs Development Dependencies

**Current Approach**: Single `requirements.txt` with all dependencies (production + development).

**Impact**:
- Development tools (pytest, locust) are installed in production
- Slightly larger deployment size (~10-20 MB extra)
- No security risk (dev tools don't expose vulnerabilities)
- Simpler maintenance (one file to manage)

**Future Optimization** (if needed):

Split into two files:

**requirements.txt** (production only):
```txt
fastapi==0.109.0
uvicorn[standard]==0.27.0
sqlmodel==0.0.14
# ... production packages only
```

**requirements-dev.txt** (development tools):
```txt
-r requirements.txt  # Include production deps
pytest==8.0.0
pytest-asyncio==0.23.3
locust==2.20.0
```

**Install in production**:
```bash
pip install -r requirements.txt  # Production only
```

**Install in development**:
```bash
pip install -r requirements-dev.txt  # Production + Dev tools
```

**Current Recommendation**: Keep single file until deployment size becomes an issue (we're at ~20 packages - very manageable).

### Platform-Specific Deployment Considerations

#### Linux (Ubuntu/Debian)

**Recommended for production**.

```bash
# Install Python 3.11
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip

# Install as systemd service
sudo cp backend.service /etc/systemd/system/
sudo systemctl enable backend
sudo systemctl start backend
```

**Advantages**:
- Native Python support
- Systemd for process management
- Well-documented deployment practices
- Most cloud providers use Linux

#### macOS

**Not recommended for production** (use for development only).

- macOS servers are uncommon
- Better suited for development workstations

#### Windows Server

**Not recommended** (use Linux or Docker instead).

**Challenges**:
- Different path separators (`\` vs `/`)
- PowerShell vs Bash scripts
- Service management differs from systemd
- Less common in Python deployment ecosystem

**Alternative**: Use Windows Subsystem for Linux (WSL2) or Docker on Windows.

### Offline Installation Scenarios

**Scenario**: Deploying to air-gapped environment without internet access.

#### Step 1: Download Packages (on machine with internet)

```bash
# Create downloads directory
mkdir -p offline-packages
cd offline-packages

# Download all packages and dependencies
pip download -r ../requirements.txt -d .

# This creates .whl and .tar.gz files
```

#### Step 2: Transfer to Offline Environment

```bash
# Create archive
tar -czf python-packages.tar.gz offline-packages/

# Transfer via USB, SCP, or other method
scp python-packages.tar.gz user@offline-server:/tmp/
```

#### Step 3: Install Offline

```bash
# On offline server
cd /tmp
tar -xzf python-packages.tar.gz
cd /path/to/backend

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install from local packages
pip install --no-index --find-links=/tmp/offline-packages -r requirements.txt
```

**Challenges**:
- Must download packages for correct platform (Linux, macOS, Windows)
- Must match Python version exactly (3.11.x)
- Binary packages (psycopg2-binary) are platform-specific

**Testing Offline Installation**:
```bash
# Verify all imports work
python -c "import tenacity, fastapi, sqlmodel, openai; print('Offline install: OK')"
```

### Health Check Verification in Deployment

**After deploying, always verify the backend is healthy**:

```bash
# Check health endpoint
curl http://your-server:8000/api/health

# Expected response:
# {"status":"healthy","version":"1.0.0"}

# Check with timeout
curl --max-time 5 http://your-server:8000/api/health

# Check from monitoring system
# Set up automated health checks every 60 seconds
# Alert if health check fails 3 times in a row
```

**Health Check Indicators**:
- ✅ HTTP 200 status code
- ✅ Response time < 2 seconds (SC-004)
- ✅ Valid JSON response
- ✅ `status: "healthy"` in response body

**Failure Scenarios**:
- ❌ HTTP 500: Backend crashed or import errors
- ❌ Timeout: Backend overloaded or database connection issues
- ❌ Connection refused: Backend not running
- ❌ HTTP 404: Wrong URL or routing configuration error

### Deployment Checklist

Before deploying to production:

- [ ] All tests pass (`pytest`)
- [ ] Fresh virtual environment installs successfully
- [ ] No import errors when starting backend
- [ ] Health check endpoint responds HTTP 200
- [ ] Database migrations applied (`alembic upgrade head`)
- [ ] `.env` file configured with production values
- [ ] JWT_SECRET is strong and unique (32+ characters)
- [ ] CORS_ORIGINS limited to frontend domain(s)
- [ ] DEBUG=false in production environment
- [ ] Log level set appropriately (INFO or WARNING)
- [ ] Database connection string points to production database
- [ ] OpenAI API key is valid and has sufficient credits
- [ ] Backend accessible from frontend (network/firewall configured)
- [ ] SSL/TLS certificate installed (HTTPS enabled)
- [ ] Monitoring and alerts configured
- [ ] Backup strategy in place for database

## Testing

### Run All Tests

```bash
pytest
```

### Run Specific Test File

```bash
pytest tests/test_auth_endpoints.py
```

### Run with Coverage

```bash
pytest --cov=src --cov-report=html
```

### Run Load Tests

```bash
locust -f locustfile.py
```

## Common Commands

```bash
# Activate virtual environment
source .venv/bin/activate

# Deactivate virtual environment
deactivate

# Show installed packages
pip list

# Show package details
pip show tenacity

# Freeze current environment
pip freeze > requirements-full.txt

# Update a specific package
pip install --upgrade fastapi
pip freeze | grep fastapi >> requirements.txt

# Reinstall all dependencies
pip install --force-reinstall -r requirements.txt
```

## Platform-Specific Instructions

### Linux (Ubuntu/Debian)

```bash
# Install Python 3.11
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip

# Run setup
cd backend
bash setup.sh
```

### macOS

```bash
# Install Python 3.11 via Homebrew
brew install python@3.11

# Run setup
cd backend
bash setup.sh
```

### Windows (WSL2) - Recommended

```bash
# Inside WSL2 Ubuntu terminal
cd backend
bash setup.sh
```

### Windows (PowerShell) - Alternative

```powershell
# Create virtual environment
cd backend
python -m venv .venv

# Activate
.venv\Scripts\Activate.ps1

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Run server
python -m uvicorn src.main:app --reload
```

### Windows (Git Bash) - Alternative

```bash
# Same as Linux/macOS
cd backend
bash setup.sh
```

## Troubleshooting

### Common Issues and Solutions

This section covers the most frequently encountered problems and their solutions.

---

#### Error 1: `ModuleNotFoundError: No module named 'tenacity'`

**Symptom**:
```python
ModuleNotFoundError: No module named 'tenacity'
ImportError: cannot import name 'tenacity'
```

**Cause**: Virtual environment is not activated, or dependencies are not installed.

**Solution**:

```bash
# Step 1: Verify you're in the backend directory
cd backend

# Step 2: Activate virtual environment
source .venv/bin/activate

# Step 3: Verify activation (should show .venv path)
which python
# Expected: /path/to/backend/.venv/bin/python

# Step 4: Install dependencies
pip install -r requirements.txt

# Step 5: Verify tenacity is installed
python -c "import tenacity; print(tenacity.__version__)"
# Expected: 8.2.3
```

**Prevention**:
- Always activate virtual environment before running backend
- Add `source .venv/bin/activate` to your terminal startup script
- Use setup.sh for automated environment creation

**Why This Happens**:
- Python looks for packages in the active environment
- Without activating `.venv/`, Python searches global packages
- `tenacity` is in requirements.txt but not in global packages
- Result: Import fails

---

#### Error 2: `python: command not found` or `python3: command not found`

**Symptom**:
```bash
bash: python: command not found
bash: python3: command not found
setup.sh: line 10: python3: command not found
```

**Cause**: Python 3 is not installed, or not in system PATH.

**Solution**:

**Linux (Ubuntu/Debian)**:
```bash
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip

# Verify installation
python3 --version
```

**macOS**:
```bash
# Install via Homebrew
brew install python@3.11

# Verify installation
python3 --version
```

**Windows**:
1. Download Python 3.11+ from https://www.python.org/downloads/
2. Run installer
3. ✅ **IMPORTANT**: Check "Add Python to PATH" during installation
4. Restart terminal
5. Verify: `python --version`

**WSL2**:
```bash
# Inside WSL2 terminal
sudo apt update
sudo apt install python3.11 python3.11-venv
```

**Alternative**: Use full path to Python:
```bash
# If Python is installed but not in PATH
/usr/bin/python3 -m venv .venv
# or
/usr/local/bin/python3 -m venv .venv
```

---

#### Error 3: `error: externally-managed-environment`

**Symptom**:
```
error: externally-managed-environment

× This environment is externally managed
╰─> To install Python packages system-wide, try apt install
    python3-xyz, where xyz is the package you are trying to
    install.
```

**Cause**: Python 3.11+ on Ubuntu 23.04+ prevents global pip installs (PEP 668).

**Solution**:

**Always use virtual environment** (recommended):
```bash
# This is the correct approach
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt  # ✅ Works in venv
```

**Why virtual environments matter**:
- Prevents conflicts between system and project packages
- Allows different projects to use different package versions
- Exactly what this feature is designed to solve!

**DON'T use `--break-system-packages`** (dangerous):
```bash
# ❌ BAD - Don't do this
pip install --break-system-packages package
```

---

#### Error 4: Backend Crashes Immediately After Starting

**Symptom**:
```bash
$ python -m uvicorn src.main:app
INFO:     Started server process
ERROR:    Exception in application startup
KeyError: 'DATABASE_URL'
# Or
FileNotFoundError: [Errno 2] No such file or directory: '.env'
```

**Cause**: Missing or incorrect `.env` file.

**Solution**:

```bash
# Step 1: Check if .env exists
ls -la .env

# Step 2: If missing, create from template
cp .env.example .env

# Step 3: Edit .env with correct values
nano .env
# or
code .env

# Step 4: Verify required variables are set
grep -E "DATABASE_URL|JWT_SECRET|OPENAI_API_KEY" .env

# Step 5: Restart backend
python -m uvicorn src.main:app --reload
```

**Required Variables**:
```env
DATABASE_URL=postgresql://user:password@host:5432/database
JWT_SECRET=your-secret-key-minimum-32-characters
OPENAI_API_KEY=sk-your-openai-api-key
```

**Verification**:
```bash
# Test database connection
python -c "from src.config import settings; print(settings.DATABASE_URL)"
```

---

#### Error 5: Import Errors for Other Packages (Corrupted Virtual Environment)

**Symptom**:
```python
ModuleNotFoundError: No module named 'fastapi'
ModuleNotFoundError: No module named 'sqlmodel'
# Multiple import errors despite requirements.txt being correct
```

**Cause**: Virtual environment is corrupted or incomplete.

**Solution**:

```bash
# Step 1: Deactivate current environment
deactivate

# Step 2: Delete corrupted virtual environment
rm -rf .venv

# Step 3: Recreate fresh virtual environment
python3 -m venv .venv

# Step 4: Activate new environment
source .venv/bin/activate

# Step 5: Install all dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Step 6: Verify all imports work
python -c "import tenacity, fastapi, sqlmodel, openai; print('All imports OK')"
```

**When to suspect corruption**:
- pip install succeeded but imports still fail
- Some packages work but others don't
- Recently switched Python versions
- Disk was full during installation

**Prevention**:
- Don't manually edit files in `.venv/`
- Ensure sufficient disk space before installing
- Use `setup.sh` for consistent environment creation

---

#### Error 6: `setup.sh: Permission Denied`

**Symptom**:
```bash
$ ./setup.sh
bash: ./setup.sh: Permission denied
```

**Cause**: setup.sh is not executable.

**Solution**:

```bash
# Option 1: Make script executable (permanent fix)
chmod +x setup.sh
./setup.sh

# Option 2: Run with bash (one-time)
bash setup.sh
```

**Verification**:
```bash
# Check if script is executable
ls -l setup.sh
# Should show: -rwxr-xr-x (x = executable)
```

**Why this happens**:
- Files created on Windows may lose executable bit on Linux
- Git may not preserve executable permissions (depends on config)
- Cloning from GitHub usually preserves permissions

---

#### Error 7: Conflicting Global Python Packages

**Symptom**:
```
ERROR: pip's dependency resolver does not currently take into account all the packages installed.
Package X has requirement Y>=2.0, but you have Y 1.5 installed.
```

**Cause**: Global Python packages conflict with project requirements.

**Solution**:

**Always use virtual environment** (this is why they exist!):
```bash
# Verify virtual environment is active
which python
# Should show: /path/to/backend/.venv/bin/python

# NOT: /usr/bin/python3 or /usr/local/bin/python3

# If showing global python:
source .venv/bin/activate

# Now install
pip install -r requirements.txt
```

**Why virtual environments solve this**:
- Each project has isolated package versions
- Global packages don't interfere with project
- Different projects can use different package versions
- Exactly the problem this feature solves!

**Diagnostic**:
```bash
# Show where packages are installed
pip list -v

# In venv, location should be: /path/to/.venv/lib/python3.11/site-packages
# NOT: /usr/lib/python3/dist-packages
```

---

#### Error 8: Python Version Mismatch

**Symptom**:
```bash
$ bash setup.sh
❌ Error: Python 3.11+ required (found 3.9.12)
```

**Cause**: Python version is too old (< 3.11).

**Solution**:

**Ubuntu/Debian**:
```bash
# Add deadsnakes PPA for newer Python versions
sudo apt update
sudo apt install software-properties-common
sudo add-apt-repository ppa:deadsnakes/ppa
sudo apt update

# Install Python 3.11
sudo apt install python3.11 python3.11-venv python3.11-dev

# Verify installation
python3.11 --version

# Use specific version for setup
export PYTHON_CMD=python3.11
bash setup.sh
```

**macOS**:
```bash
# Install via Homebrew
brew install python@3.11

# Add to PATH (if needed)
echo 'export PATH="/usr/local/opt/python@3.11/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc

# Verify
python3.11 --version
```

**Why 3.11+ required**:
- Project uses features from Python 3.11+
- Dependencies require Python 3.11+
- Specified in project requirements (SC-010)

---

#### Error 9: Database Connection Failures

**Symptom**:
```
sqlalchemy.exc.OperationalError: could not connect to server
psycopg2.OperationalError: FATAL: password authentication failed
```

**Cause**: Incorrect database URL or database not accessible.

**Solution**:

```bash
# Step 1: Verify DATABASE_URL format
# Correct format: postgresql://user:password@host:port/database
cat .env | grep DATABASE_URL

# Step 2: Test database connection
python -c "
from sqlalchemy import create_engine
from src.config import settings
engine = create_engine(settings.DATABASE_URL)
with engine.connect() as conn:
    print('Database connection: OK')
"

# Step 3: Common issues:
# - Wrong username/password → Check Neon dashboard
# - Wrong host → Should be something like ep-xyz.region.aws.neon.tech
# - Wrong port → Usually 5432 for PostgreSQL
# - Wrong database name → Check Neon dashboard
# - Firewall blocking connection → Check network/firewall rules
```

**Neon-specific notes**:
- Connection string format: `postgresql://user:password@host/dbname?sslmode=require`
- SSL mode is required for Neon
- Host includes region (e.g., `us-west-2.aws.neon.tech`)

---

#### Error 10: Port Already in Use

**Symptom**:
```
ERROR: [Errno 48] Address already in use
ERROR: [Errno 98] Address already in use
uvicorn.error: Cannot bind to 0.0.0.0:8000
```

**Cause**: Port 8000 is already in use by another process.

**Solution**:

**Option 1: Stop the other process**:
```bash
# Find process using port 8000
lsof -i :8000
# or
netstat -tulpn | grep :8000

# Kill the process (replace PID with actual process ID)
kill <PID>

# Force kill if needed
kill -9 <PID>
```

**Option 2: Use a different port**:
```bash
# Start on port 8001 instead
python -m uvicorn src.main:app --port 8001

# Or set in environment
export API_PORT=8001
python -m uvicorn src.main:app --port $API_PORT
```

**Option 3: Stop all uvicorn processes**:
```bash
# Kill all uvicorn processes
pkill -f uvicorn

# Verify they're stopped
ps aux | grep uvicorn
```

---

### Getting Help

If the above solutions don't resolve your issue:

1. **Check API Documentation**: http://localhost:8000/docs
   - Verify endpoints are correctly defined
   - Test endpoints interactively

2. **Review Error Logs**:
   ```bash
   # Run with verbose logging
   python -m uvicorn src.main:app --log-level debug
   ```

3. **Verify Environment**:
   ```bash
   # Check Python version
   python --version

   # Check virtual environment
   which python

   # Check installed packages
   pip list

   # Check .env file
   cat .env
   ```

4. **Test Individual Components**:
   ```bash
   # Test database connection
   python -c "from src.database import get_session; print('DB OK')"

   # Test imports
   python -c "import src.main; print('Imports OK')"

   # Test config
   python -c "from src.config import settings; print(settings)"
   ```

5. **Check System Resources**:
   ```bash
   # Disk space
   df -h

   # Memory usage
   free -h

   # CPU usage
   top
   ```

6. **Create Minimal Reproduction**:
   - Fresh virtual environment
   - Minimal .env file
   - Test with health endpoint only
   - Document steps that lead to error

### Still Stuck?

**Before asking for help, gather this information**:

- Python version: `python --version`
- Operating system: `uname -a` (Linux/Mac) or `ver` (Windows)
- Virtual environment activated: `which python`
- Packages installed: `pip list`
- Error message (full traceback)
- Steps to reproduce
- Expected vs actual behavior

**Common quick fixes**:
- ✅ Delete `.venv/` and run `setup.sh` again
- ✅ Verify `.env` file exists and has required variables
- ✅ Ensure database is accessible
- ✅ Check that port 8000 is not in use
- ✅ Restart terminal and try again

## Development Workflow

1. **Activate environment**: `source .venv/bin/activate`
2. **Make changes**: Edit code in `src/`
3. **Test changes**: Server auto-reloads in development mode
4. **Run tests**: `pytest`
5. **Commit changes**: `git add . && git commit -m "description"`

## Environment Variables

Required variables in `.env`:

```env
# Database (Required)
DATABASE_URL=postgresql://user:pass@host:5432/db

# Authentication (Required)
JWT_SECRET=your-random-secret-minimum-32-characters
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=1440

# OpenAI (Required for AI features)
OPENAI_API_KEY=sk-your-key-here

# Application
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=INFO
CORS_ORIGINS=http://localhost:3000,http://localhost:3001

# Server
API_HOST=0.0.0.0
API_PORT=8000
```

## Version Information

- **Python**: 3.11+ required
- **FastAPI**: 0.109.0
- **SQLModel**: 0.0.14
- **OpenAI SDK**: 2.9.0
- **Tenacity**: 8.2.3

## Contributing

### How to Contribute

We welcome contributions to improve the backend! Follow these guidelines:

#### 1. Environment Setup

```bash
# Fork and clone the repository
git clone https://github.com/your-username/repo-name.git
cd repo-name/backend

# Set up development environment
bash setup.sh
source .venv/bin/activate
```

#### 2. Making Changes

```bash
# Create a feature branch
git checkout -b feature/your-feature-name

# Make your changes
# ...edit files...

# Run tests
pytest

# Verify backend starts
python -m uvicorn src.main:app --reload
```

#### 3. Adding Dependencies

When adding new dependencies, follow the [Adding Dependencies](#adding-dependencies) workflow:

- Always use exact version pinning (`==`)
- Test backend after adding
- Update requirements.txt
- Document reason in commit message

**Example**:
```bash
pip install new-package==1.2.3
echo "new-package==1.2.3" >> requirements.txt
git add requirements.txt
git commit -m "Add new-package==1.2.3 for [specific purpose]"
```

#### 4. Code Style

- Follow PEP 8 style guide
- Use type hints where possible
- Add docstrings to functions and classes
- Keep functions focused and small

**Example**:
```python
def process_task(task_id: int, user_id: int) -> Task:
    """
    Process a task for the given user.

    Args:
        task_id: The ID of the task to process
        user_id: The ID of the user requesting the task

    Returns:
        The processed Task object

    Raises:
        HTTPException: If task not found or user unauthorized
    """
    # Implementation...
```

#### 5. Testing

All code changes must include tests:

```bash
# Write tests in tests/ directory
# tests/test_your_feature.py

# Run tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Check coverage report
open htmlcov/index.html
```

#### 6. Commit Guidelines

**Commit message format**:
```
<type>: <description>

[optional body]
[optional footer]
```

**Types**:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Formatting changes (no code change)
- `refactor`: Code refactoring
- `test`: Adding tests
- `chore`: Build/config changes

**Examples**:
```bash
# Good commits
git commit -m "feat: Add user profile endpoint"
git commit -m "fix: Resolve tenacity import error by updating setup.sh"
git commit -m "docs: Add troubleshooting section for database errors"

# Bad commits
git commit -m "fixed stuff"
git commit -m "updates"
```

#### 7. Pull Request Process

1. **Update your fork**:
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

2. **Push your changes**:
   ```bash
   git push origin feature/your-feature-name
   ```

3. **Create Pull Request**:
   - Go to GitHub and create PR from your fork
   - Fill in PR template (if provided)
   - Reference any related issues
   - Request review from maintainers

4. **PR Checklist**:
   - [ ] Code follows project style guidelines
   - [ ] All tests pass (`pytest`)
   - [ ] Backend starts without errors
   - [ ] New dependencies use exact pinning (`==`)
   - [ ] Documentation updated (if needed)
   - [ ] Commit messages are clear and descriptive
   - [ ] No merge conflicts with main branch

#### 8. Code Review

- Address reviewer feedback promptly
- Make requested changes in new commits
- Don't force-push after review has started
- Ask questions if feedback is unclear

#### 9. Merging

Once approved:
- Maintainers will merge your PR
- Delete your feature branch after merge
- Celebrate your contribution! 🎉

### Reporting Issues

**Before creating an issue**:
1. Check existing issues for duplicates
2. Try troubleshooting steps in [Troubleshooting](#troubleshooting) section
3. Verify you're using latest version
4. Test in fresh virtual environment

**When creating an issue, include**:
- Clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Python version: `python --version`
- Operating system
- Virtual environment status: `which python`
- Error messages (full traceback)
- Relevant logs

**Issue template**:
```markdown
## Description
Brief description of the issue

## Steps to Reproduce
1. Run `python -m uvicorn src.main:app`
2. Access endpoint `/api/...`
3. Observe error

## Expected Behavior
What should happen

## Actual Behavior
What actually happens

## Environment
- Python Version: 3.11.5
- OS: Ubuntu 22.04
- Virtual Environment: .venv (activated)
- Backend Version: 1.0.0

## Error Message
```
Paste full error traceback here
```

## Additional Context
Any other relevant information
```

### Development Best Practices

#### Virtual Environment Usage

**Always work in virtual environment**:
```bash
# At start of each session
cd backend
source .venv/bin/activate

# Verify activation
which python  # Should show .venv path
```

#### Testing Before Committing

```bash
# Run full test suite
pytest

# Start backend and test manually
python -m uvicorn src.main:app --reload

# Test health endpoint
curl http://localhost:8000/api/health
```

#### Dependency Management

- Never commit `.venv/` directory (should be in .gitignore)
- Always commit `requirements.txt` changes
- Pin exact versions (`==`) for all dependencies
- Document dependency purpose in commit message

#### Documentation Updates

When changing functionality:
- Update relevant README sections
- Update API documentation (if endpoints change)
- Add troubleshooting entries (if new errors possible)
- Update code comments and docstrings

### Getting Started as a Contributor

**First-time contributors**:
1. Read this entire README
2. Set up development environment
3. Run all tests to ensure they pass
4. Look for issues labeled `good-first-issue`
5. Ask questions in issue comments

**Good first contributions**:
- Fix typos in documentation
- Add troubleshooting entries for errors you encountered
- Improve error messages
- Add more test coverage
- Update outdated dependencies (with testing)

## Related Documentation

- [Database Setup Guide](./DATABASE_SETUP.md) - Detailed database configuration
- [Diagnostic Quick Start](./DIAGNOSTIC_QUICK_START.md) - Diagnostic CLI tool usage
- [API Documentation](./API_DOCUMENTATION.md) - Comprehensive API reference

## License

[Add license information if applicable]

## Support

For issues or questions:
1. Check this README first
2. Review API documentation at `/docs`
3. Check console logs for error messages
4. Verify environment variables in `.env`
5. Ensure database is accessible

---

**Last Updated**: 2026-02-06
**Maintained By**: Backend Development Team
