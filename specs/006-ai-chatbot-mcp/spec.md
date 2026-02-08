# Feature Specification: Todo AI Chatbot with MCP Architecture

**Feature Branch**: `006-ai-chatbot-mcp`
**Created**: 2026-01-29
**Status**: Draft
**Input**: User description: "Todo AI Chatbot with MCP Architecture

Target audience: End users managing todos through conversational AI interface
Focus: Stateless chatbot using OpenAI Agents SDK with MCP tools for task operations

Success criteria:
- User sends natural language message, AI invokes correct MCP tool(s)
- Conversation history persists and loads from database
- All 5 MCP tools functional: add_task, list_tasks, complete_task, delete_task, update_task
- Stateless server: no in-memory state between requests
- ChatKit UI displays conversation with tool execution feedback
- Server restart doesn't lose conversation context
- AI confirms actions: \"I've added 'Buy groceries' to your tasks\"

Constraints:
- Frontend: OpenAI ChatKit
- Backend: FastAPI with OpenAI Agents SDK
- MCP Server: Official MCP SDK (5 tools)
- Database: Neon PostgreSQL (Task, Conversation, Message models)
- Auth: JWT from Phase II (user_id validation required)
- Endpoint: POST /api/{user_id}/chat with conversation_id (optional) and message
- Timeline: Requires Phase II authentication and database

Not building:
- Voice input/output
- Multi-language support
- Task reminders or notifications
- Task sharing between users
- Conversation export or search
- Advanced NLP (sentiment analysis, entity extraction)"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Add Task via Natural Language (Priority: P1)

A user wants to quickly add a new task by typing a natural language command like "Add a task to buy groceries tomorrow" without navigating forms or clicking buttons.

**Why this priority**: This is the foundational capability that demonstrates the core value proposition of natural language task management. Without this, the chatbot has no purpose.

**Independent Test**: Can be fully tested by sending a single message with task creation intent and verifying the task appears in the database and the AI confirms the action.

**Acceptance Scenarios**:

1. **Given** user is authenticated and viewing chat interface, **When** user types "Add a task to buy groceries tomorrow", **Then** AI creates task with title "buy groceries", due date set to tomorrow, and responds "✅ I've added 'Buy groceries' to your tasks with due date tomorrow"
2. **Given** user is authenticated, **When** user types "Add high priority task to finish project report", **Then** AI creates task with title "finish project report", priority "high", and confirms creation
3. **Given** user is authenticated, **When** user types "Remind me to call mom on Friday with description family catchup", **Then** AI creates task with title "call mom", due date Friday, description "family catchup", and confirms all details

---

### User Story 2 - View Tasks via Natural Language (Priority: P1)

A user wants to see their current tasks by asking "Show me my tasks" or "What's on my todo list?" to get an overview of pending work.

**Why this priority**: Viewing tasks is equally foundational to adding them. Users must be able to see what they've created to make the system useful.

**Independent Test**: Can be fully tested by creating a few tasks, sending a list request, and verifying the AI returns all tasks with correct details.

**Acceptance Scenarios**:

1. **Given** user has 3 tasks in database, **When** user types "Show me my tasks", **Then** AI responds with formatted list of all 3 tasks including titles, statuses, and due dates
2. **Given** user has mix of completed and incomplete tasks, **When** user types "What tasks are incomplete?", **Then** AI returns only incomplete tasks
3. **Given** user has tasks with different priorities, **When** user types "Show me high priority tasks", **Then** AI returns only tasks marked as high priority
4. **Given** user has no tasks, **When** user types "List my tasks", **Then** AI responds "You don't have any tasks yet. Would you like to add one?"

---

### User Story 3 - Complete Task via Natural Language (Priority: P2)

A user wants to mark a task as done by saying "Mark groceries as complete" or "I finished the project report" without clicking checkboxes.

**Why this priority**: Completing tasks is a core workflow but depends on tasks existing first (P1 stories). It's the natural next step after creating and viewing tasks.

**Independent Test**: Can be fully tested by creating a task, sending a completion command, and verifying the task's completed status updates in the database.

**Acceptance Scenarios**:

