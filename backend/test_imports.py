#!/usr/bin/env python3
"""Test individual imports to find the blocking one."""

import sys

def test_import(name, import_stmt):
    try:
        print(f"Testing: {name}...", file=sys.stderr, flush=True)
        exec(import_stmt)
        print(f"  ✅ {name} OK", file=sys.stderr, flush=True)
        return True
    except Exception as e:
        print(f"  ❌ {name} FAILED: {e}", file=sys.stderr, flush=True)
        return False

# Test imports in order from main.py
test_import("fastapi", "from fastapi import FastAPI")
test_import("config", "from src.config import settings")
test_import("error handlers", "from src.errors.handlers import register_exception_handlers")
test_import("User model", "from src.models.user import User")
test_import("Task model", "from src.models.task import Task")
test_import("Conversation model", "from src.models.conversation import Conversation")
test_import("Message model", "from src.models.message import Message")
test_import("health router", "from src.api.health import router")
test_import("auth router", "from src.api.auth import router")
test_import("tasks router", "from src.api.tasks import router")
print("Testing chat router (this might hang)...", file=sys.stderr, flush=True)
test_import("chat router", "from src.api.chat import router")

print("All imports tested!", file=sys.stderr, flush=True)
