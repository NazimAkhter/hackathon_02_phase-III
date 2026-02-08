"use client";

import React from "react";
import { motion } from "framer-motion";
import { useReducedMotion } from "@/hooks/useReducedMotion";

interface LoadingSpinnerProps {
  size?: "sm" | "md" | "lg";
  variant?: "inline" | "fullscreen";
  label?: string;
}

/**
 * Enhanced LoadingSpinner Component - Behance Design System
 *
 * Displays an animated loading spinner with Behance blue color (#0057ff).
 * Supports 3 sizes, optional text label, and respects reduced motion preferences.
 *
 * **Features:**
 * - Behance blue (#0057ff) spinner color
 * - 3 sizes: sm (16px), md (24px), lg (48px)
 * - Optional text label below spinner
 * - Smooth rotation animation using CSS
 * - Accessible (role="status", aria-label)
 * - Respects prefers-reduced-motion (shows static indicator)
 * - Light/dark theme adaptation
 *
 * @example
 * ```tsx
 * <LoadingSpinner size="md" label="Loading tasks..." />
 * <LoadingSpinner size="lg" variant="fullscreen" />
 * ```
 */
export function LoadingSpinner({
  size = "md",
  variant = "inline",
  label,
}: LoadingSpinnerProps) {
  const prefersReducedMotion = useReducedMotion();

  // Size classes
  const sizeClasses = {
    sm: "h-4 w-4 border-2", // 16px
    md: "h-6 w-6 border-2", // 24px
    lg: "h-12 w-12 border-4", // 48px
  };

  // Text size classes for label
  const labelSizeClasses = {
    sm: "text-xs",
    md: "text-sm",
    lg: "text-base",
  };

  const spinner = (
    <div className="flex flex-col items-center justify-center gap-2">
      {prefersReducedMotion ? (
        // Static indicator for reduced motion
        <div
          className={`rounded-full border-solid border-[var(--primary)] border-t-transparent ${sizeClasses[size]}`}
          role="status"
          aria-label={label || "Loading"}
        >
          <span className="sr-only">{label || "Loading..."}</span>
        </div>
      ) : (
        // Animated spinner
        <motion.div
          className={`rounded-full border-solid border-[var(--primary)] border-t-transparent ${sizeClasses[size]}`}
          role="status"
          aria-label={label || "Loading"}
          animate={{ rotate: 360 }}
          transition={{
            duration: 1,
            repeat: Infinity,
            ease: "linear",
          }}
        >
          <span className="sr-only">{label || "Loading..."}</span>
        </motion.div>
      )}

      {/* Optional Text Label */}
      {label && (
        <p
          className={`text-[var(--muted-foreground)] ${labelSizeClasses[size]} font-medium`}
          aria-hidden="true"
        >
          {label}
        </p>
      )}
    </div>
  );

  // Fullscreen variant
  if (variant === "fullscreen") {
    return (
      <motion.div
        className="fixed inset-0 flex items-center justify-center bg-[var(--background)]/80 backdrop-blur-sm z-50"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: prefersReducedMotion ? 0 : 0.15 }}
      >
        {spinner}
      </motion.div>
    );
  }

  // Inline variant
  return spinner;
}
