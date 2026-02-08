"use client";

import React, { useState } from "react";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import {
  Card,
  CardHeader,
  CardTitle,
  CardDescription,
  CardContent,
} from "@/components/ui/card";

/**
 * Component Demo Page
 *
 * Demonstrates all three upgraded primitive components:
 * - Button (5 variants, 3 sizes, loading state, animations)
 * - Input (focus animations, error states, prefix/suffix icons)
 * - Card (4 elevation variants, 4 padding variants, hover effects)
 */
export default function ComponentsDemoPage() {
  const [email, setEmail] = useState("");
  const [emailError, setEmailError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleEmailChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setEmail(e.target.value);
    if (emailError) setEmailError("");
  };

  const handleSubmit = () => {
    if (!email.includes("@")) {
      setEmailError("Please enter a valid email address");
      return;
    }
    setLoading(true);
    setTimeout(() => setLoading(false), 2000);
  };

  return (
    <div className="min-h-screen bg-background p-4 md:p-8">
      <div className="max-w-6xl mx-auto space-y-12">
        {/* Page Header */}
        <div className="space-y-2">
          <h1 className="text-4xl font-bold text-foreground">
            Primitive Components Demo
          </h1>
          <p className="text-lg text-muted-foreground">
            Behance Design System - Button, Input, and Card components
          </p>
        </div>

        {/* Button Component Demo */}
        <Card elevation="base" padding="lg">
          <CardHeader>
            <CardTitle>Button Component</CardTitle>
            <CardDescription>
              5 variants, 3 sizes, loading state, Framer Motion animations
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-6">
              {/* Variants */}
              <div className="space-y-3">
                <h3 className="text-sm font-semibold text-muted-foreground uppercase">
                  Variants
                </h3>
                <div className="flex flex-wrap gap-3">
                  <Button variant="primary">Primary</Button>
                  <Button variant="secondary">Secondary</Button>
                  <Button variant="outline">Outline</Button>
                  <Button variant="ghost">Ghost</Button>
                  <Button variant="destructive">Destructive</Button>
                </div>
              </div>

              {/* Sizes */}
              <div className="space-y-3">
                <h3 className="text-sm font-semibold text-muted-foreground uppercase">
                  Sizes
                </h3>
                <div className="flex flex-wrap items-center gap-3">
                  <Button variant="primary" size="sm">
                    Small (28px)
                  </Button>
                  <Button variant="primary" size="md">
                    Medium (32px)
                  </Button>
                  <Button variant="primary" size="lg">
                    Large (40px)
                  </Button>
                </div>
              </div>

              {/* States */}
              <div className="space-y-3">
                <h3 className="text-sm font-semibold text-muted-foreground uppercase">
                  States
                </h3>
                <div className="flex flex-wrap gap-3">
                  <Button variant="primary" loading>
                    Loading
                  </Button>
                  <Button variant="primary" disabled>
                    Disabled
                  </Button>
                  <Button
                    variant="primary"
                    onClick={() => alert("Clicked!")}
                  >
                    Click Me
                  </Button>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Input Component Demo */}
        <Card elevation="base" padding="lg">
          <CardHeader>
            <CardTitle>Input Component</CardTitle>
            <CardDescription>
              Animated focus states, error handling, prefix/suffix icons
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-6 max-w-md">
              {/* Basic Input */}
              <Input
                label="Username"
                placeholder="Enter your username"
                helperText="Choose a unique username"
              />

              {/* Input with Error */}
              <Input
                label="Email"
                type="email"
                value={email}
                onChange={handleEmailChange}
                error={emailError}
                placeholder="you@example.com"
              />

              {/* Disabled Input */}
              <Input
                label="Account Type"
                value="Premium"
                disabled
                helperText="Upgrade to change account type"
              />

              {/* Input with Prefix Icon */}
              <Input
                label="Search"
                placeholder="Search for something..."
                prefixIcon={
                  <svg
                    xmlns="http://www.w3.org/2000/svg"
                    className="h-5 w-5"
                    fill="none"
                    viewBox="0 0 24 24"
                    stroke="currentColor"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
                    />
                  </svg>
                }
              />

              <Button
                variant="primary"
                onClick={handleSubmit}
                loading={loading}
                className="mt-4"
              >
                Submit Form
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* Card Component Demo */}
        <Card elevation="base" padding="lg">
          <CardHeader>
            <CardTitle>Card Component</CardTitle>
            <CardDescription>
              4 elevation variants, 4 padding variants, hover effects
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-6">
              {/* Elevation Variants */}
              <div className="space-y-3">
                <h3 className="text-sm font-semibold text-muted-foreground uppercase">
                  Elevation Variants
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                  <Card elevation="flat" padding="md">
                    <p className="text-sm font-medium">Flat</p>
                    <p className="text-xs text-muted-foreground">
                      No shadow
                    </p>
                  </Card>
                  <Card elevation="base" padding="md">
                    <p className="text-sm font-medium">Base</p>
                    <p className="text-xs text-muted-foreground">
                      Small shadow
                    </p>
                  </Card>
                  <Card elevation="md" padding="md">
                    <p className="text-sm font-medium">Medium</p>
                    <p className="text-xs text-muted-foreground">
                      Medium shadow
                    </p>
                  </Card>
                  <Card elevation="lg" padding="md">
                    <p className="text-sm font-medium">Large</p>
                    <p className="text-xs text-muted-foreground">
                      Large shadow
                    </p>
                  </Card>
                </div>
              </div>

              {/* Padding Variants */}
              <div className="space-y-3">
                <h3 className="text-sm font-semibold text-muted-foreground uppercase">
                  Padding Variants
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                  <Card elevation="base" padding="none">
                    <div className="border-2 border-dashed border-muted-foreground/30">
                      <p className="text-sm font-medium p-2">None (0px)</p>
                    </div>
                  </Card>
                  <Card elevation="base" padding="sm">
                    <div className="border-2 border-dashed border-muted-foreground/30">
                      <p className="text-sm font-medium">Small (12px)</p>
                    </div>
                  </Card>
                  <Card elevation="base" padding="md">
                    <div className="border-2 border-dashed border-muted-foreground/30">
                      <p className="text-sm font-medium">Medium (16px)</p>
                    </div>
                  </Card>
                  <Card elevation="base" padding="lg">
                    <div className="border-2 border-dashed border-muted-foreground/30">
                      <p className="text-sm font-medium">Large (24px)</p>
                    </div>
                  </Card>
                </div>
              </div>

              {/* Hoverable Cards */}
              <div className="space-y-3">
                <h3 className="text-sm font-semibold text-muted-foreground uppercase">
                  Hoverable Cards (Interactive)
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <Card elevation="base" padding="md" hoverable>
                    <div className="space-y-2">
                      <div className="h-24 bg-primary rounded flex items-center justify-center text-primary-foreground font-semibold">
                        Hover Me
                      </div>
                      <p className="text-sm font-medium">Interactive Card</p>
                      <p className="text-xs text-muted-foreground">
                        Elevation increases on hover
                      </p>
                    </div>
                  </Card>
                  <Card elevation="md" padding="md" hoverable>
                    <div className="space-y-2">
                      <div className="h-24 bg-secondary rounded flex items-center justify-center text-secondary-foreground font-semibold">
                        Hover Me
                      </div>
                      <p className="text-sm font-medium">Interactive Card</p>
                      <p className="text-xs text-muted-foreground">
                        Smooth animation on hover
                      </p>
                    </div>
                  </Card>
                  <Card elevation="lg" padding="md" hoverable>
                    <div className="space-y-2">
                      <div className="h-24 bg-accent rounded flex items-center justify-center text-accent-foreground font-semibold">
                        Hover Me
                      </div>
                      <p className="text-sm font-medium">Interactive Card</p>
                      <p className="text-xs text-muted-foreground">
                        Respects reduced motion
                      </p>
                    </div>
                  </Card>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Accessibility Note */}
        <Card elevation="md" padding="lg" className="border-l-4 border-l-primary">
          <div className="space-y-2">
            <h3 className="text-lg font-semibold flex items-center gap-2">
              <span>♿</span>
              <span>Accessibility Features</span>
            </h3>
            <ul className="text-sm text-muted-foreground space-y-1 list-disc list-inside">
              <li>All components respect prefers-reduced-motion for users with vestibular disorders</li>
              <li>Buttons have 44x44px minimum touch targets on mobile</li>
              <li>Visible focus indicators for keyboard navigation (WCAG 2.1 AA)</li>
              <li>Proper ARIA attributes (aria-invalid, aria-describedby, aria-busy)</li>
              <li>Semantic HTML with proper labels and error messages</li>
              <li>Color contrast ratios meet WCAG AA standards</li>
            </ul>
          </div>
        </Card>
      </div>
    </div>
  );
}
