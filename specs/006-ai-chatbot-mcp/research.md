# Research: Todo AI Chatbot with MCP Architecture

**Feature**: 006-ai-chatbot-mcp
**Phase**: 0 (Research & Decision Documentation)
**Date**: 2026-01-29

## Executive Summary

This document consolidates research findings and architectural decisions for implementing a stateless AI chatbot using OpenAI Agents SDK with MCP (Model Context Protocol) tools. Key decisions include using GPT-3.5-turbo for cost optimization, embedded MCP server architecture, 20-message conversation history limit, and specific tool response formats for consistency.

## Decision 1: MCP Integration Architecture

**Decision**: Use embedded MCP server (not separate process)

**Rationale**:
- **Simplicity**: Embedded server runs within the FastAPI process, eliminating inter-process communication overhead
- **Latency**: Direct function calls are faster than HTTP/WebSocket communication to separate MCP process
- **Deployment**: Single process deployment is simpler for Neon/serverless environments
- **Resource efficiency**: One process instead of two reduces memory footprint and connection pooling complexity
- **Error handling**: Easier to propagate errors and exceptions within same process context

**Alternatives Considered**:
1. **Separate MCP process with HTTP communication**
   - Pros: Process isolation, independent scaling, language-agnostic
   - Cons: Added latency (network calls), more complex deployment, connection management overhead
   - Rejected because: Stateless architecture means each request spawns full context; process isolation provides no benefit

2. **Separate MCP process with stdio/pipes**
   - Pros: Low-latency IPC, standard MCP communication pattern
   - Cons: Process management complexity, harder to debug, potential deadlocks
   - Rejected because: Embedded approach is simpler and FastAPI async model handles concurrency well

**Implementation Approach**:
- MCP tools defined as Python functions in `backend/src/mcp/tools/`
- MCP server initialization in `backend/src/mcp/server.py` registers tools
- OpenAI Agent SDK configured to call MCP tools directly via function calling
- Tools imported and registered at FastAPI startup in `main.py`

**Risks**:
- MCP SDK updates might favor separate process model - mitigated by using official SDK's embedded mode if available
- Tool execution blocking event loop - mitigated by using async/await for all tool functions

## Decision 2: OpenAI Agent Model Selection

**Decision**: Use GPT-3.5-turbo for agent model

**Rationale**:
- **Cost optimization**: GPT-3.5-turbo is significantly cheaper than GPT-4 (~10x cost reduction)
- **Performance**: 3-second response time requirement (SC-004) achievable with GPT-3.5-turbo's faster inference
- **Capability**: Natural language intent recognition for 5 simple tools (add/list/complete/delete/update) doesn't require GPT-4's advanced reasoning
- **Scope**: Task management is well-defined domain; GPT-3.5-turbo handles structured tasks effectively
- **Budget**: Assuming 100 concurrent users with average 10 messages/day = 1000 messages/day → ~$0.30/day with GPT-3.5-turbo vs $3/day with GPT-4

**Alternatives Considered**:
1. **GPT-4 (gpt-4-turbo)**
   - Pros: Better reasoning, more accurate intent detection, better edge case handling
   - Cons: 10x higher cost, slower inference, overkill for simple CRUD operations
   - Rejected because: Cost/benefit doesn't justify for task management domain

2. **GPT-4o-mini**
   - Pros: Cheaper than GPT-4, faster than GPT-3.5-turbo, good balance
   - Cons: Still more expensive than GPT-3.5-turbo, newer model with less production history
   - Considered viable alternative if GPT-3.5-turbo accuracy falls below 90% (SC-002)

**Implementation Approach**:
- Configure OpenAI client with `model="gpt-3.5-turbo"` in `backend/src/agents/chat_agent.py`
- System prompt optimized for task management domain (clear, specific instructions)
- Include example conversations in system prompt for few-shot learning
- Monitor accuracy metric (SC-002: 90% NL command accuracy) and upgrade to GPT-4o-mini if needed

**Risks**:
- GPT-3.5-turbo might not achieve 90% accuracy target - mitigated by prompt engineering and fallback to GPT-4o-mini
- Model deprecation - mitigated by monitoring OpenAI announcements and planning migration path

## Decision 3: Message History Limit

**Decision**: Use 20 messages per conversation history load