1. **Given** user has task "buy groceries" in incomplete state, **When** user types "Mark buy groceries as done", **Then** AI marks task as completed and responds "✅ Great! I've marked 'Buy groceries' as completed"
2. **Given** user has multiple tasks with similar names, **When** user types ambiguous completion command, **Then** AI asks for clarification "I found 2 tasks matching 'groceries'. Did you mean 'buy groceries' or 'organize groceries'?"
3. **Given** user references non-existent task, **When** user types "Complete the report", **Then** AI responds "❌ I couldn't find a task matching 'the report'. Could you be more specific or check your task list?"
4. **Given** task is already completed, **When** user tries to complete it again, **Then** AI responds "That task is already marked as complete!"

---

### User Story 4 - Update Task via Natural Language (Priority: P3)

A user wants to modify an existing task's details by saying "Change groceries deadline to next Monday" or "Update project report priority to high" without editing forms.

**Why this priority**: Updates are less frequent than creating, viewing, and completing tasks. Most users will get value from P1-P2 before needing to modify task details.

**Independent Test**: Can be fully tested by creating a task, sending an update command, and verifying the task's fields change in the database.

**Acceptance Scenarios**:

1. **Given** user has task "buy groceries" with due date tomorrow, **When** user types "Change groceries deadline to next Monday", **Then** AI updates due date and responds "✅ I've updated 'Buy groceries' due date to next Monday"
2. **Given** user has task "project report", **When** user types "Make project report high priority", **Then** AI updates priority field and confirms change
3. **Given** user has task without description, **When** user types "Add description 'weekly team sync' to standup task", **Then** AI adds description field and confirms update
4. **Given** user references task that doesn't exist, **When** user tries to update it, **Then** AI responds with error message offering to show task list

---

### User Story 5 - Delete Task via Natural Language (Priority: P3)

A user wants to remove a task by saying "Delete the groceries task" or "Remove project report from my list" when it's no longer needed.

**Why this priority**: Deletion is the least critical operation. Users can work effectively with completed tasks still visible. This is a nice-to-have for list hygiene.

**Independent Test**: Can be fully tested by creating a task, sending a delete command, and verifying the task is removed from the database.

**Acceptance Scenarios**:

1. **Given** user has task "buy groceries", **When** user types "Delete buy groceries task", **Then** AI removes task from database and responds "✅ I've deleted 'Buy groceries' from your tasks"
2. **Given** user has multiple similar tasks, **When** user types ambiguous delete command, **Then** AI asks for confirmation "I found 2 tasks matching 'report'. Which one should I delete: 'project report' or 'weekly report'?"
3. **Given** user references non-existent task, **When** user tries to delete it, **Then** AI responds "❌ I couldn't find a task matching that description"
4. **Given** user deletes a task, **When** user immediately tries to complete or update the deleted task, **Then** AI responds "That task no longer exists. It may have been deleted"

---

### User Story 6 - Resume Conversation After Server Restart (Priority: P2)

A user who was chatting with the AI wants to continue their conversation seamlessly after the server restarts, without losing context or history.

**Why this priority**: This validates the stateless architecture requirement and ensures data durability. Critical for production reliability but doesn't block basic functionality.

**Independent Test**: Can be fully tested by starting a conversation, restarting the server, sending a new message, and verifying full conversation history is retained.

**Acceptance Scenarios**:

1. **Given** user had 5-message conversation with AI, **When** server restarts and user sends new message, **Then** AI responds with full context from previous messages and conversation continues naturally
2. **Given** user created tasks in previous conversation, **When** server restarts and user asks "What tasks did I add earlier?", **Then** AI correctly recalls and lists the tasks from before restart
3. **Given** conversation includes tool calls (task operations), **When** server restarts, **Then** tool call history is preserved and visible in conversation thread
4. **Given** user has multiple conversations, **When** server restarts, **Then** each conversation maintains its own isolated history without mixing messages

---

### Edge Cases

- What happens when user sends ambiguous commands like "Add task" without specifying what the task is?
  - AI should ask clarifying question: "What would you like the task to be about?"

- What happens when user tries to complete a task that matches multiple tasks?
  - AI should list matching options and ask user to clarify which one they meant

- What happens when database connection fails during a chat request?
  - System should return error message to user: "I'm having trouble connecting to your tasks right now. Please try again in a moment."

- What happens when AI misinterprets user intent (thinks user wants to add task when they want to list)?
  - AI should confirm action before executing: "It sounds like you want to add a task called '[extracted title]'. Is that correct?"

- What happens when user sends message without authentication token?
  - System should return 401 Unauthorized with clear message to log in

- What happens when JWT token is expired mid-conversation?
  - System should return 401 with message prompting user to refresh their session

- What happens when user_id in URL doesn't match user_id in JWT token?
  - System should return 403 Forbidden to prevent privilege escalation

