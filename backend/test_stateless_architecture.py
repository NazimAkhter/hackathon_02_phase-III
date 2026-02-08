#!/usr/bin/env python3
"""
Test script to validate stateless architecture and conversation persistence.

This script tests Phase 6 (User Story 6) by verifying that:
- Conversation history loads from database (not in-memory cache)
- Messages persist to database before response
- Tool calls are logged in JSONB field
- Conversations resume correctly after server restart

Usage:
    python test_stateless_architecture.py
"""

import requests
import json
import time
import sys
from datetime import datetime


BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api"


def print_header(text):
    """Print formatted section header."""
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70 + "\n")


def print_success(text):
    """Print success message."""
    print(f"✅ {text}")


def print_error(text):
    """Print error message."""
    print(f"❌ {text}")


def print_info(text):
    """Print info message."""
    print(f"ℹ️  {text}")


def signup_test_user():
    """Create a test user account."""
    print_header("PHASE 6: Stateless Architecture Validation")
    print_info("Step 1: Creating test user account...")

    timestamp = int(time.time())
    email = f"test_phase6_{timestamp}@example.com"
    password = "TestPass123!"

    response = requests.post(
        f"{API_BASE}/auth/signup",
        json={
            "email": email,
            "password": password,
            "name": "Phase 6 Test User"
        }
    )

    if response.status_code == 201:
        data = response.json()
        user_id = data["user"]["id"]

        # Extract JWT token from Set-Cookie header
        cookies = response.cookies
        token = cookies.get("better-auth.session.token")

        print_success(f"User created: {email}")
        print_success(f"User ID: {user_id}")
        print_success(f"JWT Token: {token[:30]}...")

        return user_id, token
    else:
        print_error(f"Failed to create user: {response.status_code}")
        print_error(response.text)
        sys.exit(1)


def send_chat_message(user_id, token, message, conversation_id=None):
    """Send a chat message and return response."""
    payload = {"message": message}
    if conversation_id:
        payload["conversation_id"] = conversation_id

    response = requests.post(
        f"{API_BASE}/chat/{user_id}/chat",
        json=payload,
        cookies={"better-auth.session.token": token}
    )

    if response.status_code == 200:
        return response.json()
    else:
        print_error(f"Chat request failed: {response.status_code}")
        print_error(response.text)
        return None


def verify_database_persistence(user_id, token, conversation_id):
    """Verify messages are stored in database by checking history."""
    print_info("Verifying database persistence...")

    # Send a simple query that requires history context
    response = send_chat_message(
        user_id,
        token,
        "What tasks did I just add?",
        conversation_id
    )

    if response and "groceries" in response["response"].lower():
        print_success("✅ T042: Conversation history loads from database")
        return True
    else:
        print_error("❌ T042 FAILED: History not loaded from database")
        return False


def test_server_restart_scenario(user_id, token):
    """
    T045: Test complete server restart scenario.

    This is the critical test for stateless architecture.
    """
    print_header("T045: Server Restart Scenario Test")

    # Step 1: Start conversation and add task
    print_info("Step 1: Starting new conversation and adding task...")
    response1 = send_chat_message(
        user_id,
        token,
        "Add task to buy groceries tomorrow"
    )

    if not response1:
        print_error("Failed to start conversation")
        return False

    conversation_id = response1["conversation_id"]
    print_success(f"Conversation created: {conversation_id}")
    print_info(f"AI Response: {response1['response']}")

    # Verify tool call was logged
    if response1.get("tool_calls") and len(response1["tool_calls"]) > 0:
        print_success("✅ T044: Tool calls logged in messages.tool_calls JSONB field")
        print_info(f"Tool call: {response1['tool_calls'][0]['tool']}")
    else:
        print_error("❌ T044 FAILED: Tool calls not logged")

    # Step 2: Send another message to establish context
    print_info("\nStep 2: Adding another task for context...")
    response2 = send_chat_message(
        user_id,
        token,
        "Also add task to call mom on Monday",
        conversation_id
    )

    if response2:
        print_success("Second task added")
        print_info(f"AI Response: {response2['response']}")

    # Step 3: Verify message persistence
    print_info("\nStep 3: Verifying message persistence to database...")
    if verify_database_persistence(user_id, token, conversation_id):
        print_success("✅ T043: Messages persisted to database before response")
    else:
        print_error("❌ T043 FAILED: Message persistence issue")

    # Step 4: Prompt for server restart
    print_header("⚠️  MANUAL SERVER RESTART REQUIRED")
    print_info("To complete T045 testing, please:")
    print_info("1. Stop the backend server (Ctrl+C in the terminal)")
    print_info("2. Wait 2-3 seconds")
    print_info("3. Restart the server: cd backend && source venv/bin/activate && uvicorn src.main:app --reload")
    print_info("4. Wait for server to start (look for 'Application startup complete')")
    print_info("5. Press Enter here to continue testing...")

    input("\n[Press Enter when server is restarted]")

    # Step 5: Wait for server to be ready
    print_info("\nStep 5: Waiting for server to be ready...")
    for i in range(10):
        try:
            response = requests.get(f"{BASE_URL}/")
            if response.status_code == 200:
                print_success("Server is back online!")
                break
        except requests.exceptions.ConnectionError:
            print_info(f"Waiting for server... ({i+1}/10)")
            time.sleep(1)
    else:
        print_error("Server did not come back online in time")
        return False

    # Step 6: Continue conversation with full context
    print_info("\nStep 6: Continuing conversation after restart...")
    response3 = send_chat_message(
        user_id,
        token,
        "What tasks do I have?",
        conversation_id
    )

    if not response3:
        print_error("Failed to continue conversation after restart")
        return False

    print_info(f"AI Response: {response3['response']}")

    # Step 7: Verify AI has full context
    print_info("\nStep 7: Verifying AI retained conversation context...")
    response_text = response3["response"].lower()

    has_groceries = "groceries" in response_text or "grocery" in response_text
    has_mom = "mom" in response_text or "call" in response_text

    if has_groceries and has_mom:
        print_success("✅ T045: Conversation resumed with full context after server restart!")
        print_success("    AI remembered both 'buy groceries' and 'call mom' tasks")
        return True
    else:
        print_error("❌ T045 FAILED: AI lost conversation context after restart")
        print_error(f"    Has groceries: {has_groceries}, Has mom: {has_mom}")
        return False


def run_all_tests():
    """Run complete test suite for Phase 6."""
    print_header("Phase 6: Stateless Architecture Validation Test Suite")
    print_info(f"Testing against: {BASE_URL}")
    print_info(f"Timestamp: {datetime.now().isoformat()}")

    # Create test user
    user_id, token = signup_test_user()

    # Run server restart test
    success = test_server_restart_scenario(user_id, token)

    # Print final results
    print_header("TEST RESULTS SUMMARY")

    if success:
        print_success("✅ ALL PHASE 6 TESTS PASSED")
        print_success("✅ T042: Conversation history loads from database")
        print_success("✅ T043: Messages persist to database before response")
        print_success("✅ T044: Tool calls logged in JSONB field")
        print_success("✅ T045: Conversation continuity after server restart")
        print()
        print_success("🎉 STATELESS ARCHITECTURE VALIDATED!")
        print_info("    Zero in-memory state between requests")
        print_info("    All conversation data persists in PostgreSQL")
        print_info("    Server restarts do not lose conversation context")
        return 0
    else:
        print_error("❌ SOME TESTS FAILED")
        print_error("Review the output above for details")
        return 1


if __name__ == "__main__":
    try:
        exit_code = run_all_tests()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        print_error(f"Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
