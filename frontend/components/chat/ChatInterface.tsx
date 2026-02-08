"use client";

import React, { useState, useRef, useEffect } from "react";
import { useChat } from "@/hooks/useChat";
import { Message, MessageRole } from "@/types/chat";
import { LoadingSpinner } from "@/components/shared/LoadingSpinner";
import { Button } from "@/components/ui/Button";
import { motion, AnimatePresence } from "framer-motion";
import { useReducedMotion } from "@/lib/animations/use-reduced-motion";

/**
 * Enhanced ChatInterface component with animations and design system
 *
 * Features:
 * - Clean, modern chat interface (iMessage/WhatsApp style)
 * - Message appear animations with stagger effect
 * - Typing indicator animation
 * - Design system tokens for colors
 * - User messages aligned right (primary color)
 * - AI messages aligned left (card background)
 * - Tool call badges for AI actions
 * - Auto-scroll to latest message
 * - Loading indicator while AI processes
 * - Error display with retry capability
 * - Responsive design (mobile + desktop)
 * - Keyboard support (Enter to send, Shift+Enter for new line)
 * - Respects prefers-reduced-motion
 */
export function ChatInterface() {
  const { messages, sendMessage, isLoading, error, clearError } = useChat();
  const [inputValue, setInputValue] = useState("");
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const shouldReduceMotion = useReducedMotion();

  // Auto-scroll to latest message
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  // Focus input on mount
  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    const trimmedMessage = inputValue.trim();
    if (!trimmedMessage || isLoading) return;

    // Clear input immediately for better UX
    setInputValue("");

    // Send message
    await sendMessage(trimmedMessage);
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    // Send on Enter (without Shift)
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  return (
    <div className="flex flex-col h-full max-h-screen">
      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto px-4 py-6 space-y-4 bg-background">
        {messages.length === 0 && !isLoading && (
          <motion.div
            className="flex flex-col items-center justify-center h-full text-center px-4"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: shouldReduceMotion ? 0 : 0.3 }}
          >
            <div className="mb-4">
              <svg
                className="w-16 h-16 text-muted-foreground mx-auto"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
                aria-hidden="true"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"
                />
              </svg>
            </div>
            <h3 className="text-lg font-semibold text-foreground mb-2">
              Start a conversation
            </h3>
            <p className="text-sm text-muted-foreground max-w-md">
              Ask me to help with your tasks! Try &quot;Add task to buy groceries&quot; or
              &quot;Show me my tasks&quot;
            </p>
          </motion.div>
        )}

        <AnimatePresence mode="popLayout">
          {messages.map((message, index) => (
            <MessageBubble
              key={message.id || index}
              message={message}
              index={index}
            />
          ))}
        </AnimatePresence>

        {/* Typing Indicator */}
        {isLoading && (
          <motion.div
            className="flex items-start gap-3"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            transition={{ duration: shouldReduceMotion ? 0 : 0.2 }}
          >
            <div className="flex-shrink-0 w-8 h-8 rounded-full bg-muted flex items-center justify-center">
              <svg
                className="w-5 h-5 text-muted-foreground"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
                aria-hidden="true"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"
                />
              </svg>
            </div>
            <div className="bg-card border border-border px-4 py-3 rounded-2xl shadow-sm max-w-xs sm:max-w-md lg:max-w-lg">
              <div className="flex items-center gap-2">
                <TypingIndicator />
                <span className="text-sm text-muted-foreground">Thinking...</span>
              </div>
            </div>
          </motion.div>
        )}

        {/* Error Display */}
        {error && (
          <motion.div
            className="bg-destructive/10 border border-destructive/30 rounded-lg p-4"
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: shouldReduceMotion ? 0 : 0.2 }}
          >
            <div className="flex items-start gap-3">
              <svg
                className="w-5 h-5 text-destructive flex-shrink-0 mt-0.5"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
                aria-hidden="true"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
                />
              </svg>
              <div className="flex-1">
                <h3 className="text-sm font-semibold text-destructive-foreground">Error</h3>
                <p className="text-sm text-destructive-foreground/90 mt-1">{error}</p>
                <button
                  onClick={clearError}
                  className="text-sm text-destructive-foreground hover:text-destructive-foreground/80 font-medium mt-2 underline"
                >
                  Dismiss
                </button>
              </div>
            </div>
          </motion.div>
        )}

        {/* Scroll anchor */}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="bg-card border-t border-border px-4 py-4">
        <form onSubmit={handleSubmit} className="flex items-end gap-2">
          <textarea
            ref={inputRef}
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Type your message... (Press Enter to send)"
            className="flex-1 resize-none border border-input rounded-lg px-4 py-3 bg-background text-foreground placeholder-muted-foreground focus:outline-none focus:ring-2 focus:ring-ring focus:border-transparent min-h-[52px] max-h-32 transition-colors"
            rows={1}
            disabled={isLoading}
            aria-label="Message input"
          />
          <Button
            type="submit"
            variant="primary"
            size="lg"
            disabled={!inputValue.trim() || isLoading}
            className="h-[52px] px-6"
            aria-label="Send message"
          >
            <svg
              className="w-5 h-5"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
              aria-hidden="true"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8"
              />
            </svg>
          </Button>
        </form>
        <p className="text-xs text-muted-foreground mt-2">
          Tip: Press Shift+Enter for a new line
        </p>
      </div>
    </div>
  );
}

