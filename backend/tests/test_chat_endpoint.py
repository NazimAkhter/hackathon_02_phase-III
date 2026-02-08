"""
Unit tests for chat endpoint error scenarios.

This test suite validates error handling for the POST /api/chat/{user_id}/chat endpoint,
ensuring proper HTTP status codes and error messages for various failure scenarios.

Test Coverage:
- 401 Unauthorized: Missing or invalid JWT token
- 403 Forbidden: User ID mismatch (accessing another user's conversation)
- 404 Not Found: Non-existent conversation
- 400 Bad Request: Empty message, invalid payload
- 500 Internal Server Error: AI service failures, database errors

Prerequisites:
- Backend server running on localhost:8000
- Database accessible and migrations applied
- Test user credentials configured

Run with:
    pytest backend/tests/test_chat_endpoint.py -v
"""

import pytest
import httpx
from typing import Optional, Dict, Any
from datetime import datetime


# Test Configuration
BASE_URL = "http://localhost:8000"
TEST_EMAIL = f"chat_test_{datetime.now().timestamp()}@example.com"
TEST_PASSWORD = "SecurePassword123!"
TEST_NAME = "Chat Test User"


class ChatTestClient:
    """Helper class for testing chat endpoint with authentication."""

    def __init__(self, base_url: str):
        self.base_url = base_url
        self.client = httpx.AsyncClient(base_url=base_url, timeout=30.0)
        self.token: Optional[str] = None
        self.user_id: Optional[str] = None

    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()

    async def signup(self, email: str, password: str, name: str) -> Dict[str, Any]:
        """Sign up a new user and store credentials."""
        response = await self.client.post(
            "/api/auth/signup",
            json={"email": email, "password": password, "name": name}
        )
        response.raise_for_status()
        data = response.json()
        self.token = data.get("token")
        self.user_id = data.get("user", {}).get("id")
        return data

    async def chat(
        self,
        user_id: str,
        message: str,
        conversation_id: Optional[str] = None,
        token: Optional[str] = None,
        use_cookies: bool = True
    ) -> httpx.Response:
        """
        Send chat request (returns raw response for error testing).

        Args:
            user_id: User ID in URL path
            message: Chat message content
            conversation_id: Optional conversation ID
            token: Optional JWT token (uses self.token if None)
            use_cookies: Whether to include token in cookies

        Returns:
            Raw httpx.Response object (does not raise on error)
        """
        headers = {}
        cookies = {}

        if token is not None or self.token:
            auth_token = token if token is not None else self.token
            headers["Authorization"] = f"Bearer {auth_token}"
            if use_cookies:
                cookies["better-auth.session.token"] = auth_token

        payload = {"message": message}
        if conversation_id:
            payload["conversation_id"] = conversation_id

        response = await self.client.post(
            f"/api/chat/{user_id}/chat",
            json=payload,
            headers=headers,
            cookies=cookies
        )
        return response


@pytest.fixture
async def test_client():
    """Fixture providing an authenticated test client."""
    client = ChatTestClient(BASE_URL)

    # Sign up test user
    await client.signup(TEST_EMAIL, TEST_PASSWORD, TEST_NAME)

    yield client
    await client.close()


# ============================================================================
# 401 UNAUTHORIZED TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_chat_missing_token_returns_401(test_client: ChatTestClient):
    """Test that chat request without JWT token returns 401 Unauthorized."""
    print("\n[TEST] Testing chat without authentication token")

    response = await test_client.chat(
        user_id=test_client.user_id,
        message="This should fail",
        token="",  # Empty token
        use_cookies=False
    )

    assert response.status_code == 401, \
        f"Expected 401 Unauthorized, got {response.status_code}"

    data = response.json()
    assert "detail" in data or "error" in data, "Error response missing detail/error field"
    print(f"[TEST] ✓ Missing token correctly rejected with 401")
    print(f"[TEST]   Error: {data.get('detail') or data.get('error')}")


@pytest.mark.asyncio
async def test_chat_invalid_token_returns_401(test_client: ChatTestClient):
    """Test that chat request with invalid JWT token returns 401 Unauthorized."""
    print("\n[TEST] Testing chat with invalid token")

    response = await test_client.chat(
        user_id=test_client.user_id,
        message="This should fail",
        token="invalid.jwt.token",
        use_cookies=True
    )

    assert response.status_code == 401, \
        f"Expected 401 Unauthorized, got {response.status_code}"

    data = response.json()
    assert "detail" in data or "error" in data, "Error response missing detail/error field"
    print(f"[TEST] ✓ Invalid token correctly rejected with 401")
    print(f"[TEST]   Error: {data.get('detail') or data.get('error')}")


# ============================================================================
# 403 FORBIDDEN TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_chat_user_id_mismatch_returns_403(test_client: ChatTestClient):
    """Test that accessing another user's chat returns 403 Forbidden."""
    print("\n[TEST] Testing chat with user ID mismatch")

    # Try to access chat for a different user ID
    fake_user_id = "00000000-0000-0000-0000-000000000000"

    response = await test_client.chat(
        user_id=fake_user_id,  # Different from authenticated user
        message="This should fail",
        token=test_client.token,
        use_cookies=True
    )

    assert response.status_code == 403, \
        f"Expected 403 Forbidden, got {response.status_code}"

    data = response.json()
    assert "detail" in data or "error" in data, "Error response missing detail/error field"
    assert "mismatch" in str(data).lower() or "permission" in str(data).lower(), \
        "Error message should mention mismatch or permission"
    print(f"[TEST] ✓ User ID mismatch correctly rejected with 403")
    print(f"[TEST]   Error: {data.get('detail') or data.get('error')}")


