"""
Environment variable inspector for diagnostic agent.

This tool validates environment configuration for both frontend and backend,
checking for required variables and proper URL formats.
"""

import os
import re
from typing import Dict, Any, List, Optional


def inspect_environment() -> Dict[str, Any]:
    """
    Inspect and validate environment variables.

    This function checks:
    - Frontend NEXT_PUBLIC_API_URL configuration
    - Backend required environment variables
    - URL format validation
    - Port matching between frontend and backend

    Returns:
        dict: EnvironmentCheckResult with the following structure:
            {
                "frontend_backend_url": str | None,
                "frontend_backend_url_valid": bool,
                "backend_port_matches": bool,
                "openai_api_key_present": bool,
                "database_url_present": bool,
                "better_auth_secret_present": bool,
                "missing_vars": List[str],
                "invalid_vars": List[dict]
            }

    Example (Valid):
        >>> result = inspect_environment()
        >>> print(result)
        {
            "frontend_backend_url": "http://localhost:8000",
            "frontend_backend_url_valid": True,
            "backend_port_matches": True,
            "openai_api_key_present": True,
            "database_url_present": True,
            "better_auth_secret_present": True,
            "missing_vars": [],
            "invalid_vars": []
        }

    Example (Invalid - Port mismatch):
        >>> result = inspect_environment()
        >>> print(result)
        {
            "frontend_backend_url": "http://localhost:8001",
            "frontend_backend_url_valid": True,
            "backend_port_matches": False,
            "openai_api_key_present": True,
            "database_url_present": True,
            "better_auth_secret_present": True,
            "missing_vars": [],
            "invalid_vars": [
                {
                    "name": "NEXT_PUBLIC_API_URL",
                    "issue": "Port 8001 does not match backend port 8000"
                }
            ]
        }
    """
    result: Dict[str, Any] = {
        "frontend_backend_url": None,
        "frontend_backend_url_valid": False,
        "backend_port_matches": False,
        "openai_api_key_present": False,
        "database_url_present": False,
        "better_auth_secret_present": False,
        "missing_vars": [],
        "invalid_vars": []
    }

    # Check frontend NEXT_PUBLIC_API_URL
    frontend_backend_url = os.getenv("NEXT_PUBLIC_API_URL")
    result["frontend_backend_url"] = frontend_backend_url

    if frontend_backend_url:
        # Validate URL format
        is_valid = _validate_url_format(frontend_backend_url)
        result["frontend_backend_url_valid"] = is_valid

        if is_valid:
            # Check port matching
            frontend_port = _extract_port_from_url(frontend_backend_url)
            backend_port = _get_backend_port()

            if frontend_port and backend_port:
                result["backend_port_matches"] = (frontend_port == backend_port)

                if not result["backend_port_matches"]:
                    result["invalid_vars"].append({
                        "name": "NEXT_PUBLIC_API_URL",
                        "issue": f"Port {frontend_port} does not match backend port {backend_port}"
                    })
            else:
                result["backend_port_matches"] = False
        else:
            result["invalid_vars"].append({
                "name": "NEXT_PUBLIC_API_URL",
                "issue": "Invalid URL format (must include protocol, host, and port)"
            })
    else:
        result["missing_vars"].append("NEXT_PUBLIC_API_URL")

    # Check backend required environment variables
    openai_api_key = os.getenv("OPENAI_API_KEY")
    result["openai_api_key_present"] = bool(openai_api_key)
    if not openai_api_key:
        result["missing_vars"].append("OPENAI_API_KEY")

    database_url = os.getenv("DATABASE_URL")
    result["database_url_present"] = bool(database_url)
    if not database_url:
        result["missing_vars"].append("DATABASE_URL")

    better_auth_secret = os.getenv("BETTER_AUTH_SECRET")
    result["better_auth_secret_present"] = bool(better_auth_secret)
    if not better_auth_secret:
        result["missing_vars"].append("BETTER_AUTH_SECRET")

    return result


def _validate_url_format(url: str) -> bool:
    """
    Validate URL format.

    Valid URLs must include:
    - Protocol: http:// or https://
    - Host: localhost, 127.0.0.1, or domain name
    - Port: :8000, :3000, etc.

    Args:
        url: URL string to validate

    Returns:
        bool: True if URL format is valid

    Examples:
        >>> _validate_url_format("http://localhost:8000")
        True
        >>> _validate_url_format("localhost:8000")  # Missing protocol
        False
        >>> _validate_url_format("http://localhost")  # Missing port
        False
    """
    # URL pattern: protocol + host + port
    url_pattern = r'^https?://[a-zA-Z0-9.-]+(:\d+)$'
    return bool(re.match(url_pattern, url))


def _extract_port_from_url(url: str) -> Optional[str]:
    """
    Extract port number from URL.

    Args:
        url: URL string (e.g., "http://localhost:8000")

    Returns:
        str | None: Port number or None if not found

    Examples:
        >>> _extract_port_from_url("http://localhost:8000")
        "8000"
        >>> _extract_port_from_url("http://localhost")
        None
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


def _get_backend_port() -> Optional[str]:
    """
    Get the backend port from environment or default.

    Checks:
    1. PORT environment variable
    2. Default to "8000" (standard FastAPI port)

    Returns:
        str: Backend port number
    """
    # Check PORT environment variable
    port = os.getenv("PORT")
    if port:
        return port

    # Default to 8000 (standard FastAPI port)
    return "8000"