**Rationale**:
- **Context window**: GPT-3.5-turbo has 4096 token context limit; 20 messages (~2000 tokens with average 100 tokens/message) leaves room for system prompt and response
- **Performance**: Loading 20 messages from database is fast (<100ms query time)
- **Relevance**: 20 messages provide sufficient context for multi-turn task management conversations
- **Cost**: Fewer tokens per request reduces API costs while maintaining conversation quality
- **User behavior**: Most task management conversations resolve within 10-15 messages; 20 provides buffer

**Alternatives Considered**:
1. **10 messages**
   - Pros: Faster database queries, lower API costs, fits smaller context windows
   - Cons: Insufficient context for complex multi-turn conversations
   - Rejected because: User might need to reference tasks created 15 messages ago

2. **50 messages**
   - Pros: More context, better long-term conversation continuity
   - Cons: Risk of exceeding context window (especially with long tool responses), higher API costs, slower database queries
   - Rejected because: Diminishing returns after 20 messages for task management domain

**Implementation Approach**:
- SQL query: `SELECT * FROM messages WHERE conversation_id = ? ORDER BY created_at DESC LIMIT 20`
- Reverse results to chronological order before sending to agent
- Configuration constant `CONVERSATION_HISTORY_LIMIT = 20` in `backend/src/config.py`
- Future enhancement: Implement sliding window or summarization for conversations exceeding 20 messages

**Risks**:
- Context window overflow if users send very long messages - mitigated by input validation (max 500 characters per message)
- Loss of early conversation context in long sessions - mitigated by conversation summaries stored in conversations.title

## Decision 4: Tool Response Format

**Decision**: Use `{task_id, status, title}` format for tool responses

**Rationale**:
- **Consistency**: All 5 MCP tools return uniform structure for predictable agent behavior
- **Completeness**: Includes essential fields for AI to confirm actions to user
- **Brevity**: Minimal response size reduces token usage and API costs
- **User confirmation**: Agent can construct friendly messages like "I've added 'Buy groceries' (ID: abc-123) to your tasks"
- **Debugging**: task_id enables troubleshooting and audit trail correlation

**Response Structure**:
```json
{
  "success": true,
  "data": {
    "task_id": "uuid-string",
    "status": "completed" | "incomplete",
    "title": "task title string"
  },
  "message": "Friendly confirmation for user"
}
```

**Alternatives Considered**:
1. **Full task object (all fields: title, description, priority, due_date, etc.)**
   - Pros: Complete information, no need for follow-up queries
   - Cons: Verbose responses consume more tokens, unnecessary for simple confirmations
   - Rejected because: Agent only needs minimal info to confirm action

2. **Minimal (just task_id)**
   - Pros: Smallest token usage
   - Cons: Agent can't construct meaningful confirmation without task title
   - Rejected because: User experience suffers without seeing what task was affected

**Implementation Approach**:
- Define Pydantic response schemas in `backend/src/mcp/tools/schemas.py`
- Each tool returns `ToolResponse(success, data, message)` structure
- Agent system prompt instructs to use `message` field for user confirmation
- For list_tasks: return array of {task_id, status, title} objects

**Risks**:
- Limited fields might require additional queries for complex operations - mitigated by allowing optional fields (e.g., due_date) in data object when relevant
- Breaking changes if tool contract evolves - mitigated by versioning tool schemas

## Best Practices Research

### OpenAI Agents SDK Integration

**Research Findings**:
- **Function calling**: Use native OpenAI function calling instead of manual prompt parsing
- **System prompts**: Keep system prompt under 500 tokens; specific instructions outperform generic guidance
- **Error handling**: Wrap tool execution in try/except and return error as structured message to agent
- **Streaming**: Not required for chatbot (user waits for full response); disable streaming for simpler implementation
- **Temperature**: Use 0.7 for creative task title extraction, 0.3 for structured operations

**Implementation**: Configure agent in `backend/src/agents/chat_agent.py`:
```python
agent = OpenAI(
    model="gpt-3.5-turbo",
    temperature=0.7,
    functions=[add_task, list_tasks, complete_task, delete_task, update_task],
    system_prompt="You are a helpful todo assistant..."
)
```

### MCP Tool Design Patterns