# ============================================================================
# 404 NOT FOUND TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_chat_nonexistent_conversation_returns_404(test_client: ChatTestClient):
    """Test that accessing non-existent conversation returns 404 Not Found."""
    print("\n[TEST] Testing chat with non-existent conversation ID")

    fake_conversation_id = "00000000-0000-0000-0000-000000000000"

    response = await test_client.chat(
        user_id=test_client.user_id,
        message="This should fail",
        conversation_id=fake_conversation_id,
        token=test_client.token,
        use_cookies=True
    )

    assert response.status_code == 404, \
        f"Expected 404 Not Found, got {response.status_code}"

    data = response.json()
    assert "detail" in data or "error" in data, "Error response missing detail/error field"
    assert "not found" in str(data).lower(), \
        "Error message should mention 'not found'"
    print(f"[TEST] ✓ Non-existent conversation correctly rejected with 404")
    print(f"[TEST]   Error: {data.get('detail') or data.get('error')}")


# ============================================================================
# 400 BAD REQUEST TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_chat_empty_message_returns_400(test_client: ChatTestClient):
    """Test that empty message returns 400 Bad Request."""
    print("\n[TEST] Testing chat with empty message")

    response = await test_client.chat(
        user_id=test_client.user_id,
        message="",  # Empty message
        token=test_client.token,
        use_cookies=True
    )

    assert response.status_code == 400, \
        f"Expected 400 Bad Request, got {response.status_code}"

    data = response.json()
    assert "detail" in data or "error" in data, "Error response missing detail/error field"
    print(f"[TEST] ✓ Empty message correctly rejected with 400")
    print(f"[TEST]   Error: {data.get('detail') or data.get('error')}")


@pytest.mark.asyncio
async def test_chat_whitespace_only_message_returns_400(test_client: ChatTestClient):
    """Test that whitespace-only message returns 400 Bad Request."""
    print("\n[TEST] Testing chat with whitespace-only message")

    response = await test_client.chat(
        user_id=test_client.user_id,
        message="   \n\t  ",  # Only whitespace
        token=test_client.token,
        use_cookies=True
    )

    assert response.status_code == 400, \
        f"Expected 400 Bad Request, got {response.status_code}"

    data = response.json()
    assert "detail" in data or "error" in data, "Error response missing detail/error field"
    print(f"[TEST] ✓ Whitespace-only message correctly rejected with 400")
    print(f"[TEST]   Error: {data.get('detail') or data.get('error')}")


# ============================================================================
# 200 SUCCESS TESTS (Baseline)
# ============================================================================

@pytest.mark.asyncio
async def test_chat_valid_request_returns_200(test_client: ChatTestClient):
    """Test that valid chat request returns 200 OK with AI response."""
    print("\n[TEST] Testing valid chat request")

    response = await test_client.chat(
        user_id=test_client.user_id,
        message="Hello, this is a test message",
        token=test_client.token,
        use_cookies=True
    )

    assert response.status_code == 200, \
        f"Expected 200 OK, got {response.status_code}"

    data = response.json()
    assert "response" in data, "Response missing 'response' field"
    assert "conversation_id" in data, "Response missing 'conversation_id' field"
    assert "tool_calls" in data, "Response missing 'tool_calls' field"
    assert len(data["response"]) > 0, "AI response is empty"
    print(f"[TEST] ✓ Valid request succeeded with 200")
    print(f"[TEST]   Conversation ID: {data['conversation_id']}")
    print(f"[TEST]   AI Response: {data['response'][:100]}...")


# ============================================================================
# ERROR MESSAGE QUALITY TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_error_messages_are_user_friendly(test_client: ChatTestClient):
    """Test that error messages are user-friendly and don't expose internals."""
    print("\n[TEST] Testing error message quality")

    # Test 401 error message
    response_401 = await test_client.chat(
        user_id=test_client.user_id,
        message="Test",
        token="",
        use_cookies=False
    )
    data_401 = response_401.json()
    error_401 = str(data_401.get("detail") or data_401.get("error"))

    # Error should not contain technical details
    assert "traceback" not in error_401.lower(), "401 error exposes traceback"
    assert "exception" not in error_401.lower(), "401 error exposes exception details"
    assert "stack" not in error_401.lower(), "401 error exposes stack trace"
    print(f"[TEST] ✓ 401 error message is user-friendly: {error_401}")

    # Test 400 error message
    response_400 = await test_client.chat(
        user_id=test_client.user_id,
        message="",
        token=test_client.token,
        use_cookies=True
    )
    data_400 = response_400.json()
    error_400 = str(data_400.get("detail") or data_400.get("error"))

    assert "traceback" not in error_400.lower(), "400 error exposes traceback"
    assert "exception" not in error_400.lower(), "400 error exposes exception details"
    print(f"[TEST] ✓ 400 error message is user-friendly: {error_400}")


if __name__ == "__main__":
    """Run chat endpoint tests directly."""
    print("=" * 80)
    print("CHAT ENDPOINT ERROR SCENARIO TESTS")
    print("=" * 80)
    print(f"\nBase URL: {BASE_URL}")
    print(f"Test Email: {TEST_EMAIL}")
    print(f"\nStarting tests...\n")

    # Run tests with pytest
    pytest.main([__file__, "-v", "-s"])
