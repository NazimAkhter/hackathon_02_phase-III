"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { ChatInterface } from "@/components/chat/ChatInterface";
import { getSession } from "@/lib/auth/utils";
import { validateSession } from "@/lib/auth/validation";
import { clearSession } from "@/lib/auth/utils";
import { logDebug, logInfo, logWarn } from "@/lib/auth/logger";

/**
 * Chat page - AI-powered task management chatbot
 *
 * Features:
 * - Protected route (requires authentication)
 * - Full-height chat interface
 * - Session validation on mount
 * - Natural language task management via AI chatbot
 *
 * User Stories:
 * - US1: Add tasks via natural language
 * - US2: View tasks via natural language
 * - US3: Complete tasks via natural language
 * - US4: Update tasks via natural language
 * - US5: Delete tasks via natural language
 * - US6: Resume conversation after server restart
 */
export default function ChatPage() {
  const router = useRouter();
  const [isValidatingSession, setIsValidatingSession] = useState(true);
  const [sessionValid, setSessionValid] = useState(false);

  // Validate session on component mount (CRITICAL - prevents session expired errors)
  useEffect(() => {
    const validateAndLoadChat = async () => {
      logDebug("ChatPage", "Starting session validation on mount");

      try {
        // 1. Attempt to get session (with built-in retry)
        const session = await getSession("chat-page-mount");

        // 2. Handle missing session
        if (!session) {
          logWarn("ChatPage", "No session found - redirecting to signin");
          router.push("/signin?message=session_expired");
          return;
        }

        logDebug("ChatPage", "Session retrieved", {
          email: session.user.email,
          expiresAt: session.expiresAt,
        });

        // 3. Validate session not expired
        if (!validateSession(session)) {
          logWarn("ChatPage", "Session expired - clearing and redirecting", {
            expiresAt: session.expiresAt,
            currentTime: Math.floor(Date.now() / 1000),
          });
          clearSession();
          router.push("/signin?message=session_expired");
          return;
        }

        // 4. Session valid - proceed to chat
        logInfo("ChatPage", "Session validated successfully", {
          email: session.user.email,
        });
        setSessionValid(true);
        setIsValidatingSession(false);
      } catch (error) {
        logWarn("ChatPage", "Session validation error", {
          error: error instanceof Error ? error.message : String(error),
        });
        router.push("/signin?message=session_expired");
      }
    };

    validateAndLoadChat();
  }, [router]);

  // Show loading state while validating session
  if (isValidatingSession) {
    return (
      <div className="flex items-center justify-center h-screen bg-gray-50">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-4 border-blue-600 border-t-transparent mb-4"></div>
          <p className="text-gray-600">Loading chat...</p>
        </div>
      </div>
    );
  }

  // Only render chat if session is valid
  if (!sessionValid) {
    return null; // Redirecting to signin
  }

  return (
    <div className="h-screen flex flex-col">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200 px-4 py-4 flex-shrink-0">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-3">
            <button
              onClick={() => router.push("/dashboard")}
              className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
              aria-label="Back to dashboard"
            >
              <svg
                className="w-5 h-5 text-gray-600"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
                aria-hidden="true"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M10 19l-7-7m0 0l7-7m-7 7h18"
                />
              </svg>
            </button>
            <div>
              <h1 className="text-xl sm:text-2xl font-bold text-gray-900">
                AI Task Assistant
              </h1>
              <p className="text-xs sm:text-sm text-gray-500 mt-0.5">
                Manage your tasks with natural language
              </p>
            </div>
          </div>

          <div className="hidden sm:flex items-center gap-2 text-sm text-gray-600 bg-gray-50 px-3 py-2 rounded-lg">
            <svg
              className="w-4 h-4 text-green-600"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
              aria-hidden="true"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
              />
            </svg>
            <span className="font-medium">Online</span>
          </div>
        </div>
      </header>

      {/* Chat Interface - Full height */}
      <main className="flex-1 overflow-hidden bg-gray-50">
        <div className="h-full max-w-4xl mx-auto">
          <ChatInterface />
        </div>
      </main>
    </div>
  );
}
