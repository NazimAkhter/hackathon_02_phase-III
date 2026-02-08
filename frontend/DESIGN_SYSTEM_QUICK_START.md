# Design System Quick Start Guide

**For Developers**: Quick reference for using the design system in your components.

---

## Import Structure

```tsx
// Theme System
import { useTheme } from '@/lib/theme';

// Animation System
import {
  useReducedMotion,
  fadeInUp,
  staggerContainer,
  hoverScale
} from '@/lib/animations';

// Framer Motion
import { motion } from 'framer-motion';
```

---

## Common Patterns

### 1. Theme-Aware Component

```tsx
'use client';

import { useTheme } from '@/lib/theme';

export function MyComponent() {
  const { effectiveTheme } = useTheme();

  return (
    <div className="bg-background text-foreground">
      Current theme: {effectiveTheme}
    </div>
  );
}
```

### 2. Animated Card with Reduced Motion

```tsx
'use client';

import { motion } from 'framer-motion';
import { fadeInUp, useReducedMotion } from '@/lib/animations';

export function TodoCard({ todo }) {
  const prefersReducedMotion = useReducedMotion();

  return (
    <motion.div
      variants={fadeInUp}
      initial="hidden"
      animate="visible"
      className="p-4 rounded-lg bg-card elevation-base hover:elevation-md transition-base"
      whileHover={{ scale: prefersReducedMotion ? 1 : 1.02 }}
    >
      {todo.title}
    </motion.div>
  );
}
```

### 3. List with Stagger Animation

```tsx
'use client';

import { motion } from 'framer-motion';
import { staggerContainer, fadeInUp } from '@/lib/animations';

export function TodoList({ todos }) {
  return (
    <motion.ul
      variants={staggerContainer}
      initial="hidden"
      animate="visible"
      className="space-y-2"
    >
      {todos.map((todo) => (
        <motion.li key={todo.id} variants={fadeInUp}>
          <TodoCard todo={todo} />
        </motion.li>
      ))}
    </motion.ul>
  );
}
```

### 4. Button with Hover/Tap States

```tsx
'use client';

import { motion } from 'framer-motion';
import { useReducedMotion } from '@/lib/animations';

export function PrimaryButton({ children, onClick }) {
  const prefersReducedMotion = useReducedMotion();

  return (
    <motion.button
      onClick={onClick}
      className="px-4 py-2 rounded-lg bg-primary text-primary-foreground focus-ring transition-base"
      whileHover={{ scale: prefersReducedMotion ? 1 : 1.05 }}
      whileTap={{ scale: prefersReducedMotion ? 1 : 0.95 }}
      transition={{ duration: prefersReducedMotion ? 0 : 0.15 }}
    >
      {children}
    </motion.button>
  );
}
```

### 5. Modal with Scale Animation

```tsx
'use client';

import { motion, AnimatePresence } from 'framer-motion';
import { scaleIn } from '@/lib/animations';

export function Modal({ isOpen, onClose, children }) {
  return (
    <AnimatePresence>
      {isOpen && (
        <>
          {/* Backdrop */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/50 z-40"
            onClick={onClose}
          />

          {/* Modal */}
          <motion.div
            variants={scaleIn}
            initial="hidden"
            animate="visible"
            exit="exit"
            className="fixed inset-0 flex items-center justify-center z-50 p-4"
          >
            <div className="bg-card rounded-lg elevation-xl max-w-md w-full p-6">
              {children}
            </div>
          </motion.div>
        </>
      )}
    </AnimatePresence>
  );
}
```

---

## CSS Utility Classes

### Elevation (Shadows)
```html
<div class="elevation-sm">Small shadow</div>
<div class="elevation-base">Card shadow (default)</div>
<div class="elevation-md">Medium shadow</div>
<div class="elevation-lg">Large shadow</div>
<div class="elevation-xl">Extra large shadow</div>
```

### Transitions
```html
<button class="transition-fast">150ms transition</button>
<div class="transition-base">250ms transition (default)</div>
<div class="transition-slow">400ms transition</div>
```

### Focus Ring (Accessibility)
```html
<button class="focus-ring">Accessible button</button>
<input class="focus-ring" />
```

---

## CSS Custom Properties

### Colors (Light/Dark Mode Aware)

```css
/* Backgrounds */
background-color: var(--background);
background-color: var(--card);

/* Text */
color: var(--foreground);
color: var(--muted-foreground);

/* Primary Actions */
background-color: var(--primary);
color: var(--primary-foreground);

/* Semantic Colors */
color: var(--success);
color: var(--warning);
color: var(--error);
color: var(--info);

/* Borders */
border-color: var(--border);
```

### Shadows

