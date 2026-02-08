"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/hooks/useAuth";
import Link from "next/link";
import { Button } from "@/components/ui/Button";

export default function Home() {
  const router = useRouter();
  const { isAuthenticated, isLoading } = useAuth();

  useEffect(() => {
    if (!isLoading && isAuthenticated) {
      router.push("/dashboard");
    }
  }, [isAuthenticated, isLoading, router]);

  if (isLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-background">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
      </div>
    );
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-background">
      <main className="flex flex-col items-center justify-center px-4 sm:px-6 lg:px-8 py-12 lg:py-16 text-center max-w-5xl mx-auto">
        {/* Hero Section */}
        <div className="mb-12 lg:mb-16 space-y-6">
          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold text-foreground tracking-tight">
            Todo App
          </h1>
          <p className="text-lg sm:text-xl lg:text-2xl text-muted-foreground max-w-2xl mx-auto leading-relaxed">
            Organize your tasks efficiently with our simple and powerful todo application
          </p>
        </div>

        {/* CTA Buttons */}
        <div className="flex flex-col sm:flex-row gap-4 w-full max-w-md mb-16 lg:mb-20">
          <Link href="/signin" className="flex-1">
            <Button variant="primary" size="lg" className="w-full">
              Sign In
            </Button>
          </Link>
          <Link href="/signup" className="flex-1">
            <Button variant="outline" size="lg" className="w-full">
              Sign Up
            </Button>
          </Link>
        </div>

        {/* Feature Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 lg:gap-8 w-full max-w-4xl">
          <div className="bg-card rounded-xl p-6 lg:p-8 shadow-sm border border-border hover:shadow-md transition-shadow duration-200">
            <div className="flex items-center justify-center h-14 w-14 rounded-lg bg-primary/10 text-primary mx-auto mb-5">
              <svg className="h-7 w-7" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
              </svg>
            </div>
            <h3 className="text-lg font-semibold text-foreground mb-3">Create Tasks</h3>
            <p className="text-sm text-muted-foreground leading-relaxed">Quickly add and organize your tasks with an intuitive interface</p>
          </div>

          <div className="bg-card rounded-xl p-6 lg:p-8 shadow-sm border border-border hover:shadow-md transition-shadow duration-200">
            <div className="flex items-center justify-center h-14 w-14 rounded-lg bg-primary/10 text-primary mx-auto mb-5">
              <svg className="h-7 w-7" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <h3 className="text-lg font-semibold text-foreground mb-3">Track Progress</h3>
            <p className="text-sm text-muted-foreground leading-relaxed">Mark tasks as complete and stay organized with visual feedback</p>
          </div>

          <div className="bg-card rounded-xl p-6 lg:p-8 shadow-sm border border-border hover:shadow-md transition-shadow duration-200">
            <div className="flex items-center justify-center h-14 w-14 rounded-lg bg-primary/10 text-primary mx-auto mb-5">
              <svg className="h-7 w-7" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
              </svg>
            </div>
            <h3 className="text-lg font-semibold text-foreground mb-3">Secure & Private</h3>
            <p className="text-sm text-muted-foreground leading-relaxed">Your tasks are safe and only visible to you with secure authentication</p>
          </div>
        </div>
      </main>
    </div>
  );
}
