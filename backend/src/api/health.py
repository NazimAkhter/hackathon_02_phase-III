"""
Health check API endpoint for system monitoring.

This module provides a comprehensive health check endpoint that reports:
- Database connectivity and response time
- API service status and registered endpoints
- Authentication service configuration

Used by diagnostic tools for automated health monitoring.
"""

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlmodel import Session, text
from datetime import datetime, timezone
import time
from typing import Dict, Any

from ..database import get_session
from ..config import settings


# Create router with health tag
router = APIRouter(
    tags=["Health"],
)


@router.get(
    "/health",
    summary="Get system health status",
    response_description="Comprehensive health status of all backend components",
    responses={
        200: {
            "description": "System health status (always returns 200, check status field for health)",
            "content": {
                "application/json": {
                    "example": {
                        "status": "healthy",
                        "timestamp": "2026-02-05T14:30:00Z",
                        "database": {
                            "status": "connected",
                            "response_time_ms": 28
                        },
                        "api": {
                            "status": "healthy",
                            "endpoints_registered": 12,
                            "version": "1.0.0"
                        },
                        "auth_service": {
                            "status": "healthy",
                            "jwt_secret_configured": True
                        }
                    }
                }
            }
        }
    }
)
async def get_health_status(
    session: Session = Depends(get_session)
) -> JSONResponse:
    """
    Get comprehensive health status of all backend components.

    This endpoint checks:
    - Database connectivity via SELECT 1 query
    - API service availability
    - Authentication configuration

    Response time target: < 200ms

    This endpoint does NOT require authentication (public health check).

    Args:
        session: Database session (injected dependency)

    Returns:
        JSONResponse: Health status with status code 200

    Example Response:
        {
            "status": "healthy",
            "timestamp": "2026-02-05T14:30:00Z",
            "database": {
                "status": "connected",
                "response_time_ms": 28
            },
            "api": {
                "status": "healthy",
                "endpoints_registered": 12,
                "version": "1.0.0"
            },
            "auth_service": {
                "status": "healthy",
                "jwt_secret_configured": True
            }
        }
    """
    # Initialize health status
    health_data: Dict[str, Any] = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    # Check database health
    database_health = await _check_database_health(session)
    health_data["database"] = database_health

    # Check API health
    api_health = _check_api_health()
    health_data["api"] = api_health

    # Check authentication service health
    auth_health = _check_auth_service_health()
    health_data["auth_service"] = auth_health

    # Determine overall status
    overall_status = _determine_overall_status(
        database_health,
        api_health,
        auth_health
    )
    health_data["status"] = overall_status

    return JSONResponse(
        status_code=200,
        content=health_data
    )


async def _check_database_health(session: Session) -> Dict[str, Any]:
    """
    Check database connectivity and response time.

    Executes a simple SELECT 1 query to verify connection.

    Args:
        session: Database session

    Returns:
        dict: Database health status with response time
    """
    try:
        start_time = time.time()
        # Execute simple query to test connection
        session.exec(text("SELECT 1"))
        end_time = time.time()

        response_time_ms = int((end_time - start_time) * 1000)

        return {
            "status": "connected",
            "response_time_ms": response_time_ms
        }
    except Exception as e:
        return {
            "status": "disconnected",
            "error": str(e)
        }


def _check_api_health() -> Dict[str, Any]:
    """
    Check API service status.

    Verifies API is running and counts registered endpoints.

    Returns:
        dict: API health status with endpoint count
    """
    # Import app to count routes
    from ..main import app

    # Count registered routes (excluding root and docs)
    endpoint_count = len([
        route for route in app.routes
        if hasattr(route, 'path') and route.path not in ['/', '/docs', '/redoc', '/openapi.json']
    ])

    return {
        "status": "healthy",
        "endpoints_registered": endpoint_count,
        "version": "1.0.0"
    }


def _check_auth_service_health() -> Dict[str, Any]:
    """
    Check authentication service configuration.

    Verifies JWT secret is configured.

    Returns:
        dict: Auth service health status
    """
    jwt_secret_configured = bool(settings.BETTER_AUTH_SECRET)

    status = "healthy" if jwt_secret_configured else "unhealthy"

    return {
        "status": status,
        "jwt_secret_configured": jwt_secret_configured
    }


def _determine_overall_status(
    database_health: Dict[str, Any],
    api_health: Dict[str, Any],
    auth_health: Dict[str, Any]
) -> str:
    """
    Determine overall system health status.

    Logic:
    - healthy: All components operational, response times normal
    - degraded: All components running but performance issues detected
    - unhealthy: One or more critical components failed

    Args:
        database_health: Database health check result
        api_health: API health check result
        auth_health: Auth service health check result

    Returns:
        str: "healthy", "degraded", or "unhealthy"
    """
    # Check critical failures
    if database_health["status"] == "disconnected":
        return "unhealthy"

    if auth_health["status"] == "unhealthy":
        return "unhealthy"

    # Check for degraded performance (slow database)
    if database_health.get("response_time_ms", 0) > 500:
        return "degraded"

    # All checks passed
    return "healthy"