```css
box-shadow: var(--shadow-sm);
box-shadow: var(--shadow-base);
box-shadow: var(--shadow-lg);
box-shadow: var(--shadow-focus); /* For focus states */
```

### Transitions

```css
transition-duration: var(--transition-fast);
transition-duration: var(--transition-base);
transition-duration: var(--transition-slow);

transition-timing-function: var(--ease-out);
transition-timing-function: var(--ease-in-out);
```

### Border Radius

```css
border-radius: var(--radius-minimal); /* 4px */
border-radius: var(--radius); /* 8px - default */
border-radius: var(--radius-rounded); /* 20px */
border-radius: var(--radius-pill); /* 100px */
```

---

## Tailwind CSS Classes (Using Design Tokens)

### Colors

```html
<!-- Backgrounds -->
<div class="bg-background">Page background</div>
<div class="bg-card">Card background</div>
<div class="bg-primary">Primary button</div>
<div class="bg-secondary">Secondary surface</div>

<!-- Text -->
<p class="text-foreground">Primary text</p>
<p class="text-muted-foreground">Subtle text</p>
<p class="text-primary">Primary colored text</p>

<!-- Semantic -->
<span class="text-success">Success message</span>
<span class="text-warning">Warning message</span>
<span class="text-error">Error message</span>
```

### Border Radius

```html
<div class="rounded-lg">Standard (8px)</div>
<div class="rounded-xl">Large (12px)</div>
<div class="rounded-full">Circle/Pill</div>
```

### Spacing (Following Design System Scale)

```html
<div class="p-4">Padding 16px (base)</div>
<div class="m-2">Margin 8px</div>
<div class="gap-3">Gap 12px</div>
<div class="space-y-4">Vertical spacing 16px</div>
```

---

## Responsive Design (Mobile-First)

```tsx
<div className="
  px-4 py-2              // Mobile (320px+)
  sm:px-6 sm:py-3        // Small tablet (640px+)
  md:px-8 md:py-4        // Tablet (768px+)
  lg:px-12 lg:py-6       // Desktop (1024px+)
  xl:px-16 xl:py-8       // Large desktop (1280px+)
">
  Responsive content
</div>
```

---

## Accessibility Checklist

When creating components:

- [ ] Use semantic HTML (`<button>`, `<nav>`, `<main>`, etc.)
- [ ] Include `aria-label` for icon-only buttons
- [ ] Add `focus-ring` class to all interactive elements
- [ ] Test keyboard navigation (Tab, Enter, Escape)
- [ ] Use `useReducedMotion` for animations
- [ ] Ensure color contrast meets WCAG AA (4.5:1 for text)
- [ ] Test with screen reader (if possible)
- [ ] Verify focus indicators are visible in both themes

---

## Examples in Codebase

**Theme Toggle**: `/frontend/components/examples/ThemeToggle.tsx`

Three variants:
- `ThemeToggle` - Full button with label
- `ThemeToggleCompact` - Icon-only (for mobile)
- `ThemeSelector` - Three-option selector (Light/Dark/System)

---

## Testing Your Component

### 1. Test Both Themes
```tsx
// In browser DevTools Console:
// Switch to dark mode
document.documentElement.classList.add('dark');

// Switch to light mode
document.documentElement.classList.remove('dark');
```

### 2. Test Reduced Motion
```tsx
// In browser DevTools:
// 1. Open DevTools > Rendering tab
// 2. Check "Emulate CSS media feature prefers-reduced-motion: reduce"
// 3. Verify animations are disabled or instant
```

### 3. Test Focus States
```tsx
// 1. Tab through your component with keyboard
// 2. Verify focus ring is visible on all interactive elements
// 3. Test in both light and dark modes
```

---

## Common Issues & Solutions

### Issue: Theme not updating
**Solution**: Ensure component is wrapped in `ThemeProvider` and using `'use client'` directive.

### Issue: Animations not respecting reduced motion
**Solution**: Use `useReducedMotion` hook and conditionally disable animations.

### Issue: FOUC (Flash of Unstyled Content)
**Solution**: Verify `ThemeScript` is in `<head>` before `<body>` in layout.tsx.

### Issue: TypeScript errors with Framer Motion
**Solution**: Ensure `framer-motion` is installed and types are imported correctly.

---

## Need Help?

1. Check `/frontend/DESIGN_SYSTEM_FOUNDATION.md` for detailed documentation
2. Review example components in `/frontend/components/examples/`
3. Inspect existing components for patterns
4. Test in browser DevTools (Elements, Console, Rendering tabs)

---

**Last Updated**: 2026-02-05
**Design System Version**: 1.0.0 (Behance-based)
