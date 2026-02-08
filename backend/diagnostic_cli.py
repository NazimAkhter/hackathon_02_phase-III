#!/usr/bin/env python3
"""
Backend Diagnostic CLI

Command-line tool for diagnosing backend and API issues using an AI agent.

Usage:
    python diagnostic_cli.py                    # Run full diagnostics
    python diagnostic_cli.py --json             # Output as JSON
    python diagnostic_cli.py --health           # Health check only
    python diagnostic_cli.py --env              # Environment check only
    python diagnostic_cli.py --verbose          # Detailed output

Exit Codes:
    0 - Healthy (all components operational)
    1 - Degraded (components running but issues detected)
    2 - Unhealthy (critical components failed)
    3 - Error (diagnostic execution failed)
"""

import asyncio
import argparse
import json
import sys
import os
from datetime import datetime
from typing import Dict, Any

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from src.agents.diagnostic_agent import run_diagnostics
from src.tools.health_check import check_backend_health
from src.tools.env_inspector import inspect_environment


def parse_arguments() -> argparse.Namespace:
    """
    Parse command-line arguments.

    Returns:
        argparse.Namespace: Parsed arguments
    """
    parser = argparse.ArgumentParser(
        description="Backend Diagnostic Tool - AI-powered diagnostics for backend issues",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python diagnostic_cli.py                  # Run full diagnostics
  python diagnostic_cli.py --json           # JSON output
  python diagnostic_cli.py --health         # Health check only
  python diagnostic_cli.py --env            # Environment check only
  python diagnostic_cli.py --verbose        # Detailed output

Exit codes:
  0 - Healthy
  1 - Degraded
  2 - Unhealthy
  3 - Error
        """
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Output results as JSON (machine-readable)"
    )

    parser.add_argument(
        "--health",
        action="store_true",
        help="Run health check only (skip AI agent)"
    )

    parser.add_argument(
        "--env",
        action="store_true",
        help="Run environment check only (skip AI agent)"
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Verbose output with detailed information"
    )

    parser.add_argument(
        "--backend-url",
        type=str,
        default="http://localhost:8000",
        help="Backend URL to check (default: http://localhost:8000)"
    )

    return parser.parse_args()


async def run_health_check_only(backend_url: str) -> Dict[str, Any]:
    """
    Run health check only.

    Args:
        backend_url: Backend URL to check

    Returns:
        dict: Health check results
    """
    return await check_backend_health(backend_url)


def run_env_check_only() -> Dict[str, Any]:
    """
    Run environment check only.

    Returns:
        dict: Environment check results
    """
    return inspect_environment()


def format_markdown_output(report: Dict[str, Any], verbose: bool = False) -> str:
    """
    Format diagnostic report as Markdown for terminal display.

    Args:
        report: Diagnostic report
        verbose: Include verbose details

    Returns:
        str: Formatted Markdown output
    """
    output = []

    # Header
    output.append("\n🔍 Backend Diagnostics Report")
    output.append(f"Generated: {datetime.fromisoformat(report['timestamp']).strftime('%Y-%m-%d %H:%M:%S')}")
    output.append("")

    # Overall status
    status = report["status"]
    status_emoji = {
        "healthy": "✅",
        "degraded": "⚠️ ",
        "unhealthy": "❌"
    }
    status_text = {
        "healthy": "Healthy",
        "degraded": "Degraded",
        "unhealthy": "Unhealthy"
    }

    output.append("━" * 70)
    output.append(f"Overall Status: {status_emoji.get(status, '❓')} {status_text.get(status, 'Unknown')}")
    output.append("━" * 70)
    output.append("")

    # Backend Health
    backend_health = report.get("backend_health", {})
    output.append("Backend Health:")

    if backend_health.get("is_reachable"):
        output.append(f"  ✅ Reachable: {backend_health['base_url']} ({backend_health.get('response_time_ms', 0)}ms)")

        # Database status
        db_status = backend_health.get("database_status", "unknown")
        if db_status == "connected":
            output.append(f"  ✅ Database: Connected ({backend_health.get('database_response_time_ms', 0)}ms)")
        else:
            output.append(f"  ❌ Database: {db_status.capitalize()}")
            if backend_health.get("error"):
                output.append(f"     Error: {backend_health['error']}")

        # API status
        api_status = backend_health.get("api_status", "unknown")
        if api_status == "healthy":
            output.append(f"  ✅ API: Healthy ({backend_health.get('api_endpoints_count', 0)} endpoints registered)")
        else:
            output.append(f"  ❌ API: {api_status.capitalize()}")

        # Auth service status
        auth_status = backend_health.get("auth_service_status", "unknown")
        if auth_status == "healthy":
            output.append(f"  ✅ Auth Service: Healthy (JWT secret configured)")
        else:
            output.append(f"  ❌ Auth Service: {auth_status.capitalize()}")
            if not backend_health.get("jwt_secret_configured"):
                output.append(f"     Warning: JWT secret not configured")

    else:
        output.append(f"  ❌ Reachable: Connection failed")
        if backend_health.get("error_message"):
            output.append(f"     {backend_health['error_message']}")

    output.append("")

    # Environment Configuration
    env_check = report.get("environment_check", {})
    output.append("Environment Configuration:")

    frontend_url = env_check.get("frontend_backend_url")
    if frontend_url:
        if env_check.get("frontend_backend_url_valid"):
            if env_check.get("backend_port_matches"):
                output.append(f"  ✅ NEXT_PUBLIC_API_URL: {frontend_url}")
            else:
                output.append(f"  ⚠️  NEXT_PUBLIC_API_URL: {frontend_url} (port mismatch)")
        else:
            output.append(f"  ❌ NEXT_PUBLIC_API_URL: {frontend_url} (invalid format)")
    else:
        output.append(f"  ❌ NEXT_PUBLIC_API_URL: Not set")

    # Other environment variables
    if env_check.get("openai_api_key_present"):
        output.append(f"  ✅ OPENAI_API_KEY: Present")
    else:
        output.append(f"  ❌ OPENAI_API_KEY: Missing")

    if env_check.get("database_url_present"):
        output.append(f"  ✅ DATABASE_URL: Present")
    else:
        output.append(f"  ❌ DATABASE_URL: Missing")

    if env_check.get("better_auth_secret_present"):
        output.append(f"  ✅ BETTER_AUTH_SECRET: Present")
    else:
        output.append(f"  ❌ BETTER_AUTH_SECRET: Missing")

    output.append("")

    # Recommendations
    recommendations = report.get("recommendations", [])
    if recommendations:
        output.append("━" * 70)
        output.append("💡 Recommendations:")
        output.append("━" * 70)
        output.append("")

        for i, rec in enumerate(recommendations, 1):
            output.append(f"{i}. {rec}")

        output.append("")
    else:
        output.append("━" * 70)
        output.append("No issues detected. System is healthy.")
        output.append("━" * 70)

    # Verbose output
    if verbose:
        output.append("")
        output.append("━" * 70)
        output.append("Verbose Details:")
        output.append("━" * 70)
        output.append("")
        output.append("Backend Health (Full):")
        output.append(json.dumps(backend_health, indent=2))
        output.append("")
        output.append("Environment Check (Full):")
        output.append(json.dumps(env_check, indent=2))

    return "\n".join(output)


def get_exit_code(status: str) -> int:
    """
    Get exit code from status.

    Args:
        status: System status ("healthy", "degraded", "unhealthy")

    Returns:
        int: Exit code (0=healthy, 1=degraded, 2=unhealthy)
    """
    exit_codes = {
        "healthy": 0,
        "degraded": 1,
        "unhealthy": 2
    }
    return exit_codes.get(status, 3)


async def main():
    """Main CLI entry point."""
    # Parse arguments
    args = parse_arguments()

    try:
        # Run diagnostics based on flags
        if args.health:
            # Health check only
            result = await run_health_check_only(args.backend_url)
            status = "healthy" if result.get("is_reachable") else "unhealthy"

            if args.json:
                print(json.dumps(result, indent=2))
            else:
                report = {
                    "timestamp": datetime.utcnow().isoformat() + "Z",
                    "status": status,
                    "backend_health": result,
                    "environment_check": {},
                    "recommendations": []
                }
                print(format_markdown_output(report, args.verbose))

            sys.exit(get_exit_code(status))

        elif args.env:
            # Environment check only
            result = run_env_check_only()
            status = "healthy" if not result.get("missing_vars") and not result.get("invalid_vars") else "degraded"

            if args.json:
                print(json.dumps(result, indent=2))
            else:
                report = {
                    "timestamp": datetime.utcnow().isoformat() + "Z",
                    "status": status,
                    "backend_health": {},
                    "environment_check": result,
                    "recommendations": []
                }
                print(format_markdown_output(report, args.verbose))

            sys.exit(get_exit_code(status))

        else:
            # Full diagnostic with AI agent
            report = await run_diagnostics(args.backend_url)

            if args.json:
                print(json.dumps(report, indent=2))
            else:
                print(format_markdown_output(report, args.verbose))

            sys.exit(get_exit_code(report["status"]))

    except Exception as e:
        # Error during diagnostics
        error_report = {
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }

        if args.json:
            print(json.dumps(error_report, indent=2))
        else:
            print(f"\n❌ Error running diagnostics: {str(e)}\n")

        sys.exit(3)


if __name__ == "__main__":
    asyncio.run(main())
