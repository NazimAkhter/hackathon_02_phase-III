'use client';

import React from 'react';
import { ErrorMessage } from '@/components/ui/ErrorMessage';

interface AuthErrorDisplayProps {
  error: string | null;
  onDismiss?: () => void;
}

/**
 * Enhanced AuthErrorDisplay Component - Behance Design System
 *
 * Displays authentication errors using the upgraded ErrorMessage component.
 * Features semantic error colors (#d00d00), error icon, animations, and accessibility support.
 *
 * **Features:**
 * - Uses upgraded ErrorMessage component (T022)
 * - Semantic error color (#d00d00) from design tokens
 * - AlertCircle icon for visual feedback
 * - Smooth fade-in/fade-out animations
 * - WCAG 2.1 AA compliant
 * - Light/dark theme adaptation
 * - Respects prefers-reduced-motion
 *
 * @example
 * ```tsx
 * <AuthErrorDisplay
 *   error={errorMessage}
 *   onDismiss={() => setError(null)}
 * />
 * ```
 */
export default function AuthErrorDisplay({ error, onDismiss }: AuthErrorDisplayProps) {
  if (!error) {
    return null;
  }

  return <ErrorMessage message={error} onDismiss={onDismiss} />;
}
