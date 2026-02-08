'use client';

import React from 'react';
import { useRouter } from 'next/navigation';
import SignupForm from '@/components/auth/SignupForm';
import Link from 'next/link';

export default function SignupPage() {
  const router = useRouter();

  const handleSignupSuccess = (user: { id: string; email: string }) => {
    // After successful signup, always redirect to dashboard
    router.push('/dashboard');
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-background py-8 md:py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-md w-full space-y-6 md:space-y-8">
        <div className="text-center">
          <h2 className="mt-4 md:mt-6 text-3xl md:text-4xl font-bold text-foreground tracking-tight">
            Create your account
          </h2>
          <p className="mt-3 text-base text-muted-foreground">
            Or{' '}
            <Link
              href="/signin"
              className="font-semibold text-primary hover:text-primary/90 transition-colors duration-200"
            >
              sign in to your existing account
            </Link>
          </p>
        </div>

        <div className="mt-8 bg-card py-8 px-6 shadow-md border border-border rounded-xl sm:px-10">
          <SignupForm onSuccess={handleSignupSuccess} />
        </div>

        <div className="text-center">
          <p className="text-xs text-muted-foreground">
            By signing up, you agree to our Terms of Service and Privacy Policy
          </p>
        </div>
      </div>
    </div>
  );
}
