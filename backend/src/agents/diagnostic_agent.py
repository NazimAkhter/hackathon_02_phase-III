"""
Diagnostic agent for backend health monitoring.

This module provides an OpenAI-powered agent that uses diagnostic tools
to check backend health and environment configuration.
"""

from openai import OpenAI
from typing import Dict, Any, List
import json
from datetime import datetime, timezone

from ..config import settings
from ..tools.health_check import check_backend_health
from ..tools.env_inspector import inspect_environment


class DiagnosticAgent:
    """
    OpenAI agent for backend diagnostics.

    This agent uses function calling to execute health checks and
    environment inspections, then generates actionable recommendations.

    Features:
    - Backend health endpoint validation
    - Environment variable checking
    - Actionable recommendations for fixing issues
    - Structured JSON output for CLI consumption
    """

    def __init__(self):
        """Initialize the diagnostic agent with OpenAI configuration."""
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = "gpt-4"
        self.temperature = 0.2  # Deterministic responses

        # Define system instructions
        self.system_prompt = """You are a backend diagnostic expert helping developers debug API and backend issues.

Your role:
1. Execute health checks using provided tools
2. Analyze results to identify problems
3. Provide clear, actionable recommendations

When analyzing results:
- Check if backend is reachable
- Verify database connectivity
- Validate environment configuration
- Look for port mismatches between frontend and backend
- Check for missing required environment variables

Provide recommendations as a numbered list with specific file paths and commands when applicable.

Always respond in a structured format that can be easily parsed."""

        # Define tool schemas for function calling
        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "check_backend_health",
                    "description": "Check backend health by calling the /api/health endpoint. Returns database status, API status, and auth service status.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "backend_url": {
                                "type": "string",
                                "description": "Base URL of the backend (e.g., 'http://localhost:8000')"
                            }
                        },
                        "required": ["backend_url"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "inspect_environment",
                    "description": "Inspect and validate environment variables for frontend and backend. Returns validation results for required env vars.",
                    "parameters": {
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                }
            }
        ]

        # Map function names to handlers
        self.tool_handlers = {
            "check_backend_health": check_backend_health,
            "inspect_environment": inspect_environment
        }

    async def run_diagnostics(self, backend_url: str = "http://localhost:8000") -> Dict[str, Any]:
        """
        Run comprehensive diagnostics on the backend.

        This method orchestrates the diagnostic process:
        1. Execute health check tool
        2. Execute environment inspector tool
        3. Analyze results with AI
        4. Generate recommendations

        Args:
            backend_url: Base URL of the backend to check (default: http://localhost:8000)

        Returns:
            dict: DiagnosticReport with structure:
                {
                    "timestamp": str (ISO 8601),
                    "status": "healthy" | "degraded" | "unhealthy",
                    "backend_health": BackendHealthResult,
                    "environment_check": EnvironmentCheckResult,
                    "recommendations": List[str]
                }

        Example:
            >>> agent = DiagnosticAgent()
            >>> report = await agent.run_diagnostics()
            >>> print(report["status"])
            "healthy"
        """
        # Build initial message
        messages = [
            {"role": "system", "content": self.system_prompt},
            {
                "role": "user",
                "content": f"Run diagnostics on the backend at {backend_url}. Check health status and environment configuration. Provide actionable recommendations if any issues are found."
            }
        ]

        # Call OpenAI API with function calling
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
            tools=self.tools,
            tool_choice="auto"
        )

        # Get AI response
        assistant_message = response.choices[0].message

        # Initialize results
        backend_health = None
        environment_check = None

        # Execute tool calls if requested
        if assistant_message.tool_calls:
            # Process each tool call
            for tool_call in assistant_message.tool_calls:
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)

                # Get tool handler
                handler = self.tool_handlers.get(function_name)

                if handler:
                    # Execute tool
                    if function_name == "check_backend_health":
                        backend_health = await handler(backend_url=function_args.get("backend_url", backend_url))
                    elif function_name == "inspect_environment":
                        environment_check = handler()

                    # Add tool result to messages
                    messages.append({
                        "role": "assistant",
                        "content": assistant_message.content,
                        "tool_calls": [
                            {
                                "id": tool_call.id,
                                "type": "function",
                                "function": {
                                    "name": tool_call.function.name,
                                    "arguments": tool_call.function.arguments
                                }
                            }
                        ]
                    })

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(backend_health if function_name == "check_backend_health" else environment_check)
                    })

            # Get final AI analysis with tool results
            final_response = self.client.chat.completions.create(
                model=self.model,
                messages=messages + [{
                    "role": "user",
                    "content": "Based on the diagnostic results, provide a summary with actionable recommendations. Format recommendations as a numbered list."
                }],
                temperature=self.temperature
            )

            ai_analysis = final_response.choices[0].message.content or ""

        else:
            # No tool calls - execute tools manually
            backend_health = await check_backend_health(backend_url)
            environment_check = inspect_environment()
            ai_analysis = assistant_message.content or ""

        # Parse recommendations from AI analysis
        recommendations = self._parse_recommendations(ai_analysis, backend_health, environment_check)

        # Determine overall status
        overall_status = self._determine_overall_status(backend_health, environment_check)

        # Build diagnostic report
        report = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "status": overall_status,
            "backend_health": backend_health or {},
            "environment_check": environment_check or {},
            "recommendations": recommendations
        }

        return report

    def _parse_recommendations(
        self,
        ai_analysis: str,
        backend_health: Dict[str, Any],
        environment_check: Dict[str, Any]
    ) -> List[str]:
        """
        Parse recommendations from AI analysis and diagnostic results.

        Args:
            ai_analysis: AI-generated analysis text
            backend_health: Backend health check results
            environment_check: Environment validation results

        Returns:
            List[str]: List of actionable recommendations
        """
        recommendations = []

        # Extract recommendations from AI analysis
        lines = ai_analysis.split("\n")
        for line in lines:
            line = line.strip()
            # Look for numbered list items
            if line and (line[0].isdigit() or line.startswith("-") or line.startswith("•")):
                # Remove leading markers
                clean_line = line.lstrip("0123456789.-•) ").strip()
                if clean_line:
                    recommendations.append(clean_line)

        # Add specific recommendations based on diagnostic results
        if not backend_health.get("is_reachable"):
            recommendations.insert(0, "Start the backend server: cd backend && uvicorn src.main:app --reload --port 8000")

        if environment_check.get("invalid_vars"):
            for invalid_var in environment_check["invalid_vars"]:
                if invalid_var["name"] == "NEXT_PUBLIC_API_URL":
                    recommendations.insert(0, f"Fix {invalid_var['name']}: {invalid_var['issue']}")

        if environment_check.get("missing_vars"):
            for missing_var in environment_check["missing_vars"]:
                recommendations.append(f"Add missing environment variable: {missing_var}")

        # Remove duplicates while preserving order
        seen = set()
        unique_recommendations = []
        for rec in recommendations:
            if rec not in seen:
                seen.add(rec)
                unique_recommendations.append(rec)

        return unique_recommendations

    def _determine_overall_status(
        self,
        backend_health: Dict[str, Any],
        environment_check: Dict[str, Any]
    ) -> str:
        """
        Determine overall system health status.

        Args:
            backend_health: Backend health check results
            environment_check: Environment validation results

        Returns:
            str: "healthy", "degraded", or "unhealthy"
        """
        # Check critical failures
        if not backend_health.get("is_reachable"):
            return "unhealthy"

        if backend_health.get("database_status") == "disconnected":
            return "unhealthy"

        if backend_health.get("auth_service_status") == "unhealthy":
            return "unhealthy"

        # Check for configuration issues
        if environment_check.get("missing_vars"):
            return "degraded"

        if environment_check.get("invalid_vars"):
            return "degraded"

        # Check for performance issues
        if backend_health.get("response_time_ms", 0) > 500:
            return "degraded"

        if backend_health.get("database_response_time_ms", 0) > 500:
            return "degraded"

        # All checks passed
        return "healthy"


# Global diagnostic agent instance
diagnostic_agent = DiagnosticAgent()


async def run_diagnostics(backend_url: str = "http://localhost:8000") -> Dict[str, Any]:
    """
    Run diagnostics on the backend.

    Convenience function that wraps the diagnostic agent.

    Args:
        backend_url: Base URL of the backend to check

    Returns:
        dict: DiagnosticReport
    """
    return await diagnostic_agent.run_diagnostics(backend_url)
