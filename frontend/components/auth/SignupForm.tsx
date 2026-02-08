'use client';

import React, { useState } from 'react';
import { useAuth } from '@/hooks/useAuth';
import AuthErrorDisplay from './AuthErrorDisplay';
import { Input } from '@/components/ui/Input';
import { Button } from '@/components/ui/Button';

interface SignupFormProps {
  onSuccess?: (user: { id: string; email: string }) => void;
}

/**
 * Enhanced SignupForm Component - Behance Design System
 *
 * User signup form with upgraded Input and Button components.
 * Features error states, loading states, validation, and accessibility support.
 *
 * **Features:**
 * - Upgraded Input components with error states
 * - Upgraded Button component with loading state
 * - Form validation with error feedback
 * - Password confirmation matching
 * - 44x44px minimum touch targets
 * - WCAG 2.1 AA compliant (labels, ARIA attributes)
 * - Light/dark theme adaptation
 * - Responsive spacing using design tokens
 *
 * @example
 * ```tsx
 * <SignupForm onSuccess={(user) => console.log('Signed up:', user)} />
 * ```
 */
export default function SignupForm({ onSuccess }: SignupFormProps) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [fieldErrors, setFieldErrors] = useState<{
    email?: string;
    password?: string;
    confirmPassword?: string;
  }>({});
  const [isLoading, setIsLoading] = useState(false);
  const { signup } = useAuth();

  const validateForm = (): boolean => {
    const errors: {
      email?: string;
      password?: string;
      confirmPassword?: string;
    } = {};

    // Email validation
    if (!email) {
      errors.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(email)) {
      errors.email = 'Please enter a valid email address';
    }

    // Password validation
    if (!password) {
      errors.password = 'Password is required';
    } else if (password.length < 8) {
      errors.password = 'Password must be at least 8 characters';
    } else if (!/[a-zA-Z]/.test(password) || !/[0-9]/.test(password)) {
      errors.password = 'Password must contain both letters and numbers';
    }

    // Confirm password validation
    if (!confirmPassword) {
      errors.confirmPassword = 'Please confirm your password';
    } else if (password !== confirmPassword) {
      errors.confirmPassword = 'Passwords do not match';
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
      // Use AuthProvider's signup function which handles auth state and routing
      await signup(email, password);

      // Success - clear form
      setEmail('');
      setPassword('');
      setConfirmPassword('');

      // Note: AuthProvider's signup function already handles routing to /dashboard
      // The onSuccess callback is optional and may not be needed
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Signup failed. Please try again.';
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
        autoComplete="new-password"
        required
        value={password}
        onChange={(e) => {
          setPassword(e.target.value);
          if (fieldErrors.password) {
            setFieldErrors((prev) => ({ ...prev, password: undefined }));
          }
        }}
        error={fieldErrors.password}
        helperText="Must be at least 8 characters with letters and numbers"
        placeholder="Min. 8 characters with letters and numbers"
        disabled={isLoading}
        fullWidth
      />

      <Input
        id="confirmPassword"
        name="confirmPassword"
        type="password"
        label="Confirm Password"
        autoComplete="new-password"
        required
        value={confirmPassword}
        onChange={(e) => {
          setConfirmPassword(e.target.value);
          if (fieldErrors.confirmPassword) {
            setFieldErrors((prev) => ({ ...prev, confirmPassword: undefined }));
          }
        }}
        error={fieldErrors.confirmPassword}
        placeholder="Re-enter your password"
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
        {isLoading ? 'Creating account...' : 'Sign up'}
      </Button>
    </form>
  );
}