- What happens when conversation_id doesn't exist in database?
  - System should treat as new conversation and create new conversation record

- What happens when user sends very long message (exceeding token limits)?
  - System should truncate or summarize message before sending to AI, or return error asking user to shorten input

- What happens when user rapidly sends multiple messages before first response completes?
  - System should queue messages and process them sequentially to maintain conversation coherence

## Requirements *(mandatory)*

### Functional Requirements

**Chat Endpoint:**
- **FR-001**: System MUST expose chat endpoint at `POST /api/{user_id}/chat` that accepts JSON payload with `message` (required string) and `conversation_id` (optional UUID)
- **FR-002**: System MUST validate JWT token on every chat request and extract user_id from token payload
- **FR-003**: System MUST verify user_id from JWT matches user_id in URL path, returning 403 if mismatch detected
- **FR-004**: System MUST return 401 Unauthorized if JWT token is missing, invalid, or expired
- **FR-005**: Chat endpoint MUST return JSON response with `response` (AI reply text), `conversation_id` (UUID), and `tool_calls` (array of executed tools)

**Conversation Management:**
- **FR-006**: System MUST create new conversation record if conversation_id not provided in request
- **FR-007**: System MUST load full conversation history from database when conversation_id is provided
- **FR-008**: System MUST persist user message to Messages table before processing
- **FR-009**: System MUST persist AI response and tool calls to Messages table after processing
- **FR-010**: System MUST link all messages to correct conversation via conversation_id foreign key
- **FR-011**: System MUST auto-generate conversation title from first user message (first 50 characters or summary)
- **FR-012**: System MUST maintain zero in-memory state between requests (all state in database)

**Natural Language Processing:**
- **FR-013**: System MUST send conversation history and new message to AI agent for processing
- **FR-014**: AI agent MUST interpret user intent and select appropriate MCP tool(s) to invoke
- **FR-015**: AI agent MUST extract task parameters from natural language (title, description, priority, due_date)
- **FR-016**: AI agent MUST provide friendly confirmation messages after successful tool execution
- **FR-017**: AI agent MUST provide helpful error messages when tool execution fails
- **FR-018**: AI agent MUST ask clarifying questions when user intent is ambiguous

