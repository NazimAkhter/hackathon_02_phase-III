"use client";

import React from "react";
import { motion } from "framer-motion";
import { useReducedMotion } from "@/hooks/useReducedMotion";

/**
 * Enhanced TaskSkeleton component with smooth pulse animation
 *
 * Features:
 * - Smooth pulse animation using Framer Motion
 * - Uses design system tokens for colors
 * - Respects prefers-reduced-motion
 * - Variable width for realistic loading appearance
 *
 * Shows animated loading skeleton for task list items
 * Displays 5 skeleton items by default to match typical task list
 */
export function TaskSkeleton({ count = 5 }: { count?: number }) {
  const shouldReduceMotion = useReducedMotion();

  const pulseVariants = {
    initial: { opacity: 1 },
    animate: {
      opacity: shouldReduceMotion ? 1 : [1, 0.5, 1],
      transition: {
        duration: shouldReduceMotion ? 0 : 1.5,
        repeat: Infinity,
        ease: "easeInOut",
      },
    },
  };

  return (
    <div className="space-y-3">
      {Array.from({ length: count }).map((_, index) => (
        <motion.div
          key={index}
          className="flex items-center gap-3 p-4 bg-card border border-border rounded-lg shadow-sm"
          aria-hidden="true"
          initial="initial"
          animate="animate"
          variants={pulseVariants}
        >
          {/* Checkbox skeleton */}
          <div className="h-5 w-5 min-h-[44px] min-w-[44px] md:min-h-[20px] md:min-w-[20px] rounded border-2 border-border bg-muted flex-shrink-0" />

          {/* Title skeleton */}
          <div className="flex-1 min-w-0 space-y-2">
            <div
              className="h-4 bg-muted rounded"
              style={{ width: `${60 + Math.random() * 30}%` }}
            />
            <div className="h-3 bg-muted/60 rounded w-20" />
          </div>

          {/* Action buttons skeleton */}
          <div className="flex gap-2 flex-shrink-0">
            <div className="h-8 w-12 bg-muted rounded" />
            <div className="h-8 w-14 bg-muted rounded" />
          </div>
        </motion.div>
      ))}
    </div>
  );
}