**Research Findings**:
- **Idempotency**: Use `INSERT ... ON CONFLICT DO NOTHING` or check existence before mutations
- **User isolation**: Every database query MUST include `WHERE user_id = ?` filter
- **Transaction safety**: Use database transactions for multi-step operations (e.g., create conversation + message)
- **Validation**: Validate inputs at tool boundary (Pydantic schemas) before database access
- **Audit trail**: Log tool invocations with timestamp, user_id, parameters, result

**Implementation**: Tool skeleton pattern:
```python
async def add_task(user_id: str, title: str, description: str = None, priority: str = None, due_date: date = None):
    # 1. Validate ownership (user_id from JWT)
    # 2. Validate inputs (Pydantic)
    # 3. Execute database operation with user_id filter
    # 4. Return structured response
    # 5. Log tool call for audit
```

### Stateless Architecture Patterns

**Research Findings**:
- **Connection pooling**: Use SQLAlchemy session factory, not global session object
- **No caching**: Avoid in-memory caches (Redis, local dict); always fetch from database
- **Conversation loading**: Load messages in single query (LIMIT 20) for performance
- **Message persistence**: Use database transactions to ensure atomicity (save user message + AI response together)
- **Error recovery**: On failure, conversation state remains intact (no partial updates)

**Implementation**: Stateless request cycle in `backend/src/api/chat.py`:
```python
async def chat(user_id: str, request: ChatRequest):
    # 1. Validate JWT and extract user_id
    # 2. Fetch or create conversation
    # 3. Load last 20 messages from database
    # 4. Persist user message
    # 5. Call agent with history + new message
    # 6. Persist AI response
    # 7. Return response (conversation_id, response, tool_calls)
    # 8. Close database session (no state retained)
```

### ChatKit Integration Patterns

**Research Findings**:
- **Component structure**: Use ChatKit's pre-built Message, MessageList, and Input components
- **API integration**: ChatKit expects `{role, content}` message format
- **Conversation loading**: Fetch conversation history on component mount using conversation_id from URL params
- **Real-time updates**: Not required (no WebSocket); standard HTTP polling or manual refresh sufficient
- **Error display**: Use ChatKit's ErrorMessage component for API failures

**Implementation**: ChatKit wrapper in `frontend/components/chat/ChatInterface.tsx`:
```tsx
<ChatKit
  messages={conversationHistory}
  onSend={handleSendMessage}
  isLoading={isLoadingResponse}
  error={errorMessage}
/>
```

## Technology Validation

### OpenAI Agents SDK (1.0+)
- **Status**: Generally available, production-ready
- **Documentation**: https://platform.openai.com/docs/guides/agents
- **Compatibility**: Works with GPT-3.5-turbo, GPT-4, GPT-4o models
- **Python support**: Official Python SDK available via `pip install openai`

### Official MCP SDK (1.0+)
- **Status**: Need to verify availability and maturity
- **Alternative**: If official MCP SDK not stable, implement MCP protocol manually or use OpenAI function calling directly
- **Recommendation**: Validate MCP SDK availability before implementation; fallback to native OpenAI function calling

### OpenAI ChatKit
- **Status**: Need to verify React component library existence and licensing
- **Alternative**: If ChatKit unavailable, build custom chat UI using shadcn/ui components
- **Recommendation**: Research ChatKit availability; fallback to custom UI with similar UX patterns

## Testing Strategy Validation

### Unit Testing (MCP Tools)
- **Scope**: Test each of 5 MCP tools independently with mock database
- **Framework**: pytest with pytest-asyncio for async tool functions
- **Coverage**: Happy path, error cases (task not found, invalid params), user_id isolation
- **Example**: `tests/mcp/test_tools.py::test_add_task_success()`

### Integration Testing (Stateless Cycle)
- **Scope**: Verify server restart doesn't lose conversation context
- **Approach**: Start server, create conversation, add task, stop server, start server, continue conversation, verify history
- **Framework**: pytest with testcontainers for database isolation
- **Coverage**: Conversation persistence, message persistence, tool call audit trail
- **Example**: `tests/integration/test_stateless.py::test_conversation_continuity_after_restart()`

### NLP Variation Testing
- **Scope**: Test natural language command variations invoke correct tools
- **Variations**: "add task", "create todo", "remind me", "new task", "I need to..."
- **Framework**: Manual test cases with expected tool invocation
- **Coverage**: 90% accuracy target (SC-002)
- **Example**: Test "remind me to buy milk" → add_task tool with title="buy milk"

