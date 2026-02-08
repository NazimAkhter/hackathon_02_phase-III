"use client";

import React, { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useReducedMotion } from "@/hooks/useReducedMotion";

interface ErrorMessageProps {
  message: string;
  onDismiss?: () => void;
  onRetry?: () => void;
}

/**
 * Enhanced ErrorMessage Component - Behance Design System
 *
 * Displays user-friendly error messages with optional dismiss and retry actions.
 * Features semantic error color (#d00d00), Framer Motion animations, and accessibility support.
 *
 * **Features:**
 * - Semantic error color (#d00d00) from design tokens
 * - AlertCircle icon for visual feedback
 * - Dismiss button with smooth fade-out animation
 * - Fade-in animation on mount
 * - WCAG 2.1 AA compliant contrast (4.5:1 minimum)
 * - Light/dark theme adaptation
 * - Respects prefers-reduced-motion
 *
 * @example
 * ```tsx
 * <ErrorMessage
 *   message="Failed to save changes"
 *   onDismiss={() => setError(null)}
 *   onRetry={handleRetry}
 * />
 * ```
 */
export function ErrorMessage({ message, onDismiss, onRetry }: ErrorMessageProps) {
  const prefersReducedMotion = useReducedMotion();
  const [isVisible, setIsVisible] = useState(true);

  const handleDismiss = () => {
    setIsVisible(false);
    // Delay the onDismiss callback to allow fade-out animation
    setTimeout(() => {
      onDismiss?.();
    }, prefersReducedMotion ? 0 : 200);
  };

  // Animation variants
  const containerVariants = {
    initial: prefersReducedMotion
      ? { opacity: 1 }
      : { opacity: 0, y: -10, scale: 0.95 },
    animate: {
      opacity: 1,
      y: 0,
      scale: 1,
    },
    exit: prefersReducedMotion
      ? { opacity: 0 }
      : {
          opacity: 0,
          y: -10,
          scale: 0.95,
        },
  };

  const enterTransition = {
    duration: 0.2,
    ease: [0.4, 0, 0.2, 1] as [number, number, number, number],
  };

  const exitTransition = {
    duration: 0.15,
    ease: [0.4, 0, 1, 1] as [number, number, number, number],
  };

  return (
    <AnimatePresence>
      {isVisible && (
        <motion.div
          className="bg-[var(--error)]/10 border border-[var(--error)] rounded-lg p-4 flex items-start gap-3"
          role="alert"
          aria-live="polite"
          variants={containerVariants}
          initial="initial"
          animate="animate"
          exit="exit"
          transition={prefersReducedMotion ? { duration: 0 } : enterTransition}
        >
          {/* AlertCircle Icon */}
          <svg
            className="w-5 h-5 text-[var(--error)] flex-shrink-0 mt-0.5"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            strokeWidth={2}
            aria-hidden="true"
          >
            <circle cx="12" cy="12" r="10" />
            <line x1="12" y1="8" x2="12" y2="12" />
            <line x1="12" y1="16" x2="12.01" y2="16" />
          </svg>

          {/* Error Message */}
          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium text-[var(--error)]">{message}</p>
          </div>

          {/* Action Buttons */}
          <div className="flex gap-2 flex-shrink-0 items-center">
            {onRetry && (
              <button
                onClick={onRetry}
                className="text-sm font-medium text-[var(--error)] hover:text-[var(--error)]/80 underline focus:outline-none focus-visible:ring-2 focus-visible:ring-[var(--error)] focus-visible:ring-offset-2 rounded transition-colors"
                type="button"
                aria-label="Retry action"
              >
                Retry
              </button>
            )}
            {onDismiss && (
              <motion.button
                onClick={handleDismiss}
                className="text-[var(--error)] hover:text-[var(--error)]/80 focus:outline-none focus-visible:ring-2 focus-visible:ring-[var(--error)] focus-visible:ring-offset-2 rounded p-0.5 transition-colors min-w-[24px] min-h-[24px]"
                aria-label="Dismiss error"
                type="button"
                whileHover={prefersReducedMotion ? {} : { scale: 1.1 }}
                whileTap={prefersReducedMotion ? {} : { scale: 0.9 }}
              >
                <svg
                  className="w-5 h-5"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                  strokeWidth={2}
                  aria-hidden="true"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    d="M6 18L18 6M6 6l12 12"
                  />
                </svg>
              </motion.button>
            )}
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
