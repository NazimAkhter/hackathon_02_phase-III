"use client";

import { useState, useCallback } from "react";
import { useAuth } from "./useAuth";
import {
  Message,
  MessageRole,
  ChatRequest,
  ChatResponse,
  ConversationState,
} from "@/types/chat";

interface UseChatResult {
  messages: Message[];
  conversationId: string | null;
  isLoading: boolean;
  error: string | null;
  sendMessage: (message: string) => Promise<void>;
  clearError: () => void;
}

/**
 * Custom hook for managing chat state and API operations
 *
 * Responsibilities:
 * - Send messages to AI chatbot via POST /api/{user_id}/chat
 * - Manage conversation state (messages, conversation_id)
 * - Handle loading states and errors
 * - Provide optimistic UI updates
 *
 * Usage:
 * ```tsx
 * const { messages, sendMessage, isLoading, error } = useChat();
 * ```
 */
export function useChat(): UseChatResult {
  const { user, apiClient } = useAuth();

  const [conversationState, setConversationState] = useState<ConversationState>({
    conversation_id: null,
    messages: [],
    isLoading: false,
    error: null,
  });

  /**
   * Send message to AI chatbot with optimistic update
   *
   * Flow:
   * 1. Add user message to UI immediately (optimistic)
   * 2. Send request to backend
   * 3. Add AI response to UI
   * 4. Update conversation_id for continuity
   * 5. Rollback on error
   */
  const sendMessage = useCallback(
    async (message: string) => {
      if (!user || !apiClient) {
        setConversationState((prev) => ({
          ...prev,
          error: "You must be logged in to send messages",
        }));
        return;
      }

      if (!message || !message.trim()) {
        setConversationState((prev) => ({
          ...prev,
          error: "Message cannot be empty",
        }));
        return;
      }

      const trimmedMessage = message.trim();

      // Create optimistic user message
      const optimisticUserMessage: Message = {
        id: `temp-user-${Date.now()}`,
        role: MessageRole.USER,
        content: trimmedMessage,
        created_at: new Date().toISOString(),
      };

      try {
        // Clear any previous errors
        setConversationState((prev) => ({
          ...prev,
          error: null,
          isLoading: true,
        }));

        // Optimistic update: add user message immediately
        setConversationState((prev) => ({
          ...prev,
          messages: [...prev.messages, optimisticUserMessage],
        }));

        // Prepare request payload
        const requestPayload: ChatRequest = {
          message: trimmedMessage,
          conversation_id: conversationState.conversation_id || undefined,
        };

        // Validate and load backend API URL
        const BACKEND_API_URL = process.env.NEXT_PUBLIC_API_URL;

        if (!BACKEND_API_URL) {
          throw new Error(
            "NEXT_PUBLIC_API_URL is not configured. Please check frontend/.env.local and ensure it contains NEXT_PUBLIC_API_URL=http://localhost:8000"
          );
        }

        // Validate URL format (must include protocol and host)
        try {
          const url = new URL(BACKEND_API_URL);
          if (!url.protocol || !url.hostname) {
            throw new Error("Invalid URL format");
          }
        } catch (urlError) {
          throw new Error(
            `Invalid NEXT_PUBLIC_API_URL format: "${BACKEND_API_URL}". Must include protocol (http:// or https://) and hostname.`
          );
        }

        // Log the backend URL being used (for debugging)
        console.log(`[useChat] Sending message to backend: ${BACKEND_API_URL}/api/${user.id}/chat`);

        // Get token from cookie
        const token = await (async () => {
          // Import getTokenFromCookie dynamically to avoid circular dependency
          const { getTokenFromCookie } = await import("@/lib/auth/utils");
          return getTokenFromCookie();
        })();

        if (!token) {
          throw new Error("Authentication token not found. Please log in again.");
        }

        let response: Response;

        try {
          response = await fetch(
            `${BACKEND_API_URL}/api/${user.id}/chat`,
            {
              method: "POST",
              headers: {
                "Content-Type": "application/json",
                Authorization: `Bearer ${token}`,
              },
              body: JSON.stringify(requestPayload),
              credentials: "include", // Allow cookies
            }
          );
        } catch (networkError) {
          // Handle network failures (backend not running, connection refused, etc.)
          console.error("[useChat] Network error:", networkError);
          throw new Error(
            `Cannot connect to backend at ${BACKEND_API_URL}. Please ensure the backend server is running.`
          );
        }

        // Handle non-OK responses with better error messages
        if (!response.ok) {
          const contentType = response.headers.get("content-type");

          // Check if response is JSON
          if (contentType?.includes("application/json")) {
            try {
              const errorData = await response.json();

              // Provide specific error messages based on status code
              if (response.status === 401) {
                throw new Error("Authentication failed. Please log in again.");
              } else if (response.status === 403) {
                throw new Error("You don't have permission to perform this action.");
              } else if (response.status === 404) {
                throw new Error("Chat endpoint not found. Please check the backend API.");
              } else if (response.status >= 500) {
                throw new Error(`Server error (${response.status}): ${errorData.detail || "Internal server error"}`);
              } else {
                throw new Error(errorData.detail || `Request failed with status ${response.status}`);
              }
            } catch (jsonError) {
              // JSON parsing failed even though Content-Type said it's JSON
              if (jsonError instanceof Error && jsonError.message.includes("Authentication failed")) {
                throw jsonError; // Re-throw our custom errors
              }
              throw new Error(`Server returned invalid JSON response (${response.status} ${response.statusText})`);
            }
          } else {
            // HTML error page or other non-JSON response
            try {
              const errorText = await response.text();
              const truncatedText = errorText.substring(0, 200);
              console.error("[useChat] Non-JSON error response:", truncatedText);
              throw new Error(
                `Server returned non-JSON error (${response.status} ${response.statusText}). This usually means the backend encountered an error. Check backend logs.`
              );
            } catch (textError) {
              throw new Error(`Server error: ${response.status} ${response.statusText}`);
            }
          }
        }

        // Parse successful JSON response
        let data: ChatResponse;
        try {
          data = await response.json();
        } catch (jsonError) {
          console.error("[useChat] Failed to parse JSON response:", jsonError);
          throw new Error(
            "Server returned invalid JSON. The backend may have sent malformed data."
          );
        }

        // Create AI message from response
        const aiMessage: Message = {
          id: `ai-${Date.now()}`,
          role: MessageRole.ASSISTANT,
          content: data.response,
          tool_calls: data.tool_calls,
          created_at: new Date().toISOString(),
        };

        // Update conversation state with AI response
        setConversationState((prev) => ({
          ...prev,
          messages: [...prev.messages, aiMessage],
          conversation_id: data.conversation_id,
          isLoading: false,
        }));
      } catch (error) {
        console.error("Failed to send message:", error);

        // Rollback: remove optimistic user message
        setConversationState((prev) => ({
          ...prev,
          messages: prev.messages.filter(
            (msg) => msg.id !== optimisticUserMessage.id
          ),
          error: error instanceof Error ? error.message : "Failed to send message",
          isLoading: false,
        }));
      }
    },
    [user, apiClient, conversationState.conversation_id]
  );

  /**
   * Clear error message
   */
  const clearError = useCallback(() => {
    setConversationState((prev) => ({
      ...prev,
      error: null,
    }));
  }, []);

  return {
    messages: conversationState.messages,
    conversationId: conversationState.conversation_id,
    isLoading: conversationState.isLoading,
    error: conversationState.error,
    sendMessage,
    clearError,
  };
}
