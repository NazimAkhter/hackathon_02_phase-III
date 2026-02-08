"""
Health check tool for backend diagnostic agent.

This tool sends HTTP requests to the backend health endpoint
to verify availability and component status.
"""

import httpx
import time
from typing import Dict, Any, Optional


async def check_backend_health(backend_url: str) -> Dict[str, Any]:
    """
    Check backend health by calling the /health endpoint.

    This function verifies backend reachability and parses health status
    for database, API, and authentication services.

    Args:
        backend_url: Base URL of the backend (e.g., "http://localhost:8000")

    Returns:
        dict: BackendHealthResult with the following structure:
            {
                "is_reachable": bool,
                "base_url": str,
                "response_time_ms": int | None,
                "status_code": int | None,
                "database_status": "connected" | "disconnected" | "unknown",
                "database_response_time_ms": int | None,
                "api_status": "healthy" | "unhealthy",
                "api_endpoints_count": int | None,
                "auth_service_status": "healthy" | "unhealthy",
                "jwt_secret_configured": bool | None,
                "error_message": str | None
            }

    Example (Healthy):
        >>> result = await check_backend_health("http://localhost:8000")
        >>> print(result)
        {
            "is_reachable": True,
            "base_url": "http://localhost:8000",
            "response_time_ms": 45,
            "status_code": 200,
            "database_status": "connected",
            "database_response_time_ms": 28,
            "api_status": "healthy",
            "api_endpoints_count": 12,
            "auth_service_status": "healthy",
            "jwt_secret_configured": True,
            "error_message": None
        }

    Example (Unreachable):
        >>> result = await check_backend_health("http://localhost:8001")
        >>> print(result)
        {
            "is_reachable": False,
            "base_url": "http://localhost:8001",
            "response_time_ms": None,
            "status_code": None,
            "database_status": "unknown",
            "database_response_time_ms": None,
            "api_status": "unhealthy",
            "api_endpoints_count": None,
            "auth_service_status": "unhealthy",
            "jwt_secret_configured": None,
            "error_message": "Connection refused: Backend not running on port 8001"
        }
    """
    # Normalize backend URL (remove trailing slash)
    base_url = backend_url.rstrip("/")
    health_url = f"{base_url}/api/health"

    # Initialize result with default values
    result: Dict[str, Any] = {
        "is_reachable": False,
        "base_url": base_url,
        "response_time_ms": None,
        "status_code": None,
        "database_status": "unknown",
        "database_response_time_ms": None,
        "api_status": "unhealthy",
        "api_endpoints_count": None,
        "auth_service_status": "unhealthy",
        "jwt_secret_configured": None,
        "error_message": None
    }

    try:
        # Create HTTP client with timeout
        async with httpx.AsyncClient(timeout=5.0) as client:
            # Measure response time
            start_time = time.time()
            response = await client.get(health_url)
            end_time = time.time()

            # Calculate response time in milliseconds
            response_time_ms = int((end_time - start_time) * 1000)

            # Update result with response data
            result["is_reachable"] = True
            result["response_time_ms"] = response_time_ms
            result["status_code"] = response.status_code

            # Parse health response if successful
            if response.status_code == 200:
                health_data = response.json()

                # Extract database health
                database = health_data.get("database", {})
                result["database_status"] = database.get("status", "unknown")
                result["database_response_time_ms"] = database.get("response_time_ms")

                # Extract API health
                api = health_data.get("api", {})
                result["api_status"] = api.get("status", "unhealthy")
                result["api_endpoints_count"] = api.get("endpoints_registered")

                # Extract auth service health
                auth_service = health_data.get("auth_service", {})
                result["auth_service_status"] = auth_service.get("status", "unhealthy")
                result["jwt_secret_configured"] = auth_service.get("jwt_secret_configured")

    except httpx.ConnectError as e:
        # Connection refused - backend not running
        port = _extract_port_from_url(base_url)
        result["error_message"] = f"Connection refused: Backend not running on port {port}"

    except httpx.TimeoutException:
        # Request timed out
        result["error_message"] = "Request timeout: Backend took longer than 5 seconds to respond"

    except httpx.HTTPError as e:
        # Other HTTP errors
        result["error_message"] = f"HTTP error: {str(e)}"

    except Exception as e:
        # Unexpected errors
        result["error_message"] = f"Unexpected error: {str(e)}"

    return result


def _extract_port_from_url(url: str) -> Optional[str]:
    """
    Extract port number from URL.

    Args:
        url: URL string (e.g., "http://localhost:8000")

    Returns:
        str | None: Port number or None if not found
    """
    try:
        if ":" in url:
            # Split on last colon to get port
            parts = url.rsplit(":", 1)
            if len(parts) == 2:
                # Remove any path suffix
                port = parts[1].split("/")[0]
                return port
    except Exception:
        pass
    return None
