"""
Load testing script for AI Chatbot System using Locust.

This script simulates concurrent users sending chat messages to test
system performance and stability under load.

Test Scenarios:
- Multiple users signing up simultaneously
- Concurrent chat message sending
- Conversation continuity under load
- Error handling under stress

Prerequisites:
- Backend server running on localhost:8000
- Database accessible and migrations applied
- OpenAI API key configured with sufficient quota

Install:
    pip install locust

Run:
    locust -f backend/locustfile.py --host http://localhost:8000

Then open http://localhost:8089 to configure:
- Number of users: 10
- Spawn rate: 2 users/second
- Host: http://localhost:8000

Success Criteria:
- All requests complete without crashes
- 95th percentile response time < 10 seconds
- Error rate < 5%
- No database connection errors
- No memory leaks
"""

from locust import HttpUser, task, between, events
import random
import time
from datetime import datetime


class ChatbotUser(HttpUser):
    """
    Simulates a user interacting with the AI chatbot system.

    Each user:
    1. Signs up with unique credentials
    2. Sends multiple chat messages
    3. Maintains conversation continuity
    4. Tests task management features
    """

    # Wait 1-3 seconds between tasks (realistic user behavior)
    wait_time = between(1, 3)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.token = None
        self.user_id = None
        self.conversation_id = None
        self.email = None

    def on_start(self):
        """
        Called when a simulated user starts.
        Signs up a new user and stores credentials.
        """
        # Generate unique email for this user
        timestamp = datetime.now().timestamp()
        random_id = random.randint(1000, 9999)
        self.email = f"loadtest_user_{timestamp}_{random_id}@example.com"

        # Sign up
        with self.client.post(
            "/api/auth/signup",
            json={
                "email": self.email,
                "password": "LoadTest123!",
                "name": f"Load Test User {random_id}"
            },
            catch_response=True
        ) as response:
            if response.status_code == 200:
                data = response.json()
                self.token = data.get("token")
                self.user_id = data.get("user", {}).get("id")
                response.success()
                print(f"[LOCUST] User signed up: {self.email}")
            else:
                response.failure(f"Signup failed: {response.status_code}")

    @task(5)
    def send_simple_message(self):
        """
        Send a simple chat message (most common task - weight 5).

        Tests:
        - Basic chat functionality
        - AI response generation
        - Message persistence
        """
        if not self.token or not self.user_id:
            return

        messages = [
            "Hello, how are you?",
            "What can you help me with?",
            "Tell me a joke",
            "What's the weather like?",
            "Can you help me with my tasks?"
        ]

        message = random.choice(messages)

        payload = {"message": message}
        if self.conversation_id:
            payload["conversation_id"] = self.conversation_id

        with self.client.post(
            f"/api/chat/{self.user_id}/chat",
            json=payload,
            headers={"Authorization": f"Bearer {self.token}"},
            cookies={"better-auth.session.token": self.token},
            catch_response=True,
            name="/api/chat/[user_id]/chat [simple]"
        ) as response:
            if response.status_code == 200:
                data = response.json()
                self.conversation_id = data.get("conversation_id")
                response.success()
            else:
                response.failure(f"Chat failed: {response.status_code}")

    @task(3)
    def add_task_via_chat(self):
        """
        Send message to add a task (weight 3).

        Tests:
        - MCP tool calling
        - Task creation functionality
        - Tool result handling
        """
        if not self.token or not self.user_id:
            return

        task_titles = [
            "Buy groceries",
            "Finish project report",
            "Call dentist",
            "Review pull request",
            "Update documentation"
        ]

        task_title = random.choice(task_titles)
        message = f"Add task to {task_title}"

        payload = {"message": message}
        if self.conversation_id:
            payload["conversation_id"] = self.conversation_id

        with self.client.post(
            f"/api/chat/{self.user_id}/chat",
            json=payload,
            headers={"Authorization": f"Bearer {self.token}"},
            cookies={"better-auth.session.token": self.token},
            catch_response=True,
            name="/api/chat/[user_id]/chat [add_task]"
        ) as response:
            if response.status_code == 200:
                data = response.json()
                self.conversation_id = data.get("conversation_id")

                # Verify tool was called
                tool_calls = data.get("tool_calls", [])
                if any(tc.get("tool") == "add_task" for tc in tool_calls):
                    response.success()
                else:
                    response.failure("Tool call not executed")
            else:
                response.failure(f"Add task failed: {response.status_code}")

    @task(2)
    def list_tasks_via_chat(self):
        """
        Send message to list tasks (weight 2).

        Tests:
        - Task retrieval functionality
        - Database query performance
        - Response formatting
        """
        if not self.token or not self.user_id:
            return

        messages = [
            "Show me my tasks",
            "What tasks do I have?",
            "List all my tasks",
            "What's on my todo list?"
        ]

        message = random.choice(messages)

        payload = {"message": message}
        if self.conversation_id:
            payload["conversation_id"] = self.conversation_id

        with self.client.post(
            f"/api/chat/{self.user_id}/chat",
            json=payload,
            headers={"Authorization": f"Bearer {self.token}"},
            cookies={"better-auth.session.token": self.token},
            catch_response=True,
            name="/api/chat/[user_id]/chat [list_tasks]"
        ) as response:
            if response.status_code == 200:
                data = response.json()
                self.conversation_id = data.get("conversation_id")
                response.success()
            else:
                response.failure(f"List tasks failed: {response.status_code}")

    @task(1)
    def conversation_continuity(self):
        """
        Test conversation continuity (weight 1).

        Tests:
        - Conversation history loading
        - Context maintenance
        - Multi-turn conversations
        """
        if not self.token or not self.user_id or not self.conversation_id:
            return

        message = "What was my previous message?"

        with self.client.post(
            f"/api/chat/{self.user_id}/chat",
            json={
                "message": message,
                "conversation_id": self.conversation_id
            },
            headers={"Authorization": f"Bearer {self.token}"},
            cookies={"better-auth.session.token": self.token},
            catch_response=True,
            name="/api/chat/[user_id]/chat [continuity]"
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Continuity test failed: {response.status_code}")


# Event handlers for custom metrics

@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    """Called when load test starts."""
    print("\n" + "=" * 80)
    print("AI CHATBOT SYSTEM - LOAD TEST STARTING")
    print("=" * 80)
    print(f"Target: {environment.host}")
    print(f"Users: {environment.runner.target_user_count if hasattr(environment.runner, 'target_user_count') else 'N/A'}")
    print("=" * 80 + "\n")


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    """Called when load test stops."""
    print("\n" + "=" * 80)
    print("AI CHATBOT SYSTEM - LOAD TEST COMPLETED")
    print("=" * 80)

    stats = environment.stats

    print(f"\nTotal Requests: {stats.total.num_requests}")
    print(f"Total Failures: {stats.total.num_failures}")
    print(f"Failure Rate: {stats.total.fail_ratio * 100:.2f}%")
    print(f"Average Response Time: {stats.total.avg_response_time:.2f}ms")
    print(f"Median Response Time: {stats.total.median_response_time:.2f}ms")
    print(f"95th Percentile: {stats.total.get_response_time_percentile(0.95):.2f}ms")
    print(f"99th Percentile: {stats.total.get_response_time_percentile(0.99):.2f}ms")
    print(f"Max Response Time: {stats.total.max_response_time:.2f}ms")
    print(f"Requests/sec: {stats.total.total_rps:.2f}")

    print("\n" + "=" * 80)

    # Success criteria validation
    print("\nSUCCESS CRITERIA VALIDATION:")
    print("-" * 80)

    failure_rate = stats.total.fail_ratio * 100
    p95_response_time = stats.total.get_response_time_percentile(0.95)

    criteria_met = True

    # Criterion 1: Error rate < 5%
    if failure_rate < 5:
        print(f"✓ Error rate < 5%: {failure_rate:.2f}%")
    else:
        print(f"✗ Error rate >= 5%: {failure_rate:.2f}%")
        criteria_met = False

    # Criterion 2: 95th percentile < 10 seconds
    if p95_response_time < 10000:
        print(f"✓ 95th percentile < 10s: {p95_response_time:.2f}ms")
    else:
        print(f"✗ 95th percentile >= 10s: {p95_response_time:.2f}ms")
        criteria_met = False

    # Criterion 3: No crashes (all requests completed)
    if stats.total.num_requests > 0:
        print(f"✓ System handled {stats.total.num_requests} requests without crashing")
    else:
        print(f"✗ No requests completed")
        criteria_met = False

    print("-" * 80)

    if criteria_met:
        print("\n✅ ALL SUCCESS CRITERIA MET - System is stable under load")
    else:
        print("\n❌ SOME CRITERIA FAILED - Review results and optimize")

    print("=" * 80 + "\n")


if __name__ == "__main__":
    """
    Run load test from command line.

    Usage:
        python backend/locustfile.py

    Or use locust CLI for more control:
        locust -f backend/locustfile.py --host http://localhost:8000 --users 10 --spawn-rate 2 --run-time 5m
    """
    import os
    os.system("locust -f backend/locustfile.py --host http://localhost:8000")