**MCP Tool Integration:**
- **FR-019**: System MUST implement `add_task` tool that creates new task with user_id, title (required), and optional description, priority, due_date
- **FR-020**: System MUST implement `list_tasks` tool that retrieves all tasks for user_id with optional filters (completed, priority)
- **FR-021**: System MUST implement `complete_task` tool that marks task as completed by task_id
- **FR-022**: System MUST implement `delete_task` tool that removes task by task_id
- **FR-023**: System MUST implement `update_task` tool that modifies task fields by task_id
- **FR-024**: All MCP tools MUST validate user_id ownership before mutating data (prevent user A from modifying user B's tasks)
- **FR-025**: All MCP tools MUST be idempotent (same input produces same outcome)
- **FR-026**: All MCP tools MUST return structured JSON with `success` (boolean), `data` (object), and `message` (string)
- **FR-027**: System MUST log all tool calls in messages.tool_calls as JSONB for audit trail

**Data Persistence:**
- **FR-028**: System MUST store all conversations in Conversations table with id (PK), user_id (FK), title, created_at, updated_at
- **FR-029**: System MUST store all messages in Messages table with id (PK), conversation_id (FK), role (enum), content, tool_calls (JSONB), created_at
- **FR-030**: System MUST enforce foreign key relationship: conversations.user_id → users.id
- **FR-031**: System MUST enforce foreign key relationship: messages.conversation_id → conversations.id
- **FR-032**: System MUST cascade delete messages when conversation is deleted
- **FR-033**: System MUST cascade delete conversations when user is deleted
- **FR-034**: System MUST load conversation history ordered by created_at ascending
- **FR-035**: System MUST limit conversation history to last 50 messages for performance (configurable)

**User Interface:**
- **FR-036**: Frontend MUST use ChatKit UI components to render conversation thread
- **FR-037**: Frontend MUST send user input to chat endpoint with Authorization header
- **FR-038**: Frontend MUST include conversation_id in subsequent requests to maintain conversation context
- **FR-039**: Frontend MUST display AI responses in chat bubbles
- **FR-040**: Frontend MUST display tool execution results (optional: as system messages or inline confirmations)
- **FR-041**: Frontend MUST load conversation history on page load if conversation_id exists
- **FR-042**: Frontend MUST handle loading states while waiting for AI response
- **FR-043**: Frontend MUST display error messages when chat request fails

**Error Handling:**
- **FR-044**: System MUST return user-friendly error message when task not found: "I couldn't find a task matching '[query]'"
- **FR-045**: System MUST ask clarifying questions when multiple tasks match user query
- **FR-046**: System MUST return error message when required parameters missing: "What would you like the task to be about?"
- **FR-047**: System MUST log all errors server-side for debugging while showing user-friendly messages to frontend
- **FR-048**: System MUST handle database connection failures gracefully with retry logic and error message

### Key Entities

- **Conversation**: Represents a chat session between user and AI. Contains conversation_id (unique identifier), user_id (owner), title (auto-generated from first message), and timestamps.

- **Message**: Represents a single message in a conversation. Contains message_id (unique identifier), conversation_id (parent conversation), role (user/assistant/system), content (text), tool_calls (JSONB array of MCP tool invocations), and timestamp.

- **Task**: Represents a todo item (existing from Phase II). Contains task_id (unique identifier), user_id (owner), title, description, completed (boolean), priority, due_date, and timestamps.

- **User**: Represents an authenticated user (existing from Phase II). Contains user_id (unique identifier), email, password_hash, and timestamps.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can add, view, complete, update, and delete tasks using only natural language commands without touching forms or buttons
- **SC-002**: 90% of single-intent natural language commands (e.g., "add task to buy milk") correctly invoke the appropriate MCP tool on first attempt
- **SC-003**: Conversation history persists across server restarts with 100% message retention
- **SC-004**: Chat responses return within 3 seconds for 95% of requests under normal load
- **SC-005**: Zero in-memory state retained between requests (verified by server restart test showing no data loss)
- **SC-006**: Users can resume any conversation from any device using the same conversation_id
- **SC-007**: AI provides confirmation messages for 100% of successful tool executions
- **SC-008**: System handles ambiguous commands by asking clarifying questions in 100% of cases where multiple interpretations exist
- **SC-009**: All 5 MCP tools execute successfully with user_id ownership validation preventing cross-user data access
- **SC-010**: ChatKit UI displays conversation thread with smooth scrolling and proper message ordering

## Assumptions

1. **Authentication Infrastructure**: Phase II Better Auth with JWT implementation is complete and functional
2. **Database Schema**: Phase II database schema with Users and Tasks tables exists and is migrated
3. **Token Format**: JWT tokens contain user_id in payload and are signed with BETTER_AUTH_SECRET
4. **Conversation Limit**: Default limit of 50 messages per conversation history is sufficient for context (can be adjusted based on token limits)
5. **Natural Language Scope**: Users will use English language commands; multi-language support is explicitly out of scope
6. **Task Complexity**: Task management is limited to 5 basic CRUD operations; advanced features like subtasks, tags, or attachments are out of scope
7. **OpenAI API Access**: Development team has access to OpenAI API credentials for Agents SDK
8. **MCP SDK Availability**: Official MCP SDK is stable and available for Python backend integration
9. **ChatKit Licensing**: OpenAI ChatKit is available for use in this project (verify licensing terms)
10. **Performance Baseline**: "Normal load" is defined as up to 100 concurrent users; higher load testing is out of scope for initial release

## Dependencies

- **Phase II Completion**: Requires fully functional authentication system (signup/signin with JWT) and database with Users and Tasks tables
- **OpenAI API Access**: Requires API key and quota for OpenAI Agents SDK
- **MCP SDK**: Requires Official MCP SDK library for Python
- **ChatKit Library**: Requires OpenAI ChatKit React components
- **Neon PostgreSQL**: Requires active Neon database with connection string
- **Environment Configuration**: Requires BETTER_AUTH_SECRET, OPENAI_API_KEY, and DATABASE_URL in environment variables

## Out of Scope

The following features are explicitly excluded from this specification:

- Voice input/output for accessibility
- Multi-language support (English only)
- Task reminders, notifications, or email alerts
- Task sharing or collaboration between users
- Conversation export (PDF, text file) or search functionality
- Advanced NLP features (sentiment analysis, entity extraction, context summarization)
- Task categorization, tags, or labels
- Task attachments or file uploads
- Recurring tasks or templates
- Calendar integration
- Mobile native apps (web-only via ChatKit)
- Offline mode or progressive web app features
- Analytics dashboard for task completion metrics
