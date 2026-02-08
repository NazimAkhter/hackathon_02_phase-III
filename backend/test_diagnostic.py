#!/usr/bin/env python3
"""
Test script for diagnostic implementation.

This script verifies:
1. Health endpoint router is properly configured
2. Tool functions can be imported
3. Diagnostic agent can be instantiated
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))


def test_imports():
    """Test that all modules can be imported."""
    print("Testing imports...")

    try:
        from src.api.health import router as health_router
        print("✓ Health router imported successfully")
    except Exception as e:
        print(f"✗ Failed to import health router: {e}")
        return False

    try:
        from src.tools.health_check import check_backend_health
        print("✓ Health check tool imported successfully")
    except Exception as e:
        print(f"✗ Failed to import health check tool: {e}")
        return False

    try:
        from src.tools.env_inspector import inspect_environment
        print("✓ Environment inspector tool imported successfully")
    except Exception as e:
        print(f"✗ Failed to import environment inspector: {e}")
        return False

    try:
        from src.agents.diagnostic_agent import DiagnosticAgent
        print("✓ Diagnostic agent imported successfully")
    except Exception as e:
        print(f"✗ Failed to import diagnostic agent: {e}")
        return False

    return True


def test_health_router():
    """Test health router configuration."""
    print("\nTesting health router configuration...")

    try:
        from src.api.health import router

        # Check that router has the health endpoint
        routes = [route.path for route in router.routes]
        if "/health" in routes:
            print("✓ Health endpoint (/health) is registered")
        else:
            print(f"✗ Health endpoint not found. Routes: {routes}")
            return False

        # Check that the route uses GET method
        health_route = next(route for route in router.routes if route.path == "/health")
        if "GET" in health_route.methods:
            print("✓ Health endpoint supports GET method")
        else:
            print(f"✗ GET method not supported. Methods: {health_route.methods}")
            return False

    except Exception as e:
        print(f"✗ Error testing health router: {e}")
        return False

    return True


def test_env_inspector():
    """Test environment inspector without requiring all env vars."""
    print("\nTesting environment inspector...")

    try:
        from src.tools.env_inspector import inspect_environment

        result = inspect_environment()
        print(f"✓ Environment inspector executed successfully")
        print(f"  - Missing vars: {result.get('missing_vars', [])}")
        print(f"  - Invalid vars: {result.get('invalid_vars', [])}")

    except Exception as e:
        print(f"✗ Error testing environment inspector: {e}")
        return False

    return True


def test_diagnostic_agent_init():
    """Test diagnostic agent initialization."""
    print("\nTesting diagnostic agent initialization...")

    try:
        # Temporarily set OPENAI_API_KEY if missing
        import os
        original_key = os.getenv("OPENAI_API_KEY")
        if not original_key:
            os.environ["OPENAI_API_KEY"] = "sk-test-key-for-init"

        from src.agents.diagnostic_agent import DiagnosticAgent

        agent = DiagnosticAgent()
        print("✓ Diagnostic agent instantiated successfully")
        print(f"  - Model: {agent.model}")
        print(f"  - Temperature: {agent.temperature}")
        print(f"  - Tools registered: {len(agent.tools)}")

        # Restore original key
        if original_key:
            os.environ["OPENAI_API_KEY"] = original_key
        elif "OPENAI_API_KEY" in os.environ:
            del os.environ["OPENAI_API_KEY"]

    except Exception as e:
        print(f"✗ Error testing diagnostic agent: {e}")
        return False

    return True


def test_main_app_integration():
    """Test that health router is included in main app."""
    print("\nTesting main app integration...")

    try:
        from src.main import app

        # Check routes
        health_routes = [route for route in app.routes if hasattr(route, 'path') and '/health' in route.path]

        if health_routes:
            print(f"✓ Health endpoint registered in main app")
            for route in health_routes:
                print(f"  - {route.path}")
        else:
            print("✗ Health endpoint not found in main app")
            return False

    except Exception as e:
        print(f"✗ Error testing main app integration: {e}")
        import traceback
        traceback.print_exc()
        return False

    return True


def main():
    """Run all tests."""
    print("=" * 70)
    print("Diagnostic Implementation Test Suite")
    print("=" * 70)
    print()

    results = []

    # Run tests
    results.append(("Imports", test_imports()))
    results.append(("Health Router", test_health_router()))
    results.append(("Environment Inspector", test_env_inspector()))
    results.append(("Diagnostic Agent Init", test_diagnostic_agent_init()))
    results.append(("Main App Integration", test_main_app_integration()))

    # Summary
    print("\n" + "=" * 70)
    print("Test Summary")
    print("=" * 70)

    all_passed = True
    for test_name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}: {test_name}")
        if not passed:
            all_passed = False

    print("=" * 70)

    if all_passed:
        print("\n✓ All tests passed!")
        return 0
    else:
        print("\n✗ Some tests failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
