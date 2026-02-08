"use client";

import React, { useState } from "react";
import { motion } from "framer-motion";
import { useReducedMotion } from "@/hooks/useReducedMotion";

interface CardProps {
  elevation?: "flat" | "base" | "md" | "lg";
  padding?: "none" | "sm" | "md" | "lg";
  hoverable?: boolean;
  children: React.ReactNode;
  className?: string;
  onClick?: (e: React.MouseEvent<HTMLDivElement>) => void;
  onMouseEnter?: (e: React.MouseEvent<HTMLDivElement>) => void;
  onMouseLeave?: (e: React.MouseEvent<HTMLDivElement>) => void;
  id?: string;
  role?: string;
  "aria-label"?: string;
}

interface CardHeaderProps {
  children: React.ReactNode;
  className?: string;
}

interface CardTitleProps {
  children: React.ReactNode;
  className?: string;
}

interface CardDescriptionProps {
  children: React.ReactNode;
  className?: string;
}

interface CardContentProps {
  children: React.ReactNode;
  className?: string;
}

/**
 * Enhanced Card Component - Behance Design System
 *
 * A flexible card container with elevation variants, padding options,
 * and optional hover effects. Respects reduced motion preferences.
 *
 * **Features:**
 * - 4 elevation variants: flat (no shadow), base, md, lg
 * - Hover state with elevation increase animation (optional)
 * - 4 padding variants: none, sm (12px), md (16px), lg (24px)
 * - Behance border radius (6-8px)
 * - Theme-adaptive background (light/dark)
 * - Optional hoverable prop for interactive cards
 * - Respects prefers-reduced-motion (WCAG 2.1 AA)
 *
 * @example
 * ```tsx
 * <Card elevation="base" padding="md" hoverable>
 *   <CardHeader>
 *     <CardTitle>Card Title</CardTitle>
 *     <CardDescription>Card description</CardDescription>
 *   </CardHeader>
 *   <CardContent>Card content</CardContent>
 * </Card>
 * ```
 */
export function Card({
  elevation = "base",
  padding = "md",
  hoverable = false,
  children,
  className = "",
  ...props
}: CardProps) {
  const prefersReducedMotion = useReducedMotion();
  const [isHovered, setIsHovered] = useState(false);

  // Elevation classes using design system shadow tokens
  const elevationClasses = {
    flat: "shadow-none",
    base: "shadow-[var(--shadow-sm)]",
    md: "shadow-[var(--shadow-base)]",
    lg: "shadow-[var(--shadow-md)]",
  };

  // Padding classes
  const paddingClasses = {
    none: "p-0",
    sm: "p-3", // 12px
    md: "p-4", // 16px
    lg: "p-6", // 24px
  };

  // Base classes with design tokens
  const baseClasses =
    "rounded-lg border border-[var(--border)] bg-[var(--card)] text-[var(--card-foreground)] transition-all";

  // Hover elevation mapping (only if hoverable)
  const getHoverElevation = () => {
    if (!hoverable) return elevationClasses[elevation];

    const elevationMap = {
      flat: "shadow-[var(--shadow-sm)]",
      base: "shadow-[var(--shadow-base)]",
      md: "shadow-[var(--shadow-md)]",
      lg: "shadow-[var(--shadow-lg)]",
    };

    return isHovered ? elevationMap[elevation] : elevationClasses[elevation];
  };

  // Animation variants for hover effect
  const hoverVariants = hoverable
    ? {
        hover: prefersReducedMotion
          ? { y: 0 }
          : {
              y: -2,
            },
        rest: {
          y: 0,
        },
      }
    : undefined;

  // Transition for hover animation
  const hoverTransition = {
    duration: prefersReducedMotion ? 0 : 0.2,
    ease: [0.4, 0, 0.2, 1] as const,
  };

  return (
    <motion.div
      className={`${baseClasses} ${getHoverElevation()} ${
        paddingClasses[padding]
      } ${hoverable ? "cursor-pointer" : ""} ${className}`}
      onHoverStart={() => hoverable && setIsHovered(true)}
      onHoverEnd={() => hoverable && setIsHovered(false)}
      variants={hoverVariants}
      animate={isHovered ? "hover" : "rest"}
      transition={hoverTransition}
      {...props}
    >
      {children}
    </motion.div>
  );
}

/**
 * CardHeader component
 * Header section of the card with consistent spacing
 */
export function CardHeader({
  children,
  className = "",
  ...props
}: CardHeaderProps) {
  return (
    <div
      className={`flex flex-col space-y-1.5 p-6 ${className}`}
      {...props}
    >
      {children}
    </div>
  );
}

/**
 * CardTitle component
 * Semantic heading for card title
 */
export function CardTitle({
  children,
  className = "",
  ...props
}: CardTitleProps) {
  return (
    <h3
      className={`text-2xl font-semibold leading-none tracking-tight text-[var(--card-foreground)] ${className}`}
      {...props}
    >
      {children}
    </h3>
  );
}

/**
 * CardDescription component
 * Descriptive text in card header with muted styling
 */
export function CardDescription({
  children,
  className = "",
  ...props
}: CardDescriptionProps) {
  return (
    <p
      className={`text-sm text-[var(--muted-foreground)] ${className}`}
      {...props}
    >
      {children}
    </p>
  );
}

/**
 * CardContent component
 * Main content area of the card
 */
export function CardContent({
  children,
  className = "",
  ...props
}: CardContentProps) {
  return (
    <div className={`p-6 pt-0 ${className}`} {...props}>
      {children}
    </div>
  );
}
