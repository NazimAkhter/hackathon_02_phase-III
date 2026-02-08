"use client";

import React from "react";
import { motion } from "framer-motion";
import { useReducedMotion } from "@/hooks/useReducedMotion";
import { Button } from "@/components/ui/Button";

interface EmptyStateProps {
  message: string;
  description?: string;
  icon?: React.ReactNode;
  action?: React.ReactNode;
  actionLabel?: string;
  onAction?: () => void;
  className?: string;
}

/**
 * Enhanced EmptyState Component - Behance Design System
 *
 * Displays an empty state with message, optional icon, description, and call-to-action.
 * Features fade-in animation, improved typography hierarchy, and theme adaptation.
 *
 * **Features:**
 * - Fade-in animation on mount using Framer Motion
 * - Improved typography hierarchy (larger heading, smaller description)
 * - Optional icon/illustration support
 * - Integrated upgraded Button component for CTA
 * - Light/dark theme adaptation
 * - Respects prefers-reduced-motion
 * - Responsive spacing using design tokens
 *
 * @example
 * ```tsx
 * <EmptyState
 *   message="No tasks yet"
 *   description="Create your first task to get started"
 *   icon={<TaskIcon />}
 *   actionLabel="Create Task"
 *   onAction={handleCreateTask}
 * />
 * ```
 */
export function EmptyState({
  message,
  description,
  icon,
  action,
  actionLabel,
  onAction,
  className = "",
}: EmptyStateProps) {
  const prefersReducedMotion = useReducedMotion();

  // Animation variants
  const containerVariants = {
    initial: prefersReducedMotion
      ? { opacity: 1 }
      : { opacity: 0, y: 10, scale: 0.98 },
    animate: {
      opacity: 1,
      y: 0,
      scale: 1,
    },
  };

  const containerTransition = {
    duration: 0.3,
    ease: [0.4, 0, 0.2, 1] as [number, number, number, number],
    staggerChildren: 0.1,
  };

  const childVariants = {
    initial: prefersReducedMotion ? { opacity: 1 } : { opacity: 0, y: 5 },
    animate: {
      opacity: 1,
      y: 0,
    },
  };

  const childTransition = {
    duration: 0.25,
    ease: [0.4, 0, 0.2, 1] as [number, number, number, number],
  };

  return (
    <motion.div
      className={`flex flex-col items-center justify-center py-12 px-4 text-center ${className}`}
      variants={containerVariants}
      initial="initial"
      animate="animate"
      transition={prefersReducedMotion ? { duration: 0 } : containerTransition}
    >
      {/* Icon */}
      {icon && (
        <motion.div
          className="mb-6 text-[var(--muted-foreground)] flex items-center justify-center"
          variants={childVariants}
          transition={prefersReducedMotion ? { duration: 0 } : childTransition}
        >
          {icon}
        </motion.div>
      )}

      {/* Message (Heading) */}
      <motion.h2
        className="text-2xl font-semibold text-[var(--foreground)] mb-2"
        variants={childVariants}
        transition={prefersReducedMotion ? { duration: 0 } : childTransition}
      >
        {message}
      </motion.h2>

      {/* Description */}
      {description && (
        <motion.p
          className="text-base text-[var(--muted-foreground)] max-w-md mb-6"
          variants={childVariants}
          transition={prefersReducedMotion ? { duration: 0 } : childTransition}
        >
          {description}
        </motion.p>
      )}

      {/* Call-to-Action */}
      {(action || (actionLabel && onAction)) && (
        <motion.div
          variants={childVariants}
          transition={prefersReducedMotion ? { duration: 0 } : childTransition}
        >
          {action || (
            <Button
              variant="primary"
              size="md"
              onClick={onAction}
              aria-label={actionLabel}
            >
              {actionLabel}
            </Button>
          )}
        </motion.div>
      )}
    </motion.div>
  );
}
