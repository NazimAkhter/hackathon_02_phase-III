"use client";

import { useTheme } from "@/lib/theme";
import { motion } from "framer-motion";
import { useReducedMotion } from "@/lib/animations";

/**
 * ThemeToggle - Example Component
 *
 * Demonstrates usage of:
 * - useTheme hook for theme state
 * - useReducedMotion for accessibility
 * - Framer Motion animations
 * - Behance design system styling
 *
 * This component can be added to the header/navigation.
 */
export function ThemeToggle() {
  const { theme, effectiveTheme, setTheme } = useTheme();
  const prefersReducedMotion = useReducedMotion();

  const toggleTheme = () => {
    setTheme(effectiveTheme === "light" ? "dark" : "light");
  };

  return (
    <motion.button
      onClick={toggleTheme}
      className="
        relative inline-flex items-center gap-2 px-4 py-2
        rounded-lg transition-base
        bg-secondary hover:bg-accent
        text-foreground focus-ring
        elevation-sm hover:elevation-md
      "
      whileHover={{ scale: prefersReducedMotion ? 1 : 1.05 }}
      whileTap={{ scale: prefersReducedMotion ? 1 : 0.95 }}
      transition={{ duration: prefersReducedMotion ? 0 : 0.15 }}
      aria-label={`Switch to ${effectiveTheme === "light" ? "dark" : "light"} mode`}
    >
      {/* Icon */}
      <motion.span
        initial={false}
        animate={{ rotate: effectiveTheme === "light" ? 0 : 180 }}
        transition={{ duration: prefersReducedMotion ? 0 : 0.3 }}
        className="text-lg"
      >
        {effectiveTheme === "light" ? "☀️" : "🌙"}
      </motion.span>

      {/* Label */}
      <span className="text-sm font-semibold">
        {effectiveTheme === "light" ? "Light" : "Dark"}
      </span>

      {/* System indicator (when theme is 'system') */}
      {theme === "system" && (
        <motion.span
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          className="
            absolute -top-1 -right-1
            w-3 h-3 rounded-full
            bg-primary border-2 border-background
          "
          title="Following system preference"
        />
      )}
    </motion.button>
  );
}

/**
 * ThemeToggleCompact - Compact Version
 *
 * Icon-only toggle for tight spaces (mobile header, sidebar)
 */
export function ThemeToggleCompact() {
  const { effectiveTheme, setTheme } = useTheme();
  const prefersReducedMotion = useReducedMotion();

  const toggleTheme = () => {
    setTheme(effectiveTheme === "light" ? "dark" : "light");
  };

  return (
    <motion.button
      onClick={toggleTheme}
      className="
        inline-flex items-center justify-center
        w-10 h-10 rounded-full
        transition-base focus-ring
        bg-secondary hover:bg-accent
        text-foreground
      "
      whileHover={{ scale: prefersReducedMotion ? 1 : 1.1 }}
      whileTap={{ scale: prefersReducedMotion ? 1 : 0.9 }}
      transition={{ duration: prefersReducedMotion ? 0 : 0.15 }}
      aria-label={`Switch to ${effectiveTheme === "light" ? "dark" : "light"} mode`}
    >
      <motion.span
        initial={false}
        animate={{ rotate: effectiveTheme === "light" ? 0 : 180 }}
        transition={{ duration: prefersReducedMotion ? 0 : 0.3 }}
        className="text-xl"
      >
        {effectiveTheme === "light" ? "☀️" : "🌙"}
      </motion.span>
    </motion.button>
  );
}

/**
 * ThemeSelector - Full Theme Selector (Light/Dark/System)
 *
 * Allows user to choose between all three theme modes
 */
export function ThemeSelector() {
  const { theme, setTheme } = useTheme();
  const prefersReducedMotion = useReducedMotion();

  const options = [
    { value: "light" as const, label: "Light", icon: "☀️" },
    { value: "dark" as const, label: "Dark", icon: "🌙" },
    { value: "system" as const, label: "System", icon: "💻" },
  ];

  return (
    <div className="inline-flex gap-1 p-1 rounded-lg bg-muted elevation-sm">
      {options.map((option) => (
        <motion.button
          key={option.value}
          onClick={() => setTheme(option.value)}
          className={`
            relative px-3 py-2 rounded-md text-sm font-medium
            transition-base focus-ring
            ${
              theme === option.value
                ? "bg-primary text-primary-foreground elevation-sm"
                : "text-muted-foreground hover:text-foreground hover:bg-secondary"
            }
          `}
          whileHover={{ scale: prefersReducedMotion ? 1 : 1.05 }}
          whileTap={{ scale: prefersReducedMotion ? 1 : 0.95 }}
          transition={{ duration: prefersReducedMotion ? 0 : 0.15 }}
          aria-label={`Switch to ${option.label} mode`}
          aria-pressed={theme === option.value}
        >
          <span className="mr-1">{option.icon}</span>
          {option.label}
        </motion.button>
      ))}
    </div>
  );
}
