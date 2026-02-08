#!/usr/bin/env python3
"""Test script to debug backend startup issues."""

import sys
print("Test script started", file=sys.stderr, flush=True)

try:
    print("Importing app...", file=sys.stderr, flush=True)
    from src.main import app
    print("App imported successfully!", file=sys.stderr, flush=True)

    print("Starting uvicorn...", file=sys.stderr, flush=True)
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")

except Exception as e:
    print(f"ERROR: {e}", file=sys.stderr, flush=True)
    import traceback
    traceback.print_exc()
    sys.exit(1)
