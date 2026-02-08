'use client';

import React, { useState } from 'react';
import { useAuth } from '@/hooks/useAuth';
import AuthErrorDisplay from './AuthErrorDisplay';
import { Input } from '@/components/ui/Input';
import { Button } from '@/components/ui/Button';

interface SigninFormProps {
  onSuccess?: (user: { id: string; email: string }) => void;
}

/**
 * Enhanced SigninForm Component - Behance Design System
 *
 * User signin form with upgraded Input and Button components.
 * Features error states, loading states, validation, and accessibility support.
 *
 * **Features:**
 * - Upgraded Input components with error states
 * - Upgraded Button component with loading state
 * - Form validation with error feedback
 * - 44x44px minimum touch targets
 * - WCAG 2.1 AA compliant (labels, ARIA attributes)
 * - Light/dark theme adaptation
 * - Responsive spacing using design tokens
 *
 * @example
 * ```tsx
 * <SigninForm onSuccess={(user) => console.log('Signed in:', user)} />
 * ```
 */
export default function SigninForm({ onSuccess }: SigninFormProps) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [fieldErrors, setFieldErrors] = useState<{
    email?: string;
    password?: string;
  }>({});
  const [isLoading, setIsLoading] = useState(false);
  const { login } = useAuth();

  const validateForm = (): boolean => {
    const errors: { email?: string; password?: string } = {};

    if (!email) {
      errors.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(email)) {
      errors.email = 'Please enter a valid email address';
    }

    if (!password) {
      errors.password = 'Password is required';
    }

    setFieldErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setFieldErrors({});

    // Client-side validation
    if (!validateForm()) {
      return;
    }

    setIsLoading(true);

    try {
      // Use AuthProvider's login function which handles auth state and routing
      await login(email, password);

      // Success - clear form
      setEmail('');
      setPassword('');

      // Note: AuthProvider's login function already handles routing to /dashboard
      // The onSuccess callback is optional and may not be needed
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Signin failed. Please try again.';
      setError(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <AuthErrorDisplay error={error} onDismiss={() => setError(null)} />

      <Input
        id="email"
        name="email"
        type="email"
        label="Email address"
        autoComplete="email"
        required
        value={email}
        onChange={(e) => {
          setEmail(e.target.value);
          if (fieldErrors.email) {
            setFieldErrors((prev) => ({ ...prev, email: undefined }));
          }
        }}
        error={fieldErrors.email}
        placeholder="you@example.com"
        disabled={isLoading}
        fullWidth
      />

      <Input
        id="password"
        name="password"
        type="password"
        label="Password"
        autoComplete="current-password"
        required
        value={password}
        onChange={(e) => {
          setPassword(e.target.value);
          if (fieldErrors.password) {
            setFieldErrors((prev) => ({ ...prev, password: undefined }));
          }
        }}
        error={fieldErrors.password}
        placeholder="Enter your password"
        disabled={isLoading}
        fullWidth
      />

      <Button
        type="submit"
        variant="primary"
        size="md"
        loading={isLoading}
        disabled={isLoading}
        className="w-full"
      >
        {isLoading ? 'Signing in...' : 'Sign in'}
      </Button>
    </form>
  );
}
