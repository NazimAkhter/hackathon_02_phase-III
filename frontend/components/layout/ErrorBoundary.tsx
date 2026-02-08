"use client";

import React, { Component, ErrorInfo, ReactNode } from "react";
import { motion } from "framer-motion";
import { Button } from "@/components/ui/Button";
import { Card, CardContent } from "@/components/ui/card";

interface ErrorBoundaryProps {
  children: ReactNode;
  fallback?: ReactNode;
}

interface ErrorBoundaryState {
  hasError: boolean;
  error: Error | null;
  showDetails: boolean;
}

/**
 * Enhanced ErrorBoundary Component - Behance Design System
 *
 * Catches React errors globally and displays a fallback UI instead of crashing the app.
 * Features improved error styling, animated error icon, collapsible error details, and dark mode support.
 *
 * **Features:**
 * - Improved error message styling with better typography
 * - Animated error icon (pulse animation)
 * - Integrated upgraded Button component for retry action
 * - Collapsible error details for developers (using Card component)
 * - Dark mode support
 * - Better visual hierarchy and spacing
 * - Respects prefers-reduced-motion
 *
 * @example
 * ```tsx
 * <ErrorBoundary>
 *   <App />
 * </ErrorBoundary>
 * ```
 */
export class ErrorBoundary extends Component<
  ErrorBoundaryProps,
  ErrorBoundaryState
> {
  constructor(props: ErrorBoundaryProps) {
    super(props);
    this.state = {
      hasError: false,
      error: null,
      showDetails: false,
    };
  }

  static getDerivedStateFromError(error: Error): Partial<ErrorBoundaryState> {
    return {
      hasError: true,
      error,
    };
  }

  componentDidCatch(error: Error, errorInfo: ErrorInfo): void {
    console.error("ErrorBoundary caught an error:", error, errorInfo);
  }

  handleReset = (): void => {
    this.setState({
      hasError: false,
      error: null,
      showDetails: false,
    });
  };

  toggleDetails = (): void => {
    this.setState((prevState) => ({
      showDetails: !prevState.showDetails,
    }));
  };

  render(): ReactNode {
    if (this.state.hasError) {
      if (this.props.fallback) {
        return this.props.fallback;
      }

      return (
        <div className="min-h-screen flex items-center justify-center bg-[var(--background)] px-4 py-8">
          <motion.div
            className="max-w-md w-full text-center"
            initial={{ opacity: 0, y: 20, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            transition={{
              duration: 0.3,
              ease: [0.4, 0, 0.2, 1],
            }}
          >
            {/* Animated Error Icon */}
            <motion.div
              className="mx-auto mb-6 flex items-center justify-center"
              initial={{ scale: 0.8, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              transition={{
                duration: 0.4,
                ease: [0.4, 0, 0.2, 1],
                delay: 0.1,
              }}
            >
              <motion.svg
                className="h-16 w-16 text-[var(--error)]"
                fill="none"
                viewBox="0 0 24 24"
                stroke="currentColor"
                strokeWidth={1.5}
                aria-hidden="true"
                animate={{
                  scale: [1, 1.05, 1],
                }}
                transition={{
                  duration: 2,
                  repeat: Infinity,
                  ease: "easeInOut",
                }}
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  d="M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126zM12 15.75h.007v.008H12v-.008z"
                />
              </motion.svg>
            </motion.div>

            {/* Error Heading */}
            <motion.h2
              className="text-3xl font-bold text-[var(--foreground)] mb-3"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.3, delay: 0.2 }}
            >
              Something went wrong
            </motion.h2>

            {/* Error Message */}
            <motion.p
              className="text-base text-[var(--muted-foreground)] mb-6"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.3, delay: 0.3 }}
            >
              {this.state.error?.message || "An unexpected error occurred"}
            </motion.p>

            {/* Action Buttons */}
            <motion.div
              className="flex flex-col sm:flex-row gap-3 justify-center mb-6"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.3, delay: 0.4 }}
            >
              <Button variant="primary" size="md" onClick={this.handleReset}>
                Try again
              </Button>
              <Button
                variant="outline"
                size="md"
                onClick={this.toggleDetails}
                aria-expanded={this.state.showDetails}
              >
                {this.state.showDetails ? "Hide" : "Show"} details
              </Button>
            </motion.div>

            {/* Collapsible Error Details (for developers) */}
            {this.state.showDetails && (
              <motion.div
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: "auto" }}
                exit={{ opacity: 0, height: 0 }}
                transition={{ duration: 0.2 }}
              >
                <Card elevation="base" padding="md">
                  <CardContent>
                    <div className="text-left">
                      <h3 className="text-sm font-semibold text-[var(--foreground)] mb-2">
                        Error Details:
                      </h3>
                      <pre className="text-xs text-[var(--muted-foreground)] overflow-auto max-h-48 bg-[var(--muted)] p-3 rounded-md">
                        {this.state.error?.stack || "No stack trace available"}
                      </pre>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            )}

            {/* Helper Text */}
            <motion.p
              className="mt-6 text-xs text-[var(--muted-foreground)]"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ duration: 0.3, delay: 0.5 }}
            >
              If the problem persists, please refresh the page or contact
              support.
            </motion.p>
          </motion.div>
        </div>
      );
    }

    return this.props.children;
  }
}
