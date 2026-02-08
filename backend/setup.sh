#!/bin/bash

# Backend Environment Setup Script
# Purpose: Automated Python virtual environment creation and dependency installation
# Version: 1.0.0
# Date: 2026-02-06

set -e  # Exit on any error

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration (can be overridden by environment variables)
PYTHON_CMD="${PYTHON_CMD:-python3}"
VENV_DIR="${VENV_DIR:-.venv}"
SKIP_VERIFICATION="${SKIP_VERIFICATION:-0}"

# Function to print colored messages
print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ Error: $1${NC}"
}

print_info() {
    echo -e "${YELLOW}📦 $1${NC}"
}

# Function to check if running from backend/ directory
check_directory() {
    if [ ! -f "requirements.txt" ]; then
        print_error "Must run from backend/ directory"
        echo "  Current: $(pwd)"
        echo "  Expected: <project-root>/backend"
        exit 5
    fi
}

# Function to check Python version
check_python_version() {
    if ! command -v "$PYTHON_CMD" &> /dev/null; then
        print_error "Python command not found: $PYTHON_CMD"
        echo "  Please install Python 3.11+ from https://www.python.org/downloads/"
        exit 1
    fi

    PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | grep -oE '[0-9]+\.[0-9]+')
    PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
    PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

    if [ "$PYTHON_MAJOR" -lt 3 ] || { [ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 11 ]; }; then
        print_error "Python 3.11+ required (found $PYTHON_VERSION)"
        echo "  Please upgrade Python: https://www.python.org/downloads/"
        exit 1
    fi

    print_success "Python $PYTHON_VERSION detected"
}

# Function to create virtual environment
create_venv() {
    if [ -d "$VENV_DIR" ]; then
        print_success "Virtual environment already exists, skipping creation"
    else
        print_info "Creating virtual environment..."
        if ! $PYTHON_CMD -m venv "$VENV_DIR"; then
            print_error "Failed to create virtual environment"
            echo "  Command: $PYTHON_CMD -m venv $VENV_DIR"
            exit 2
        fi
        print_success "Virtual environment created"
    fi
}

# Function to activate virtual environment
activate_venv() {
    # Activation in script only affects this script's subshell
    # User must manually activate after script completes
    if [ -f "$VENV_DIR/bin/activate" ]; then
        source "$VENV_DIR/bin/activate"
    else
        print_error "Virtual environment activation file not found"
        echo "  Expected: $VENV_DIR/bin/activate"
        exit 2
    fi
}

# Function to upgrade pip
upgrade_pip() {
    print_info "Upgrading pip..."
    if ! pip install --upgrade pip --quiet; then
        print_error "Failed to upgrade pip"
        exit 3
    fi
    print_success "Pip upgraded"
}

# Function to install dependencies
install_dependencies() {
    print_info "Installing dependencies from requirements.txt..."
    echo ""
    if ! pip install -r requirements.txt; then
        print_error "Failed to install dependencies"
        echo ""
        echo "Try running manually:"
        echo "  source $VENV_DIR/bin/activate"
        echo "  pip install -r requirements.txt"
        echo ""
        echo "If error persists, check:"
        echo "  - Network connectivity"
        echo "  - Disk space"
        echo "  - requirements.txt syntax"
        exit 3
    fi
    echo ""
    print_success "Dependencies installed"
}

# Function to verify critical imports
verify_imports() {
    if [ "$SKIP_VERIFICATION" = "1" ]; then
        print_info "Skipping import verification (SKIP_VERIFICATION=1)"
        return
    fi

    print_info "Verifying installation..."

    # Test critical imports
    if ! $PYTHON_CMD -c "
import tenacity
import fastapi
import sqlmodel
import openai
print('All critical imports successful')
" 2>&1 | grep -q "All critical imports successful"; then
        print_error "Critical import failed"
        echo ""
        echo "Try reinstalling:"
        echo "  source $VENV_DIR/bin/activate"
        echo "  pip install --force-reinstall -r requirements.txt"
        exit 4
    fi

    print_success "All critical imports verified"
}

# Function to print success message and next steps
print_next_steps() {
    echo ""
    print_success "Setup complete! Backend environment ready."
    echo ""
    echo "Next steps:"
    echo "  1. Activate environment: source $VENV_DIR/bin/activate"
    echo "  2. Configure .env: cp .env.example .env (and edit)"
    echo "  3. Run backend: python -m uvicorn src.main:app --reload"
    echo ""
}

# Main execution
main() {
    echo "🚀 Setting up Python backend environment..."
    echo ""

    check_directory
    check_python_version
    create_venv
    activate_venv
    upgrade_pip
    install_dependencies
    verify_imports
    print_next_steps
}

# Run main function
main
