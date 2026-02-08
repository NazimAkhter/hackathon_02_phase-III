"use client";

import React, { forwardRef, useState } from "react";
import { motion } from "framer-motion";
import { useReducedMotion } from "@/hooks/useReducedMotion";

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  helperText?: string;
  fullWidth?: boolean;
  prefixIcon?: React.ReactNode;
  suffixIcon?: React.ReactNode;
}

/**
 * Enhanced Input Component - Behance Design System
 *
 * A fully accessible input component with animated focus states, error handling,
 * and support for prefix/suffix icons. Respects reduced motion preferences.
 *
 * **Features:**
 * - Animated focus state with Behance blue border transition
 * - Error state with error message support
 * - Disabled state styling
 * - Label and helper text support
 * - Prefix/suffix icon support (optional)
 * - WCAG 2.1 AA compliant (aria-label, aria-describedby, aria-invalid)
 * - Smooth focus border animation using Framer Motion
 * - Respects prefers-reduced-motion
 *
 * @example
 * ```tsx
 * <Input
 *   label="Email"
 *   type="email"
 *   error={errors.email}
 *   helperText="We'll never share your email"
 *   prefixIcon={<MailIcon />}
 * />
 * ```
 */
export const Input = forwardRef<HTMLInputElement, InputProps>(
  (
    {
      label,
      error,
      helperText,
      fullWidth = false,
      prefixIcon,
      suffixIcon,
      className = "",
      id,
      disabled,
      ...props
    },
    ref
  ) => {
    const prefersReducedMotion = useReducedMotion();
    const [isFocused, setIsFocused] = useState(false);

    const inputId = id || label?.toLowerCase().replace(/\s+/g, "-");
    const errorId = `${inputId}-error`;
    const helperId = `${inputId}-helper`;

    // Base classes with design tokens
    const baseClasses =
      "block w-full px-3 py-2 h-[44px] border rounded-md bg-[var(--background)] text-[var(--foreground)] placeholder-[var(--muted-foreground)] focus:outline-none transition-all";

    // Dynamic border classes based on state
    const borderClasses = error
      ? "border-[var(--error)] focus:border-[var(--error)] focus:ring-2 focus:ring-[var(--error)] focus:ring-opacity-20"
      : "border-[var(--input)] focus:border-[var(--primary)] focus:ring-2 focus:ring-[var(--ring)] focus:ring-opacity-20";

    // Disabled state
    const disabledClasses = disabled
      ? "bg-[var(--muted)] cursor-not-allowed opacity-60"
      : "";

    // Icon padding adjustments
    const paddingClasses = `${prefixIcon ? "pl-10" : ""} ${
      suffixIcon ? "pr-10" : ""
    }`;

    const widthClasses = fullWidth ? "w-full" : "";

    // Animation variants for border glow effect
    const borderVariants = {
      focused: prefersReducedMotion
        ? {}
        : {
            boxShadow: error
              ? "0 0 0 3px rgba(208, 13, 0, 0.1)"
              : "0 0 0 3px rgba(0, 87, 255, 0.1)",
          },
      unfocused: {
        boxShadow: "0 0 0 0px rgba(0, 87, 255, 0)",
      },
    };

    return (
      <div className={widthClasses}>
        {/* Label */}
        {label && (
          <label
            htmlFor={inputId}
            className="block text-sm font-medium text-[var(--foreground)] mb-1.5"
          >
            {label}
          </label>
        )}

        {/* Input Container */}
        <motion.div
          className="relative"
          variants={borderVariants}
          animate={isFocused ? "focused" : "unfocused"}
          transition={{
            duration: prefersReducedMotion ? 0 : 0.2,
            ease: [0.4, 0, 0.2, 1],
          }}
        >
          {/* Prefix Icon */}
          {prefixIcon && (
            <div className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--muted-foreground)] pointer-events-none">
              {prefixIcon}
            </div>
          )}

          {/* Input Field */}
          <input
            ref={ref}
            id={inputId}
            className={`${baseClasses} ${borderClasses} ${disabledClasses} ${paddingClasses} ${className}`}
            disabled={disabled}
            onFocus={() => setIsFocused(true)}
            onBlur={() => setIsFocused(false)}
            aria-invalid={error ? "true" : "false"}
            aria-describedby={
              error ? errorId : helperText ? helperId : undefined
            }
            aria-label={!label ? props["aria-label"] : undefined}
            {...props}
          />

          {/* Suffix Icon */}
          {suffixIcon && (
            <div className="absolute right-3 top-1/2 -translate-y-1/2 text-[var(--muted-foreground)] pointer-events-none">
              {suffixIcon}
            </div>
          )}
        </motion.div>

        {/* Error Message */}
        {error && (
          <motion.p
            id={errorId}
            className="mt-1.5 text-sm text-[var(--error)] flex items-start gap-1"
            role="alert"
            initial={prefersReducedMotion ? {} : { opacity: 0, y: -4 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: prefersReducedMotion ? 0 : 0.2 }}
          >
            <span aria-hidden="true">⚠</span>
            <span>{error}</span>
          </motion.p>
        )}

        {/* Helper Text */}
        {helperText && !error && (
          <p
            id={helperId}
            className="mt-1.5 text-sm text-[var(--muted-foreground)]"
          >
            {helperText}
          </p>
        )}
      </div>
    );
  }
);

Input.displayName = "Input";