/**
 * TypingIndicator component - Animated dots for "AI is typing"
 */
function TypingIndicator() {
  const shouldReduceMotion = useReducedMotion();

  return (
    <div className="flex items-center gap-1">
      {[0, 1, 2].map((i) => (
        <motion.div
          key={i}
          className="w-2 h-2 rounded-full bg-muted-foreground"
          animate={
            shouldReduceMotion
              ? {}
              : {
                  y: [0, -8, 0],
                  opacity: [0.5, 1, 0.5],
                }
          }
          transition={
            shouldReduceMotion
              ? {}
              : {
                  duration: 1,
                  repeat: Infinity,
                  delay: i * 0.15,
                  ease: "easeInOut",
                }
          }
        />
      ))}
    </div>
  );
}

/**
 * MessageBubble component - Single message display with animation
 *
 * Displays user or AI message with appropriate styling
 * Shows tool call badges for AI actions
 * Animates in with fade + slide effect
 */
interface MessageBubbleProps {
  message: Message;
  index: number;
}

function MessageBubble({ message, index }: MessageBubbleProps) {
  const isUser = message.role === MessageRole.USER;
  const shouldReduceMotion = useReducedMotion();

  const messageVariants = {
    hidden: {
      opacity: 0,
      y: shouldReduceMotion ? 0 : 20,
    },
    visible: {
      opacity: 1,
      y: 0,
      transition: {
        duration: shouldReduceMotion ? 0 : 0.3,
        delay: shouldReduceMotion ? 0 : index * 0.05,
      },
    },
  };

  return (
    <motion.div
      className={`flex items-start gap-3 ${isUser ? "flex-row-reverse" : ""}`}
      variants={messageVariants}
      initial="hidden"
      animate="visible"
    >
      {/* Avatar */}
      <div
        className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
          isUser ? "bg-primary" : "bg-muted"
        }`}
      >
        {isUser ? (
          <svg
            className="w-5 h-5 text-primary-foreground"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
            aria-hidden="true"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"
            />
          </svg>
        ) : (
          <svg
            className="w-5 h-5 text-muted-foreground"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
            aria-hidden="true"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"
            />
          </svg>
        )}
      </div>

      {/* Message Content */}
      <div className={`flex flex-col gap-2 ${isUser ? "items-end" : "items-start"}`}>
        <div
          className={`px-4 py-3 rounded-2xl shadow-sm max-w-xs sm:max-w-md lg:max-w-lg ${
            isUser
              ? "bg-primary text-primary-foreground rounded-br-none"
              : "bg-card border border-border text-foreground rounded-bl-none"
          }`}
        >
          <p className="text-sm whitespace-pre-wrap break-words">{message.content}</p>
        </div>

        {/* Tool Call Badges */}
        {!isUser && message.tool_calls && message.tool_calls.length > 0 && (
          <div className="flex flex-wrap gap-2">
            {message.tool_calls.map((toolCall, index) => (
              <ToolCallBadge key={index} toolCall={toolCall} />
            ))}
          </div>
        )}

        {/* Timestamp */}
        {message.created_at && (
          <span className="text-xs text-muted-foreground px-1">
            {new Date(message.created_at).toLocaleTimeString([], {
              hour: "2-digit",
              minute: "2-digit",
            })}
          </span>
        )}
      </div>
    </motion.div>
  );
}

/**
 * ToolCallBadge component - Display tool/action indicator
 *
 * Shows what action the AI performed (e.g., "Added task", "Listed tasks")
 */
interface ToolCallBadgeProps {
  toolCall: {
    tool: string;
    parameters?: Record<string, unknown>;
    result?: unknown;
  };
}

function ToolCallBadge({ toolCall }: ToolCallBadgeProps) {
  const getToolLabel = (tool: string) => {
    const labels: Record<string, string> = {
      add_task: "Added task",
      list_tasks: "Listed tasks",
      complete_task: "Completed task",
      update_task: "Updated task",
      delete_task: "Deleted task",
    };
    return labels[tool] || tool;
  };

  return (
    <div className="flex items-center gap-1.5 bg-success/10 border border-success/30 text-success-foreground px-3 py-1 rounded-full text-xs font-medium">
      <svg
        className="w-3 h-3"
        fill="none"
        stroke="currentColor"
        viewBox="0 0 24 24"
        aria-hidden="true"
      >
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth={2}
          d="M5 13l4 4L19 7"
        />
      </svg>
      <span>{getToolLabel(toolCall.tool)}</span>
    </div>
  );
}
