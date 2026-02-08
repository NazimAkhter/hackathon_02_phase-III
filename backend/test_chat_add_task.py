#!/usr/bin/env python3
"""
Test script for AI chatbot task creation functionality.

This script tests the complete flow:
1. Create a test user (signup)
2. Sign in to get JWT token
3. Send chat message to add a task
4. Verify task was created
5. Clean up test data

Usage:
    python test_chat_add_task.py
"""

import requests
import json
import time
from datetime import datetime
from uuid import uuid4

# Configuration
BASE_URL = "http://localhost:8000"
TEST_EMAIL = f"test_{uuid4().hex[:8]}@example.com"
TEST_PASSWORD = "TestPassword123!"

# Colors for terminal output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"


def print_step(step_num, description):
    """Print a step header."""
    print(f"\n{BLUE}{'=' * 80}{RESET}")
    print(f"{BLUE}Step {step_num}: {description}{RESET}")
    print(f"{BLUE}{'=' * 80}{RESET}")


def print_success(message):
    """Print a success message."""
    print(f"{GREEN}✓ {message}{RESET}")


def print_error(message):
    """Print an error message."""
    print(f"{RED}✗ {message}{RESET}")


def print_info(message):
    """Print an info message."""
    print(f"{YELLOW}ℹ {message}{RESET}")


