"use client";

import React from "react";
import { motion, HTMLMotionProps } from "framer-motion";
import { Spinner } from "./Spinner";
import { useReducedMotion } from "@/hooks/useReducedMotion";

interface ButtonProps {
  variant?: "primary" | "secondary" | "outline" | "ghost" | "destructive";
  size?: "sm" | "md" | "lg";
  loading?: boolean;
  /** @deprecated Use 'loading' instead */
  isLoading?: boolean;
  disabled?: boolean;
  children: React.ReactNode;
  className?: string;
  onClick?: (e: React.MouseEvent<HTMLButtonElement>) => void;
  type?: "button" | "submit" | "reset";
  form?: string;
  formAction?: string | ((formData: FormData) => void);
  name?: string;
  value?: string;
  "aria-label"?: string;
  "aria-busy"?: boolean;
  "aria-disabled"?: boolean;
}

/**
 * Enhanced Button Component - Behance Design System
 *
 * A fully accessible, animated button component with 5 variants and 3 sizes.
 * Includes loading state, Framer Motion animations, and respects reduced motion preferences.
 *
 * **Features:**
 * - 5 variants: primary (Behance blue), secondary, outline, ghost, destructive
 * - 3 sizes: sm (28px), md (32px), lg (40px)
 * - Loading state with spinner animation
 * - Framer Motion hover/active/focus animations
 * - 44x44px minimum touch targets on mobile
 * - Visible focus indicators for keyboard navigation
 * - Respects prefers-reduced-motion (WCAG 2.1 AA)
 *
 * @example
 * ```tsx
 * <Button variant="primary" size="md" loading={false} onClick={handleClick}>
 *   Save Changes
 * </Button>
 * ```
 */
export function Button({
  variant = "primary",
  size = "md",
  loading = false,
  isLoading = false,
  disabled,
  children,
  className = "",
  ...props
}: ButtonProps) {
  const prefersReducedMotion = useReducedMotion();
  const isLoadingState = loading || isLoading;

  // Base classes with accessibility and design tokens
  const baseClasses =
    "inline-flex items-center justify-center font-medium rounded-md focus:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors relative overflow-hidden";

  // Variant classes using Behance design system colors
  const variantClasses = {
    primary:
      "bg-[var(--primary)] text-[var(--primary-foreground)] hover:bg-[var(--primary-hover)] active:bg-[var(--primary-active)] focus-visible:ring-[var(--ring)] shadow-[var(--shadow-sm)]",
    secondary:
      "bg-[var(--secondary)] text-[var(--secondary-foreground)] hover:bg-[var(--muted)] active:bg-[var(--border)] focus-visible:ring-[var(--ring)] border border-[var(--border)]",
    outline:
      "bg-transparent text-[var(--foreground)] hover:bg-[var(--accent)] hover:text-[var(--accent-foreground)] active:bg-[var(--muted)] focus-visible:ring-[var(--ring)] border-2 border-[var(--border)]",
    ghost:
      "bg-transparent text-[var(--foreground)] hover:bg-[var(--accent)] hover:text-[var(--accent-foreground)] active:bg-[var(--muted)] focus-visible:ring-[var(--ring)]",
    destructive:
      "bg-[var(--destructive)] text-[var(--destructive-foreground)] hover:opacity-90 active:opacity-80 focus-visible:ring-[var(--error)] shadow-[var(--shadow-sm)]",
  };

  // Size classes with minimum touch targets (44x44px on mobile)
  const sizeClasses = {
    sm: "h-[28px] px-3 py-1 text-sm min-w-[44px] min-h-[44px] md:min-h-[28px]",
    md: "h-[32px] px-4 py-1.5 text-base min-w-[44px] min-h-[44px] md:min-h-[32px]",
    lg: "h-[40px] px-6 py-2 text-lg min-w-[44px] min-h-[44px] md:min-h-[40px]",
  };

  // Animation variants for Framer Motion
  const motionVariants = {
    hover: prefersReducedMotion ? {} : { scale: 1.02 },
    tap: prefersReducedMotion ? {} : { scale: 0.98 },
  };

  return (
    <motion.button
      className={`${baseClasses} ${variantClasses[variant]} ${sizeClasses[size]} ${className}`}
      disabled={disabled || isLoadingState}
      variants={motionVariants}
      whileHover="hover"
      whileTap="tap"
      transition={{
        duration: prefersReducedMotion ? 0 : 0.15,
        ease: [0.4, 0, 0.2, 1],
      }}
      aria-busy={isLoadingState}
      aria-disabled={disabled || isLoadingState}
      {...props}
    >
      {isLoadingState && (
        <Spinner
          size="sm"
          className="mr-2 border-current border-t-transparent"
        />
      )}
      {children}
    </motion.button>
  );
}
