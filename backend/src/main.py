"""
FastAPI application entry point.

This module initializes the FastAPI app with CORS middleware,
custom error handlers, and health check endpoint.
"""

import logging
import sys
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import settings
from .errors.handlers import register_exception_handlers
# Import models to register them with SQLModel metadata
from .models.user import User  # noqa: F401
from .models.task import Task  # noqa: F401
from .models.conversation import Conversation  # noqa: F401
from .models.message import Message  # noqa: F401


# Configure structured logging
logging.basicConfig(
    level=logging.INFO if settings.is_production else logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

# Create logger for this module
logger = logging.getLogger(__name__)


# Create FastAPI application instance
app = FastAPI(
    title="Task Management API",
    description="Backend API for multi-user task management with JWT authentication",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


# Configure CORS middleware for frontend cookie transmission
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,  # Frontend URLs from config
    allow_credentials=True,  # CRITICAL: Required for httpOnly cookie transmission
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"],
)


# Add logging middleware for request/response timing
import time
from fastapi import Request

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """
    Middleware to log request/response timing and details.

    Adds X-Process-Time header to responses with processing time in seconds.
    Logs request method, path, and processing time.
    """
    start_time = time.time()

    # Log incoming request
    logger.info(f"→ {request.method} {request.url.path}")

    # Process request
    response = await call_next(request)

    # Calculate processing time
    process_time = time.time() - start_time

    # Add timing header
    response.headers["X-Process-Time"] = str(process_time)

    # Log response with timing
    logger.info(
        f"← {request.method} {request.url.path} "
        f"[{response.status_code}] {process_time:.3f}s"
    )

    return response


# Register custom exception handlers
register_exception_handlers(app)


# Health Check Endpoint
@app.get(
    "/",
    tags=["Health"],
    summary="Health check",
    response_description="Server status and configuration"
)
async def health_check():
    """
    Health check endpoint to verify server is running.

    Returns:
        dict: Server status, environment, and configuration details

    Example Response:
        {
            "status": "ok",
            "environment": "development",
            "version": "1.0.0",
            "cors_origins": ["http://localhost:3000"]
        }
    """
    return JSONResponse(
        status_code=200,
        content={
            "status": "ok",
            "environment": settings.ENVIRONMENT,
            "version": "1.0.0",
            "cors_origins": settings.allowed_origins,
            "message": "Task Management API is running"
        }
    )


# Mount health check router
from .api.health import router as health_router

app.include_router(health_router, prefix="/api")

# Mount authentication router
from .api.auth import router as auth_router

app.include_router(auth_router, prefix="/api")

# Mount task management router
from .api.tasks import router as tasks_router

app.include_router(tasks_router, prefix="/api")

# Mount chat router
from .api.chat import router as chat_router

app.include_router(chat_router, prefix="/api")


# Application startup event
@app.on_event("startup")
async def startup_event():
    """
    Execute on application startup.

    Validates configuration and logs startup information.

    Raises:
        RuntimeError: If configuration validation fails
    """
    print("=" * 80)
    print("Starting Task Management API")
    print("=" * 80)

    # Validate BETTER_AUTH_SECRET length (minimum 32 characters)
    if len(settings.BETTER_AUTH_SECRET) < 32:
        raise RuntimeError(
            f"BETTER_AUTH_SECRET must be at least 32 characters (got {len(settings.BETTER_AUTH_SECRET)}). "
            "Generate with: openssl rand -hex 32"
        )

    # Validate required environment variables are set
    try:
        # These will raise ValueError if not properly configured (via Pydantic validators)
        _ = settings.BETTER_AUTH_SECRET
        _ = settings.DATABASE_URL
        _ = settings.OPENAI_API_KEY
    except Exception as e:
        raise RuntimeError(f"Configuration validation failed: {e}")

    # Log startup information
    print(f"✓ Environment: {settings.ENVIRONMENT}")
    print(f"✓ CORS allowed origins: {settings.allowed_origins}")
    print(f"✓ Database: {settings.DATABASE_URL.split('@')[1] if '@' in settings.DATABASE_URL else 'configured'}")
    print(f"✓ OpenAI Model: {settings.AGENT_MODEL}")
    print(f"✓ Conversation History Limit: {settings.CONVERSATION_HISTORY_LIMIT} messages")
    print(f"✓ BETTER_AUTH_SECRET: {'*' * 32} (length: {len(settings.BETTER_AUTH_SECRET)} chars)")
    print(f"✓ OPENAI_API_KEY: {settings.OPENAI_API_KEY[:10]}... (configured)")
    print("=" * 80)
    print("Configuration validated successfully")
    print("=" * 80)


# Application shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """
    Execute on application shutdown.

    Cleanup resources and log shutdown information.
    """
    print("Shutting down Task Management API")


# Entry point for running with uvicorn
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.is_development,  # Auto-reload in development only
        log_level="info"
    )
