/**
 * Chat type definitions for AI chatbot interface
 *
 * Matches backend API contract from /api/{user_id}/chat endpoint
 */

/**
 * Message role enum matching backend MessageRole
 */
export enum MessageRole {
  USER = "user",
  ASSISTANT = "assistant",
}

/**
 * Message entity matching backend Message model
 */
export interface Message {
  id?: string;
  role: MessageRole;
  content: string;
  tool_calls?: ToolCall[];
  created_at?: string;
}

/**
 * Tool call record from AI agent
 * Represents a function/tool invoked by the AI
 */
export interface ToolCall {
  tool: string;
  parameters: Record<string, unknown>;
  result?: unknown;
}

/**
 * Chat request payload for POST /api/{user_id}/chat
 */
export interface ChatRequest {
  message: string;
  conversation_id?: string;
}

/**
 * Chat response from POST /api/{user_id}/chat
 */
export interface ChatResponse {
  response: string;
  conversation_id: string;
  tool_calls: ToolCall[];
}

/**
 * Conversation state for managing chat history
 */
export interface ConversationState {
  conversation_id: string | null;
  messages: Message[];
  isLoading: boolean;
  error: string | null;
}
