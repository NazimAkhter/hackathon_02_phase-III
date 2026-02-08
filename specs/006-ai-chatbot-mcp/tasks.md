# Tasks: Todo AI Chatbot with MCP Architecture

**Input**: Design documents from `/specs/006-ai-chatbot-mcp/`
**Prerequisites**: plan.md (required), spec.md (required), data-model.md, contracts/, research.md

**Tests**: Tests are OPTIONAL for this feature. No test tasks included per specification requirements.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/src/`, `frontend/src/`
- Paths shown below use web application structure from Phase II

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and dependency setup

- [x] T001 Add OpenAI SDK dependency in backend/requirements.txt
- [x] T002 [P] Add environment variables to backend/.env (OPENAI_API_KEY, CONVERSATION_HISTORY_LIMIT, AGENT_MODEL, AGENT_TEMPERATURE)
- [x] T003 [P] Update backend/src/config.py to load new environment variables
- [x] T004 [P] Verify Phase II authentication system is functional (JWT validation working)
- [x] T005 [P] Verify Phase II database connection to Neon PostgreSQL is working

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T006 Create Conversation model in backend/src/models/conversation.py (id, user_id FK, title, created_at, updated_at)
- [x] T007 Create Message model in backend/src/models/message.py (id, conversation_id FK, role enum, content, tool_calls JSONB, created_at)
- [x] T008 Create database migration 002_add_conversations_messages.py with CASCADE delete rules
- [x] T009 Run migration to create conversations and messages tables in database
- [x] T010 [P] Create MCP tools module structure in backend/src/mcp/__init__.py and backend/src/mcp/tools/__init__.py
- [x] T011 [P] Create agents module structure in backend/src/agents/__init__.py
- [x] T012 [P] Create Pydantic schemas for tool responses in backend/src/mcp/tools/schemas.py (ToolResponse with success, data, message)

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Add Task via Natural Language (Priority: P1) 🎯 MVP

**Goal**: Enable users to add tasks using natural language commands like "Add task to buy groceries tomorrow"

**Independent Test**: Send message "Add task to buy groceries tomorrow", verify task created in database with correct title and due_date, AI confirms with friendly message

### Implementation for User Story 1

- [x] T013 [P] [US1] Implement add_task MCP tool in backend/src/mcp/tools/add_task.py (user_id, title, description, priority, due_date params with user_id filter)
- [x] T014 [P] [US1] Implement list_tasks MCP tool in backend/src/mcp/tools/list_tasks.py (user_id param, optional completed/priority filters, returns array of task summaries)
- [x] T015 [US1] Configure OpenAI client in backend/src/agents/chat_agent.py (GPT-3.5-turbo model, temperature 0.7, API key from config)
- [x] T016 [US1] Define system prompt for todo assistant in backend/src/agents/prompts.py (instructions for using MCP tools, friendly confirmations)
- [x] T017 [US1] Register add_task and list_tasks tools with OpenAI function calling in backend/src/agents/chat_agent.py
- [x] T018 [US1] Implement process_message function in backend/src/agents/chat_agent.py (takes user_id, history, new_message; returns assistant response with tool_calls)
- [x] T019 [US1] Create chat endpoint POST /api/{user_id}/chat in backend/src/api/chat.py with JWT authentication
- [x] T020 [US1] Implement JWT user_id validation in chat endpoint (verify token user_id matches URL user_id, return 403 on mismatch)
- [x] T021 [US1] Implement conversation creation logic in chat endpoint (create new conversation if conversation_id not provided)
- [x] T022 [US1] Implement conversation history loading (fetch last 20 messages ordered by created_at ASC)
- [x] T023 [US1] Implement message persistence (save user message before AI processing, save assistant response after)
- [x] T024 [US1] Implement stateless cycle in chat endpoint (fetch → process → persist → respond with zero in-memory state)
- [x] T025 [US1] Register chat router in backend/src/main.py
- [x] T026 [US1] Create chat page component in frontend/app/chat/page.tsx
- [x] T027 [P] [US1] Create ChatInterface component wrapper in frontend/components/chat/ChatInterface.tsx (integrate ChatKit or build custom UI)
- [x] T028 [P] [US1] Create useChat hook in frontend/hooks/useChat.ts (sendMessage function, conversation state, loading state)
- [x] T029 [P] [US1] Define TypeScript types for chat in frontend/types/chat.ts (ChatRequest, ChatResponse, Message, ToolCall)
- [x] T030 [US1] Implement sendMessage API call in useChat hook (POST /api/{user_id}/chat with JWT header, handles conversation_id)
- [x] T031 [US1] Add chat navigation link in frontend/components/layout/Navigation.tsx

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently (users can add and view tasks via NL)

---

## Phase 4: User Story 2 - View Tasks via Natural Language (Priority: P1)

**Goal**: Enable users to view their tasks using natural language queries like "Show me my tasks" or "What's on my todo list?"

**Independent Test**: Create 3 tasks, send message "Show me my tasks", verify AI returns formatted list with all 3 tasks

### Implementation for User Story 2

- [x] T032 [US2] Enhance list_tasks tool to support filtering by completed status in backend/src/mcp/tools/list_tasks.py
- [x] T033 [US2] Enhance list_tasks tool to support filtering by priority in backend/src/mcp/tools/list_tasks.py
- [x] T034 [US2] Update system prompt to handle list query variations ("show tasks", "what's on my list", "incomplete tasks")
- [x] T035 [US2] Implement empty task list response ("You don't have any tasks yet. Would you like to add one?")
- [x] T036 [US2] Format task list response with titles, statuses, due dates in AI response

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently (add + view tasks)

---

## Phase 5: User Story 3 - Complete Task via Natural Language (Priority: P2)

**Goal**: Enable users to mark tasks complete using natural language like "Mark groceries as done"

**Independent Test**: Create task "buy groceries", send message "Mark buy groceries as done", verify task.completed=true in database, AI confirms completion

### Implementation for User Story 3

- [x] T037 [US3] Implement complete_task MCP tool in backend/src/mcp/tools/complete_task.py (task_id param, user_id ownership validation, updates completed=true)
- [x] T038 [US3] Register complete_task tool with OpenAI function calling in backend/src/agents/chat_agent.py
- [x] T039 [US3] Implement task name fuzzy matching for ambiguous commands (if multiple tasks match, ask for clarification)
- [x] T040 [US3] Handle task not found error with friendly message ("I couldn't find a task matching 'X'")
- [x] T041 [US3] Handle already completed task edge case ("That task is already marked as complete!")

**Checkpoint**: At this point, User Stories 1, 2, AND 3 should all work independently (add + view + complete tasks)

---

## Phase 6: User Story 6 - Resume Conversation After Server Restart (Priority: P2)

**Goal**: Validate stateless architecture by ensuring conversation history persists across server restarts

**Independent Test**: Start conversation, add task, restart server, send new message, verify full conversation history retained and AI has context

### Implementation for User Story 6

- [x] T042 [US6] Verify conversation history loading fetches messages from database (not in-memory cache)
- [x] T043 [US6] Verify message persistence commits to database before response (transaction safety)
- [x] T044 [US6] Verify tool_calls are logged in messages.tool_calls JSONB field
- [x] T045 [US6] Test server restart scenario: create conversation, restart backend, continue conversation with context

**Checkpoint**: Stateless architecture validated - conversation continuity across server restarts confirmed

---

## Phase 7: User Story 4 - Update Task via Natural Language (Priority: P3)

**Goal**: Enable users to modify task fields using natural language like "Change groceries deadline to next Monday"

**Independent Test**: Create task with due_date tomorrow, send message "Change deadline to next Monday", verify due_date updated, AI confirms change

### Implementation for User Story 4

- [x] T046 [US4] Implement update_task MCP tool in backend/src/mcp/tools/update_task.py (task_id param, optional title/description/priority/due_date, user_id ownership validation)
- [x] T047 [US4] Register update_task tool with OpenAI function calling in backend/src/agents/chat_agent.py
- [x] T048 [US4] Implement parameter extraction for updates (AI extracts which field to update from NL)
- [x] T049 [US4] Handle task not found error for update operations
- [x] T050 [US4] Implement partial update logic (only modify specified fields, leave others unchanged)

**Checkpoint**: User Stories 1-4 complete (add, view, complete, update tasks all working)

---

## Phase 8: User Story 5 - Delete Task via Natural Language (Priority: P3)

**Goal**: Enable users to remove tasks using natural language like "Delete groceries task"

**Independent Test**: Create task "buy groceries", send message "Delete buy groceries task", verify task removed from database, AI confirms deletion

### Implementation for User Story 5

- [x] T051 [US5] Implement delete_task MCP tool in backend/src/mcp/tools/delete_task.py (task_id param, user_id ownership validation, removes from database)
- [x] T052 [US5] Register delete_task tool with OpenAI function calling in backend/src/agents/chat_agent.py
- [x] T053 [US5] Implement delete confirmation for ambiguous commands (if multiple tasks match, ask which to delete)
- [x] T054 [US5] Handle task not found error for delete operations
- [x] T055 [US5] Handle post-deletion edge case (attempting to complete/update deleted task returns helpful error)

**Checkpoint**: All user stories complete (full CRUD operations via natural language)

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T056 [P] Add error handling for database connection failures in chat endpoint (friendly error message)
- [ ] T057 [P] Add error handling for OpenAI API failures in chat_agent.py (retry logic or fallback message)
- [ ] T058 [P] Add input validation for message length (max 500 characters to prevent token overflow)
- [ ] T059 [P] Add request logging for all chat endpoint calls (user_id, conversation_id, timestamp)
- [ ] T060 [P] Add tool call audit logging in messages.tool_calls for security review
- [ ] T061 [P] Optimize conversation history query (ensure LIMIT 20 and proper ordering)
- [ ] T062 [P] Add conversation title auto-generation from first user message
- [ ] T063 [P] Implement message display component in frontend/components/chat/MessageList.tsx
- [ ] T064 [P] Implement input component in frontend/components/chat/MessageInput.tsx
- [ ] T065 [P] Add loading states and error displays in ChatInterface component
- [ ] T066 Validate constitution compliance (zero in-memory state, JWT validation, user_id isolation)
- [ ] T067 Run manual end-to-end test of complete user journey (signup → chat → add task → view → complete)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-8)**: All depend on Foundational phase completion
  - User Story 1 (P1): Can start after Foundational - No dependencies on other stories
  - User Story 2 (P1): Can start after Foundational - Enhances list_tasks from US1, independently testable
  - User Story 3 (P2): Can start after Foundational - Independently testable (complete_task is separate tool)
  - User Story 6 (P2): Can start after US1 complete - Validates stateless architecture
  - User Story 4 (P3): Can start after Foundational - Independently testable (update_task is separate tool)
  - User Story 5 (P3): Can start after Foundational - Independently testable (delete_task is separate tool)
- **Polish (Final Phase)**: Depends on desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: No dependencies (foundational capability)
- **User Story 2 (P1)**: No dependencies (enhances US1 but independently testable)
- **User Story 3 (P2)**: No dependencies (separate complete_task tool)
- **User Story 6 (P2)**: Recommended after US1 (validates stateless architecture with real conversation)
- **User Story 4 (P3)**: No dependencies (separate update_task tool)
- **User Story 5 (P3)**: No dependencies (separate delete_task tool)

### Within Each User Story

- Models before services (Foundational phase creates models first)
- MCP tools can be implemented in parallel (marked with [P])
- Agent setup after tools defined
- Chat endpoint after agent configured
- Frontend after backend endpoint working
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- MCP tool implementations within a story marked [P] can run in parallel
- Frontend components marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# Launch MCP tools for User Story 1 together:
Task T013: "Implement add_task MCP tool in backend/src/mcp/tools/add_task.py"
Task T014: "Implement list_tasks MCP tool in backend/src/mcp/tools/list_tasks.py"

# Launch frontend components for User Story 1 together:
Task T027: "Create ChatInterface component in frontend/components/chat/ChatInterface.tsx"
Task T029: "Define TypeScript types in frontend/types/chat.ts"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T005)
2. Complete Phase 2: Foundational (T006-T012) - CRITICAL, blocks all stories
3. Complete Phase 3: User Story 1 (T013-T031)
4. **STOP and VALIDATE**: Test User Story 1 independently
   - Send message "Add task to buy groceries"
   - Verify task created in database
   - Send message "Show me my tasks"
   - Verify AI returns task list
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready (T001-T012)
2. Add User Story 1 (T013-T031) → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 (T032-T036) → Test independently → Deploy/Demo
4. Add User Story 3 (T037-T041) → Test independently → Deploy/Demo
5. Add User Story 6 (T042-T045) → Validate stateless architecture
6. Add User Story 4 (T046-T050) → Test independently → Deploy/Demo
7. Add User Story 5 (T051-T055) → Test independently → Deploy/Demo
8. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together (T001-T012)
2. Once Foundational is done:
   - Developer A: User Story 1 (T013-T031)
   - Developer B: User Story 2 (T032-T036) + User Story 3 (T037-T041)
   - Developer C: User Story 4 (T046-T050) + User Story 5 (T051-T055)
3. Stories complete and integrate independently
4. Developer D: User Story 6 (T042-T045) validates stateless architecture
5. All developers: Polish phase together (T056-T067)

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- No test tasks included (tests not requested in specification)
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- Constitution compliance must be validated in final polish phase (T066)
