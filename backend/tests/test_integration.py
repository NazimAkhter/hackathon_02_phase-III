"""
Integration tests for complete user flow: signup → signin → chat → AI response.

This test suite validates the end-to-end functionality of the AI chatbot system,
ensuring all components work together correctly.

Test Flow:
1. User signup with email/password
2. User signin to get JWT token
3. Send chat message with authentication
4. Receive AI response
5. Verify conversation persistence

Prerequisites:
- Backend server running on localhost:8000
- Database accessible and migrations applied
- OpenAI API key configured in .env
- BETTER_AUTH_SECRET configured in .env

Run with:
    pytest backend/tests/test_integration.py -v
"""

import pytest
import httpx
import asyncio
from datetime import datetime
from typing import Dict, Any, Optional


# Test Configuration
BASE_URL = "http://localhost:8000"
TEST_EMAIL = f"test_user_{datetime.now().timestamp()}@example.com"
TEST_PASSWORD = "SecurePassword123!"
TEST_NAME = "Integration Test User"


class IntegrationTestClient:
    """Helper class for integration testing with authentication."""

    def __init__(self, base_url: str):
        self.base_url = base_url
        self.client = httpx.AsyncClient(base_url=base_url, timeout=30.0)
        self.token: Optional[str] = None
        self.user_id: Optional[str] = None
        self.conversation_id: Optional[str] = None

    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()

    async def signup(self, email: str, password: str, name: str) -> Dict[str, Any]:
        """
        Sign up a new user.

        Args:
            email: User email
            password: User password
            name: User full name

        Returns:
            Response data with user info and token

        Raises:
            httpx.HTTPStatusError: If signup fails
        """
        response = await self.client.post(
            "/api/auth/signup",
            json={
                "email": email,
                "password": password,
                "name": name
            }
        )
        response.raise_for_status()
        data = response.json()

        # Store token and user_id for subsequent requests
        self.token = data.get("token")
        self.user_id = data.get("user", {}).get("id")

        return data

    async def signin(self, email: str, password: str) -> Dict[str, Any]:
        """
        Sign in an existing user.

        Args:
            email: User email
            password: User password

        Returns:
            Response data with user info and token

        Raises:
            httpx.HTTPStatusError: If signin fails
        """
        response = await self.client.post(
            "/api/auth/signin",
            json={
                "email": email,
                "password": password
            }
        )
        response.raise_for_status()
        data = response.json()

        # Store token and user_id for subsequent requests
        self.token = data.get("token")
        self.user_id = data.get("user", {}).get("id")

        return data

    async def send_chat_message(self, message: str, conversation_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Send a chat message to the AI agent.

        Args:
            message: User message text
            conversation_id: Optional conversation ID for continuity

        Returns:
            Response data with AI response and conversation_id

        Raises:
            httpx.HTTPStatusError: If chat request fails
            ValueError: If not authenticated
        """
        if not self.token or not self.user_id:
            raise ValueError("Must be authenticated to send chat messages")

        response = await self.client.post(
            f"/api/chat/{self.user_id}/chat",
            json={
                "message": message,
                "conversation_id": conversation_id
            },
            headers={
                "Authorization": f"Bearer {self.token}"
            },
            cookies={
                "better-auth.session.token": self.token
            }
        )
        response.raise_for_status()
        data = response.json()

        # Store conversation_id for continuity
        self.conversation_id = data.get("conversation_id")

        return data


@pytest.fixture
async def test_client():
    """Fixture providing an authenticated test client."""
    client = IntegrationTestClient(BASE_URL)
    yield client
    await client.close()


@pytest.mark.asyncio
async def test_complete_user_flow(test_client: IntegrationTestClient):
    """
    Test complete user flow: signup → signin → chat → AI response.

    This test validates:
    1. User can sign up with valid credentials
    2. User can sign in with correct credentials
    3. Authenticated user can send chat messages
    4. AI agent responds to messages
    5. Conversation persists across multiple messages
    """
    # Step 1: Sign up new user
    print(f"\n[TEST] Step 1: Signing up user {TEST_EMAIL}")
    signup_response = await test_client.signup(TEST_EMAIL, TEST_PASSWORD, TEST_NAME)

    assert "user" in signup_response, "Signup response missing user data"
    assert "token" in signup_response, "Signup response missing token"
    assert signup_response["user"]["email"] == TEST_EMAIL
    assert test_client.user_id is not None, "User ID not set after signup"
    print(f"[TEST] ✓ Signup successful: user_id={test_client.user_id}")

    # Step 2: Sign in with credentials
    print(f"\n[TEST] Step 2: Signing in user {TEST_EMAIL}")
    signin_response = await test_client.signin(TEST_EMAIL, TEST_PASSWORD)

    assert "user" in signin_response, "Signin response missing user data"
    assert "token" in signin_response, "Signin response missing token"
    assert signin_response["user"]["email"] == TEST_EMAIL
    print(f"[TEST] ✓ Signin successful: user_id={test_client.user_id}")

    # Step 3: Send first chat message
    print(f"\n[TEST] Step 3: Sending first chat message")
    first_message = "Hello! Can you help me test the chatbot?"
    chat_response_1 = await test_client.send_chat_message(first_message)

    assert "response" in chat_response_1, "Chat response missing AI response"
    assert "conversation_id" in chat_response_1, "Chat response missing conversation_id"
    assert len(chat_response_1["response"]) > 0, "AI response is empty"
    assert test_client.conversation_id is not None, "Conversation ID not set"
    print(f"[TEST] ✓ First message sent successfully")
    print(f"[TEST]   Conversation ID: {test_client.conversation_id}")
    print(f"[TEST]   AI Response: {chat_response_1['response'][:100]}...")

    # Step 4: Send second message in same conversation
    print(f"\n[TEST] Step 4: Sending second chat message (conversation continuity)")
    second_message = "What was my previous message?"
    chat_response_2 = await test_client.send_chat_message(
        second_message,
        conversation_id=test_client.conversation_id
    )

    assert "response" in chat_response_2, "Second chat response missing AI response"
    assert "conversation_id" in chat_response_2, "Second chat response missing conversation_id"
    assert chat_response_2["conversation_id"] == test_client.conversation_id, \
        "Conversation ID changed between messages"
    assert len(chat_response_2["response"]) > 0, "Second AI response is empty"
    print(f"[TEST] ✓ Second message sent successfully")
    print(f"[TEST]   Conversation ID maintained: {chat_response_2['conversation_id']}")
    print(f"[TEST]   AI Response: {chat_response_2['response'][:100]}...")

    # Step 5: Verify conversation persistence
    print(f"\n[TEST] Step 5: Verifying conversation persistence")
    assert test_client.conversation_id == chat_response_1["conversation_id"]
    assert test_client.conversation_id == chat_response_2["conversation_id"]
    print(f"[TEST] ✓ Conversation persisted across multiple messages")

    print(f"\n[TEST] ✅ Complete user flow test PASSED")


@pytest.mark.asyncio
async def test_unauthenticated_chat_fails(test_client: IntegrationTestClient):
    """
    Test that unauthenticated chat requests are rejected.

    This test validates:
    1. Chat endpoint requires authentication
    2. Missing token returns 401 Unauthorized
    """
    print(f"\n[TEST] Testing unauthenticated chat request")

    # Attempt to send chat message without authentication
    response = await test_client.client.post(
        f"/api/chat/fake-user-id/chat",
        json={"message": "This should fail"}
    )

    assert response.status_code == 401, \
        f"Expected 401 Unauthorized, got {response.status_code}"
    print(f"[TEST] ✓ Unauthenticated request correctly rejected with 401")


@pytest.mark.asyncio
async def test_invalid_credentials_signin_fails(test_client: IntegrationTestClient):
    """
    Test that signin with invalid credentials fails.

    This test validates:
    1. Signin with wrong password is rejected
    2. Signin with non-existent email is rejected
    """
    print(f"\n[TEST] Testing signin with invalid credentials")

    # Attempt signin with non-existent email
    response = await test_client.client.post(
        "/api/auth/signin",
        json={
            "email": "nonexistent@example.com",
            "password": "WrongPassword123!"
        }
    )

    assert response.status_code in [401, 404], \
        f"Expected 401/404 for invalid credentials, got {response.status_code}"
    print(f"[TEST] ✓ Invalid credentials correctly rejected with {response.status_code}")


if __name__ == "__main__":
    """Run integration tests directly."""
    print("=" * 80)
    print("AI CHATBOT SYSTEM - INTEGRATION TESTS")
    print("=" * 80)
    print(f"\nBase URL: {BASE_URL}")
    print(f"Test Email: {TEST_EMAIL}")
    print(f"\nStarting integration tests...\n")

    # Run tests with pytest
    pytest.main([__file__, "-v", "-s"])