def test_health_check():
    """Test that the backend server is running."""
    print_step(1, "Health Check")

    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print_success(f"Backend is running: {data['message']}")
            print_info(f"Environment: {data['environment']}")
            print_info(f"CORS Origins: {data['cors_origins']}")
            return True
        else:
            print_error(f"Health check failed with status {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print_error(f"Cannot connect to backend: {e}")
        print_info("Make sure the backend is running: cd backend && ./venv/bin/uvicorn src.main:app --reload")
        return False


def test_signup():
    """Create a test user account."""
    print_step(2, "User Signup")

    payload = {
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    }

    try:
        response = requests.post(
            f"{BASE_URL}/api/auth/signup",
            json=payload,
            timeout=30  # Increased timeout for first signup (bcrypt hashing is slow)
        )

        if response.status_code in [200, 201]:  # Accept both 200 and 201
            data = response.json()
            print_success(f"User created: {TEST_EMAIL}")
            print_info(f"User ID: {data.get('user', {}).get('id', 'N/A')}")
            # Extract token from JSON response if present
            if 'token' in data:
                print_info(f"Token received in JSON response")
                return {
                    'token': data['token'],
                    'user_id': data.get('user', {}).get('id'),
                    'user': data.get('user', {})
                }
            return data
        elif response.status_code == 400:
            print_error("User already exists or validation failed")
            print_info("Attempting to sign in with existing user...")
            return None
        else:
            print_error(f"Signup failed with status {response.status_code}")
            print_error(f"Response: {response.text}")
            return None
    except requests.exceptions.RequestException as e:
        print_error(f"Signup request failed: {e}")
        return None


def test_signin():
    """Sign in and get JWT token."""
    print_step(3, "User Sign In")

    payload = {
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    }

    try:
        response = requests.post(
            f"{BASE_URL}/api/auth/signin",
            json=payload,
            timeout=10
        )

        if response.status_code == 200:
            # Try to extract token from JSON response first
            data = response.json()
            token = data.get('token')

            # Fallback to cookies if not in JSON
            if not token:
                token = response.cookies.get('token')

            if token:
                print_success(f"Sign in successful")
                print_info(f"JWT Token: {token[:20]}...{token[-20:]}")

                user_id = data.get('user', {}).get('id')
                print_info(f"User ID: {user_id}")

                return {
                    'token': token,
                    'user_id': user_id,
                    'user': data.get('user', {})
                }
            else:
                print_error("No token in response cookies")
                return None
        else:
            print_error(f"Sign in failed with status {response.status_code}")
            print_error(f"Response: {response.text}")
            return None
    except requests.exceptions.RequestException as e:
        print_error(f"Sign in request failed: {e}")
        return None


def test_chat_add_task(auth_data):
    """Send a chat message to add a task."""
    print_step(4, "Chat: Add Task via AI")

    user_id = auth_data['user_id']
    token = auth_data['token']

    # Test message to add a task
    test_message = "Add a task to buy groceries tomorrow"

    payload = {
        "message": test_message,
        "conversation_id": None  # New conversation
    }

    headers = {
        "Content-Type": "application/json"
    }

    # Send token as cookie (better-auth.session.token) instead of Authorization header
    cookies = {
        "better-auth.session.token": token
    }

    print_info(f"Sending message: '{test_message}'")
    print_info(f"Endpoint: POST /api/{user_id}/chat")

    try:
        start_time = time.time()
        response = requests.post(
            f"{BASE_URL}/api/{user_id}/chat",
            json=payload,
            headers=headers,
            cookies=cookies,  # Send token as cookie
            timeout=60  # AI processing can take time
        )
        elapsed_time = time.time() - start_time

        print_info(f"Response time: {elapsed_time:.2f}s")

        if response.status_code == 200:
            data = response.json()
            print_success("Chat request successful!")

            # Display AI response
            ai_response = data.get('response', '')
            print(f"\n{GREEN}AI Response:{RESET}")
            print(f"{ai_response}\n")

            # Check for tool calls
            tool_calls = data.get('tool_calls', [])
            if tool_calls:
                print_success(f"MCP Tools invoked: {len(tool_calls)} tool call(s)")
                for i, tool_call in enumerate(tool_calls, 1):
                    print_info(f"Tool {i}: {tool_call.get('name', 'Unknown')}")
                    print_info(f"  Arguments: {json.dumps(tool_call.get('arguments', {}), indent=2)}")
            else:
                print_error("No MCP tools were invoked!")

            # Display conversation ID
            conversation_id = data.get('conversation_id')
            print_info(f"Conversation ID: {conversation_id}")

            return data
        else:
            print_error(f"Chat request failed with status {response.status_code}")
            print_error(f"Response: {response.text}")
            return None
    except requests.exceptions.RequestException as e:
        print_error(f"Chat request failed: {e}")
        return None


def test_list_tasks(auth_data):
    """List tasks to verify the task was created."""
    print_step(5, "Verify Task Creation")

    user_id = auth_data['user_id']
    token = auth_data['token']

    # Send token as cookie
    cookies = {
        "better-auth.session.token": token
    }

    try:
        response = requests.get(
            f"{BASE_URL}/api/{user_id}/tasks",
            cookies=cookies,
            timeout=10
        )

        if response.status_code == 200:
            tasks = response.json()
            print_success(f"Retrieved {len(tasks)} task(s)")

            if tasks:
                print(f"\n{GREEN}Tasks:{RESET}")
                for task in tasks:
                    title = task.get('title', 'Untitled')
                    completed = task.get('completed', False)
                    status = "✓" if completed else "○"
                    print(f"  {status} {title}")
                    if task.get('description'):
                        print(f"    Description: {task.get('description')}")
                    if task.get('due_date'):
                        print(f"    Due: {task.get('due_date')}")
                    if task.get('priority'):
                        print(f"    Priority: {task.get('priority')}")
            else:
                print_error("No tasks found! Task creation may have failed.")

            return tasks
        else:
            print_error(f"Failed to list tasks: {response.status_code}")
            return None
    except requests.exceptions.RequestException as e:
        print_error(f"List tasks request failed: {e}")
        return None


def main():
    """Run the complete test flow."""
    print(f"\n{BLUE}{'=' * 80}{RESET}")
    print(f"{BLUE}AI Chatbot Task Creation Test{RESET}")
    print(f"{BLUE}{'=' * 80}{RESET}")
    print(f"{YELLOW}Test User: {TEST_EMAIL}{RESET}")
    print(f"{YELLOW}Timestamp: {datetime.now().isoformat()}{RESET}")

    # Step 1: Health check
    if not test_health_check():
        print_error("\nTest aborted: Backend not accessible")
        return False

    # Step 2: Signup
    signup_result = test_signup()

    # If signup returned auth data (token in response), use it
    if signup_result and 'token' in signup_result:
        auth_data = signup_result
        print_success("Using token from signup response")
    else:
        # Step 3: Signin (works even if signup failed due to existing user)
        auth_data = test_signin()
    if not auth_data:
        print_error("\nTest failed: Could not authenticate")
        return False

    # Step 4: Send chat message to add task
    chat_result = test_chat_add_task(auth_data)
    if not chat_result:
        print_error("\nTest failed: Chat request failed")
        return False

    # Step 5: Verify task was created
    print_info("\nWaiting 2 seconds for task to be persisted...")
    time.sleep(2)

    tasks = test_list_tasks(auth_data)

    # Final summary
    print(f"\n{BLUE}{'=' * 80}{RESET}")
    print(f"{BLUE}Test Summary{RESET}")
    print(f"{BLUE}{'=' * 80}{RESET}")

    if tasks and len(tasks) > 0:
        print_success("✓ All tests passed!")
        print_success("✓ AI chatbot successfully created a task")
        print_success(f"✓ {len(tasks)} task(s) found in database")
        return True
    else:
        print_error("✗ Test failed: Task was not created")
        print_info("Check the backend logs for errors")
        return False


if __name__ == "__main__":
    try:
        success = main()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print_error("\n\nTest interrupted by user")
        exit(1)
    except Exception as e:
        print_error(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