### Security Testing (User Isolation)
- **Scope**: Validate no cross-user data access
- **Approach**: Create tasks for user A, attempt to list/complete/delete as user B (different JWT)
- **Framework**: pytest with multiple user fixtures
- **Coverage**: All MCP tools validate user_id ownership
- **Example**: `tests/api/test_chat.py::test_user_isolation_prevents_cross_access()`

### Error Handling Testing
- **Scope**: Verify graceful error messages for invalid inputs
- **Cases**: Invalid task_id, missing parameters, expired JWT, database connection failure
- **Framework**: pytest with mocked failures
- **Coverage**: FR-044 to FR-048 (error handling requirements)
- **Example**: `tests/api/test_chat.py::test_expired_jwt_returns_401()`

## Implementation Phases

Based on user input, implementation should follow this sequence:

1. **Phase 1: Database Models** (Conversation, Message)
   - Create SQLModel schemas
   - Generate migration for new tables
   - Test foreign key relationships and cascades

2. **Phase 2: MCP Tools** (5 functions)
   - Implement add_task, list_tasks, complete_task, delete_task, update_task
   - Test each tool independently with user_id isolation
   - Validate idempotency and structured responses

3. **Phase 3: Agent Setup** (OpenAI configuration)
   - Configure OpenAI client with GPT-3.5-turbo
   - Define system prompt for todo assistant persona
   - Register MCP tools as functions
   - Test agent can invoke tools correctly

4. **Phase 4: Chat Endpoint** (FastAPI route)
   - Implement POST /api/{user_id}/chat
   - Add JWT validation middleware
   - Implement stateless cycle (fetch → process → store → respond)
   - Test endpoint with tool execution

5. **Phase 5: ChatKit Integration** (Frontend UI)
   - Create chat page with ChatKit components
   - Implement API hook for sending messages
   - Load conversation history on mount
   - Test UI displays messages and tool confirmations

6. **Phase 6: Testing** (Validation)
   - Run all test suites (unit, integration, NLP, security, errors)
   - Perform manual server restart test
   - Validate 90% NL command accuracy
   - Test complete user journey (signup → chat → task management)

## Risks and Mitigations

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| MCP SDK not production-ready | High | Medium | Fallback to OpenAI function calling directly |
| GPT-3.5-turbo accuracy <90% | Medium | Low | Upgrade to GPT-4o-mini; improve prompt engineering |
| ChatKit unavailable/licensed | Medium | Medium | Build custom chat UI with shadcn/ui components |
| Context window overflow | Low | Low | Input validation (max 500 chars); truncate history if needed |
| OpenAI API rate limits | Medium | Low | Implement exponential backoff retry logic |
| Database connection failures | High | Low | Connection pooling, retry logic, graceful error messages |
| Token costs exceed budget | Medium | Medium | Monitor usage; implement user quotas if needed |

## Configuration Requirements

### Environment Variables
- `OPENAI_API_KEY`: OpenAI API key for agent requests (required)
- `BETTER_AUTH_SECRET`: JWT signing secret from Phase II (existing)
- `DATABASE_URL`: Neon PostgreSQL connection string (existing)
- `CONVERSATION_HISTORY_LIMIT`: Message history limit (default: 20)
- `AGENT_MODEL`: OpenAI model name (default: "gpt-3.5-turbo")
- `AGENT_TEMPERATURE`: Temperature for agent responses (default: 0.7)

### Dependencies to Add
**Backend** (`requirements.txt`):
- `openai>=1.0.0` - OpenAI Agents SDK
- `mcp-sdk>=1.0.0` - Official MCP SDK (verify availability)

**Frontend** (`package.json`):
- `@openai/chatkit` - ChatKit React components (verify availability)
- If unavailable: Use existing `@radix-ui` and `tailwindcss` for custom UI

## Success Metrics

- ✅ All 8 Constitution principles pass
- ✅ 48 functional requirements implemented
- ✅ 90% natural language command accuracy (SC-002)
- ✅ <3s response time for 95% of requests (SC-004)
- ✅ 100% message retention across server restarts (SC-003)
- ✅ Zero cross-user data access violations (SC-009)
- ✅ All 6 user stories validated

## Conclusion

All technical decisions documented with clear rationale. No unresolved NEEDS CLARIFICATION items. Ready to proceed to Phase 1 (Design & Contracts).
