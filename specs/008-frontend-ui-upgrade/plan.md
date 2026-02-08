# Implementation Plan: Frontend UI Upgrade

**Branch**: `008-frontend-ui-upgrade` | **Date**: 2026-02-04 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/008-frontend-ui-upgrade/spec.md`

## Summary

Upgrade the frontend UI with modern design elements including typography, color schemes, animations, responsive layouts, and theme switching (dark/light mode). The upgrade maintains all existing functionality while enhancing visual appeal, accessibility (WCAG 2.1 Level AA), and user experience. Implementation uses Next.js 16 App Router with Tailwind CSS 4 for styling and Framer Motion for animations. Design reference (Behance URL) will be provided before implementation begins.

**Technical Approach**: Incremental component-by-component upgrade starting with design tokens and base styles, then progressing through UI components (buttons, cards, inputs), layout components (header, navigation), and finally feature-specific components (tasks, chat, auth). Theme system uses CSS custom properties with system preference detection. Animations respect prefers-reduced-motion for accessibility.

## Technical Context

**Language/Version**: TypeScript 5.x with Next.js 16.1.3 (App Router), React 19.2.3
**Primary Dependencies**:
- Tailwind CSS 4.x (styling and responsive design)
- Framer Motion (to be added - animations and transitions)
- React Hook Form 7.71.1 (existing - form handling)
- Better Auth 1.4.15 (existing - authentication)

**Storage**: Client-side theme preference in localStorage; no new database requirements
**Testing**: Manual testing across devices/browsers, accessibility testing with axe DevTools, visual regression testing against Behance reference
**Target Platform**: Web browsers (Chrome, Firefox, Safari, Edge - latest 2 versions), responsive across mobile (320px+), tablet (768px+), desktop (1024px+)
**Project Type**: Web application (Next.js frontend + FastAPI backend - frontend changes only)
**Performance Goals**:
- 60fps animations (16.67ms frame time)
- Theme switching < 300ms
- Page load < 3 seconds on 3G
- Bundle size increase < 100KB

**Constraints**:
- No backend API changes allowed
- Must maintain all existing functionality (zero regressions)
- WCAG 2.1 Level AA contrast ratios (4.5:1 for normal text, 3:1 for large text)
- Must respect prefers-reduced-motion for accessibility

**Scale/Scope**:
- ~30 existing components to upgrade
- 7 pages (landing, signin, signup, dashboard, tasks, chat, profile)
- 2 themes (light + dark)
- 3 responsive breakpoints (mobile, tablet, desktop)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Security-First Architecture

✅ **PASS** - No authentication or authorization changes. UI upgrade maintains existing JWT validation and user data isolation. No new API endpoints or security boundaries affected.

### Stateless Chat Architecture

✅ **PASS** - Frontend changes only. Backend stateless architecture unchanged. Theme preference stored client-side (localStorage), not server-side.

### Agentic Development Workflow

✅ **PASS** - Following SDD workflow:
1. ✅ Specification created via `/sp.specify`
2. ✅ Clarifications resolved via `/sp.clarify`
3. ✅ Implementation plan generated via `/sp.plan` (this document)
4. ⏳ Tasks will be generated via `/sp.tasks`
5. ⏳ Implementation via specialized agents (ui-design-system, nextjs-ui-builder, ui-animation-enhancer)
6. ⏳ ADRs will be created for significant design decisions (font selection, component library choice, animation strategy)

### Technology Stack Constraints

✅ **PASS** - All dependencies align with approved stack:
- ✅ Next.js 16 App Router (existing)
- ✅ Tailwind CSS 4.x (existing)
- ⚠️ Framer Motion (to be added - requires approval/installation)
- ✅ Better Auth (existing - unchanged)

**New Dependency Justification**: Framer Motion chosen for animations because:
1. React-optimized with hooks API
2. Declarative animation syntax matching React patterns
3. Automatic accessibility support (respects prefers-reduced-motion)
4. Small bundle size (~40KB gzipped)
5. GPU-accelerated animations for 60fps performance
6. Wide adoption and community support

**Alternative Considered**: CSS-only animations rejected because:
- More complex to coordinate with React state changes
- Harder to implement conditional animations based on user preferences
- Less ergonomic API for complex animation sequences

## Project Structure

### Documentation (this feature)

```text
specs/008-frontend-ui-upgrade/
├── spec.md              # Feature specification (✅ completed)
├── plan.md              # This file - Implementation plan (✅ in progress)
├── research.md          # Phase 0: Design system research (⏳ to be created)
├── design-tokens.md     # Phase 1: Color palette, typography, spacing (⏳ to be created)
├── component-inventory.md  # Phase 1: Component audit and upgrade priority (⏳ to be created)
├── contracts/           # Phase 1: Component API contracts
│   ├── button.contract.md
│   ├── card.contract.md
│   ├── input.contract.md
│   ├── modal.contract.md
│   └── theme-toggle.contract.md
└── tasks.md             # Phase 2: Ordered implementation tasks (⏳ via /sp.tasks)
```

### Source Code (repository root)

```text
# Web application structure (frontend + backend)
backend/                 # ⚠️ NOT MODIFIED - Backend remains unchanged
├── src/
│   ├── api/            # Existing API endpoints (unchanged)
│   ├── models/         # Database models (unchanged)
│   └── auth/           # Authentication logic (unchanged)
└── tests/              # Backend tests (unchanged)

frontend/               # 🎯 PRIMARY FOCUS - All changes here
├── app/                # Next.js App Router pages
│   ├── layout.tsx      # 🔄 Root layout - Add theme provider
│   ├── page.tsx        # 🔄 Landing page - Upgrade styling
│   ├── (auth)/         # Authentication pages
│   │   ├── signin/page.tsx    # 🔄 Upgrade sign-in UI
│   │   └── signup/page.tsx    # 🔄 Upgrade sign-up UI
│   ├── dashboard/      # Dashboard section
│   │   ├── layout.tsx  # 🔄 Dashboard layout - Update navigation
│   │   └── page.tsx    # 🔄 Dashboard home - Upgrade cards/stats
│   ├── chat/           # Chat interface
│   │   └── page.tsx    # 🔄 Upgrade chat UI
│   └── globals.css     # 🔄 Global styles - Expand design tokens
│
├── components/         # React components (PRIMARY WORK AREA)
│   ├── ui/             # 🔄 Base UI components (buttons, inputs, cards)
│   │   ├── Button.tsx           # 🔄 Upgrade with variants + animations
│   │   ├── Input.tsx            # 🔄 Upgrade with focus states
│   │   ├── card.tsx             # 🔄 Upgrade with shadows + hover states
│   │   ├── modal.tsx            # ➕ NEW - Modal component
│   │   ├── theme-toggle.tsx    # ➕ NEW - Theme switcher component
│   │   └── ErrorMessage.tsx    # 🔄 Upgrade error styling
│   │
│   ├── layout/         # 🔄 Layout components
│   │   ├── Header.tsx           # 🔄 Upgrade navigation + theme toggle
│   │   ├── EmptyState.tsx      # 🔄 Upgrade empty state styling
│   │   └── ErrorBoundary.tsx   # 🔄 Upgrade error UI
│   │
│   ├── tasks/          # 🔄 Task management components
│   │   ├── TaskList.tsx         # 🔄 Add list animations
│   │   ├── TaskItem.tsx         # 🔄 Upgrade card styling + hover
│   │   ├── TaskCreateForm.tsx  # 🔄 Upgrade form styling
│   │   ├── TaskEditForm.tsx    # 🔄 Upgrade modal + form
│   │   └── TaskDeleteConfirm.tsx # 🔄 Upgrade confirmation modal
│   │
│   ├── chat/           # 🔄 Chat components
│   │   └── ChatInterface.tsx   # 🔄 Upgrade message bubbles + input
│   │
│   └── auth/           # 🔄 Authentication components
│       ├── SigninForm.tsx      # 🔄 Upgrade form styling
│       ├── SignupForm.tsx      # 🔄 Upgrade form styling
│       └── AuthErrorDisplay.tsx # 🔄 Upgrade error display
│
├── lib/                # ⚠️ Utilities (minimal changes)
│   ├── theme/          # ➕ NEW - Theme utilities
│   │   ├── ThemeProvider.tsx   # ➕ NEW - Theme context
│   │   └── use-theme.ts        # ➕ NEW - Theme hook
│   └── animations/     # ➕ NEW - Animation utilities
│       ├── variants.ts         # ➕ NEW - Framer Motion variants
│       └── use-reduced-motion.ts # ➕ NEW - Accessibility hook
│
├── public/             # ⚠️ Static assets (minimal changes)
│   └── fonts/          # ➕ NEW - Custom fonts (if needed)
│
├── package.json        # 🔄 Add framer-motion dependency
└── tsconfig.json       # ⚠️ No changes expected
```

**Legend**:
- 🔄 = Modify existing file
- ➕ = Create new file
- ⚠️ = Review only, no changes expected

**Structure Decision**: Web application structure selected because project has separate frontend (Next.js) and backend (FastAPI) directories. This feature modifies frontend only, maintaining clear separation of concerns. Backend remains completely unchanged per constitution requirements.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| N/A | No constitution violations | All requirements align with existing architecture |

## Phase 0: Research & Discovery

**Goal**: Study Behance reference design and audit existing component structure to establish design system foundation.

### Research Tasks

#### R1: Behance Reference Analysis
**Input**: Behance design URL (to be provided by stakeholder)
**Output**: `specs/008-frontend-ui-upgrade/research.md`

**Analysis Points**:
1. **Typography System**
   - Primary font family and weights
   - Font size scale (heading levels, body text, captions)
   - Line height ratios
   - Letter spacing values

2. **Color Palette**
   - Primary brand color + shades
   - Secondary accent colors
   - Neutral grays (light to dark)
   - Semantic colors (success, warning, error, info)
   - Light mode palette (backgrounds, text, borders)
   - Dark mode palette (backgrounds, text, borders)
   - Contrast ratio verification against WCAG 2.1 Level AA

3. **Spacing System**
   - Base unit (typically 4px or 8px)
   - Spacing scale (xs, sm, md, lg, xl, 2xl, etc.)
   - Component-specific padding/margin patterns
   - Container max-widths

4. **Component Patterns**
   - Button styles (primary, secondary, ghost, outline)
   - Button sizes (sm, md, lg)
   - Card styles (elevation, borders, shadows)
   - Input field styles (default, focus, error, disabled)
   - Modal/dialog patterns (backdrop, animations)

5. **Animation Patterns**
   - Transition durations (fast: 150ms, normal: 250ms, slow: 400ms)
   - Easing functions (ease-in-out, spring, etc.)
   - Hover state transitions
   - Modal enter/exit animations
   - List item animations (fade-in, slide-in)

6. **Responsive Behavior**
   - Mobile layout patterns (320px-767px)
   - Tablet layout patterns (768px-1023px)
   - Desktop layout patterns (1024px+)
   - Navigation adaptations per breakpoint

**Deliverable**: Research document with screenshots, color swatches, typography specimens, and extracted design tokens.

#### R2: Component Inventory Audit
**Input**: Existing frontend codebase (`frontend/components/**/*.tsx`)
**Output**: `specs/008-frontend-ui-upgrade/component-inventory.md`

**Audit Process**:
1. List all existing components (categorized by type)
2. Identify current styling approach (inline, CSS modules, Tailwind)
3. Note components with existing animations/transitions
4. Flag components with accessibility concerns
5. Prioritize upgrade order based on:
   - User-facing visibility (high-traffic pages first)
   - Component reusability (base components before feature components)
   - Dependency chains (primitives before composites)

**Component Categories**:
- **Primitives** (Button, Input, Card, Badge, Spinner)
- **Layout** (Header, Footer, Sidebar, Container)
- **Forms** (Form wrappers, field groups, validation displays)
- **Data Display** (Tables, lists, empty states, error states)
- **Feedback** (Toasts, modals, tooltips, loading states)
- **Navigation** (Nav bars, breadcrumbs, pagination)
- **Feature-Specific** (TaskItem, ChatMessage, AuthForm)

**Prioritization Criteria**:
1. **P0 (Critical)**: Primitives used across all pages (Button, Input, Card)
2. **P1 (High)**: Layout components visible on every page (Header, navigation)
3. **P2 (Medium)**: Feature components on high-traffic pages (TaskList, TaskItem)
4. **P3 (Low)**: Edge case components or low-traffic pages

**Deliverable**: Prioritized component list with upgrade complexity estimates.

#### R3: Theme System Design
**Input**: Research findings from R1, existing globals.css
**Output**: `specs/008-frontend-ui-upgrade/design-tokens.md`

**Design Token Categories**:
1. **Colors**
   ```css
   /* Light mode */
   --color-primary-50 to --color-primary-900
   --color-gray-50 to --color-gray-900
   --color-success-*
   --color-warning-*
   --color-error-*

   /* Dark mode overrides */
   .dark --color-primary-50 to --color-primary-900 (inverted)
   ```

2. **Typography**
   ```css
   --font-sans: Inter, system-ui, sans-serif;
   --font-mono: 'JetBrains Mono', monospace;

   --text-xs: 0.75rem / 1rem;
   --text-sm: 0.875rem / 1.25rem;
   --text-base: 1rem / 1.5rem;
   --text-lg: 1.125rem / 1.75rem;
   --text-xl: 1.25rem / 1.75rem;
   --text-2xl: 1.5rem / 2rem;
   --text-3xl: 1.875rem / 2.25rem;
   --text-4xl: 2.25rem / 2.5rem;
   ```

3. **Spacing**
   ```css
   --spacing-1: 0.25rem;  /* 4px */
   --spacing-2: 0.5rem;   /* 8px */
   --spacing-3: 0.75rem;  /* 12px */
   --spacing-4: 1rem;     /* 16px */
   --spacing-5: 1.25rem;  /* 20px */
   --spacing-6: 1.5rem;   /* 24px */
   --spacing-8: 2rem;     /* 32px */
   --spacing-10: 2.5rem;  /* 40px */
   --spacing-12: 3rem;    /* 48px */
   --spacing-16: 4rem;    /* 64px */
   ```

4. **Elevation (Shadows)**
   ```css
   --shadow-sm: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
   --shadow-base: 0 1px 3px 0 rgba(0, 0, 0, 0.1);
   --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
   --shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
   --shadow-xl: 0 20px 25px -5px rgba(0, 0, 0, 0.1);
   ```

5. **Border Radius**
   ```css
   --radius-sm: 0.25rem;  /* 4px */
   --radius-base: 0.5rem; /* 8px */
   --radius-md: 0.625rem; /* 10px */
   --radius-lg: 0.75rem;  /* 12px */
   --radius-xl: 1rem;     /* 16px */
   --radius-full: 9999px; /* Pills */
   ```

6. **Transitions**
   ```css
   --transition-fast: 150ms cubic-bezier(0.4, 0, 0.2, 1);
   --transition-base: 250ms cubic-bezier(0.4, 0, 0.2, 1);
   --transition-slow: 400ms cubic-bezier(0.4, 0, 0.2, 1);
   ```

**Theme Detection Strategy**:
```typescript
// 1. Check localStorage for explicit user preference
const stored = localStorage.getItem('theme');
if (stored === 'light' || stored === 'dark') {
  return stored;
}

// 2. Fall back to system preference
const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
return prefersDark ? 'dark' : 'light';
```

**Deliverable**: Complete design token specification with CSS custom properties, Tailwind config extensions, and theme detection logic.

### Research Success Criteria

- [ ] Behance reference analyzed with extracted design tokens
- [ ] All existing components inventoried and prioritized
- [ ] Design token system defined and documented
- [ ] Theme detection strategy defined
- [ ] No ambiguities remaining for Phase 1 implementation

**Estimated Duration**: 4-6 hours (research + documentation)

## Phase 1: Design System Foundation

**Goal**: Implement design tokens, theme system, and upgrade primitive components (Button, Input, Card).

### Implementation Strategy

#### Step 1.1: Install Dependencies

**File**: `frontend/package.json`

```bash
npm install framer-motion
npm install --save-dev @axe-core/react  # Accessibility testing
```

**Validation**:
- [ ] `framer-motion` listed in dependencies
- [ ] No breaking changes to existing dependencies
- [ ] `npm run dev` starts successfully

#### Step 1.2: Implement Theme System

**New Files**:
1. `frontend/lib/theme/ThemeProvider.tsx`
2. `frontend/lib/theme/use-theme.ts`
3. `frontend/lib/animations/use-reduced-motion.ts`

**ThemeProvider.tsx** (excerpt):
```typescript
'use client';

import { createContext, useContext, useEffect, useState } from 'react';

type Theme = 'light' | 'dark';

const ThemeContext = createContext<{
  theme: Theme;
  setTheme: (theme: Theme) => void;
}>({ theme: 'light', setTheme: () => {} });

export function ThemeProvider({ children }: { children: React.ReactNode }) {
  const [theme, setTheme] = useState<Theme>('light');

  useEffect(() => {
    // 1. Check localStorage
    const stored = localStorage.getItem('theme');
    if (stored === 'light' || stored === 'dark') {
      setTheme(stored);
      document.documentElement.classList.toggle('dark', stored === 'dark');
      return;
    }

    // 2. Check system preference
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    const systemTheme = prefersDark ? 'dark' : 'light';
    setTheme(systemTheme);
    document.documentElement.classList.toggle('dark', prefersDark);
  }, []);

  const updateTheme = (newTheme: Theme) => {
    setTheme(newTheme);
    localStorage.setItem('theme', newTheme);
    document.documentElement.classList.toggle('dark', newTheme === 'dark');
  };

  return (
    <ThemeContext.Provider value={{ theme, setTheme: updateTheme }}>
      {children}
    </ThemeContext.Provider>
  );
}

export const useTheme = () => useContext(ThemeContext);
```

**Modified Files**:
- `frontend/app/layout.tsx` - Wrap children with `<ThemeProvider>`

**Validation**:
- [ ] Theme toggles between light and dark
- [ ] Theme preference persists across page reloads
- [ ] System preference detected on first visit
- [ ] No flash of unstyled content (FOUC)

#### Step 1.3: Expand Design Tokens in globals.css

**File**: `frontend/app/globals.css`

**Changes**:
1. Extract colors from Behance reference
2. Add semantic color tokens (success, warning, error, info)
3. Expand typography scale
4. Add transition timing tokens
5. Add elevation (shadow) tokens

**Example Addition**:
```css
:root {
  /* Extended color palette */
  --color-success: oklch(0.7 0.15 145);
  --color-success-foreground: oklch(0.98 0 0);
  --color-warning: oklch(0.75 0.15 85);
  --color-warning-foreground: oklch(0.2 0 0);
  --color-error: oklch(0.577 0.245 27.325);
  --color-error-foreground: oklch(0.98 0 0);
  --color-info: oklch(0.6 0.15 240);
  --color-info-foreground: oklch(0.98 0 0);

  /* Animation tokens */
  --transition-fast: 150ms cubic-bezier(0.4, 0, 0.2, 1);
  --transition-base: 250ms cubic-bezier(0.4, 0, 0.2, 1);
  --transition-slow: 400ms cubic-bezier(0.4, 0, 0.2, 1);

  /* Elevation */
  --shadow-sm: 0 1px 2px 0 rgb(0 0 0 / 0.05);
  --shadow-base: 0 1px 3px 0 rgb(0 0 0 / 0.1);
  --shadow-md: 0 4px 6px -1px rgb(0 0 0 / 0.1);
  --shadow-lg: 0 10px 15px -3px rgb(0 0 0 / 0.1);
  --shadow-xl: 0 20px 25px -5px rgb(0 0 0 / 0.1);
}

.dark {
  /* Dark mode overrides for new tokens */
  --color-success: oklch(0.65 0.12 145);
  --color-warning: oklch(0.7 0.12 85);
  /* ... */
}
```

**Validation**:
- [ ] All color tokens meet WCAG 2.1 Level AA contrast requirements
- [ ] Tokens accessible via Tailwind (e.g., `bg-success`, `text-error`)
- [ ] No visual regressions in existing components

#### Step 1.4: Upgrade Primitive Components

**Priority Order**: Button → Input → Card

##### Button Component

**File**: `frontend/components/ui/Button.tsx`

**Changes**:
1. Add variant support (primary, secondary, outline, ghost, destructive)
2. Add size support (sm, md, lg)
3. Add loading state with spinner
4. Add disabled state styling
5. Add hover/active/focus animations
6. Add keyboard focus indicators

**Component API**:
```typescript
interface ButtonProps {
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost' | 'destructive';
  size?: 'sm' | 'md' | 'lg';
  loading?: boolean;
  disabled?: boolean;
  children: React.ReactNode;
  onClick?: () => void;
  type?: 'button' | 'submit' | 'reset';
}
```

**Animation Strategy**:
```typescript
import { motion } from 'framer-motion';

const buttonVariants = {
  hover: { scale: 1.02 },
  tap: { scale: 0.98 },
};

// Disable animations if user prefers reduced motion
const shouldReduceMotion = useReducedMotion();
const animations = shouldReduceMotion ? {} : buttonVariants;
```

**Validation**:
- [ ] All 5 variants render correctly
- [ ] All 3 sizes work properly
- [ ] Loading state shows spinner and disables interaction
- [ ] Hover animations smooth (60fps)
- [ ] Focus indicators visible for keyboard navigation
- [ ] Animations disabled when prefers-reduced-motion is true

##### Input Component

**File**: `frontend/components/ui/Input.tsx`

**Changes**:
1. Add focus state styling with border animation
2. Add error state with error message support
3. Add disabled state styling
4. Add label and helper text support
5. Add icon support (prefix/suffix)
6. Improve accessibility (aria-label, aria-describedby)

**Component API**:
```typescript
interface InputProps {
  label?: string;
  error?: string;
  helperText?: string;
  disabled?: boolean;
  prefixIcon?: React.ReactNode;
  suffixIcon?: React.ReactNode;
  // ... standard input props
}
```

**Validation**:
- [ ] Focus state has smooth border color transition
- [ ] Error state displays error message below input
- [ ] Disabled state is visually distinct
- [ ] Icons align properly with text
- [ ] Screen reader announces labels and errors

##### Card Component

**File**: `frontend/components/ui/card.tsx`

**Changes**:
1. Add elevation variants (flat, base, md, lg)
2. Add hover state with elevation increase
3. Add padding variants (none, sm, md, lg)
4. Add border radius from design tokens
5. Add background color adapts to theme

**Component API**:
```typescript
interface CardProps {
  elevation?: 'flat' | 'base' | 'md' | 'lg';
  padding?: 'none' | 'sm' | 'md' | 'lg';
  hoverable?: boolean;
  children: React.ReactNode;
  className?: string;
}
```

**Validation**:
- [ ] Elevation shadows render correctly in both themes
- [ ] Hover elevation increase is smooth
- [ ] Card backgrounds adapt to theme (light/dark)
- [ ] Padding variants work as expected

#### Step 1.5: Create Theme Toggle Component

**New File**: `frontend/components/ui/theme-toggle.tsx`

**Features**:
- Icon switches between sun (light) and moon (dark)
- Smooth rotation animation on toggle
- Accessible button with aria-label
- Keyboard accessible (Space/Enter)

**Integration Point**: `frontend/components/layout/Header.tsx`

**Validation**:
- [ ] Toggle switches theme immediately
- [ ] Icon rotates smoothly on toggle
- [ ] Accessible to screen readers
- [ ] Works with keyboard navigation

### Phase 1 Success Criteria

- [ ] Theme system functional (light/dark switching with persistence)
- [ ] Design tokens implemented in globals.css
- [ ] Button component upgraded with variants and animations
- [ ] Input component upgraded with error states and accessibility
- [ ] Card component upgraded with elevations and theme support
- [ ] Theme toggle component created and integrated in header
- [ ] All primitive components pass accessibility audit (axe DevTools)
- [ ] No visual regressions in existing pages

**Estimated Duration**: 8-12 hours (implementation + testing)

## Phase 2: Layout & Navigation Components

**Goal**: Upgrade layout components (Header, EmptyState, ErrorBoundary) and implement responsive navigation patterns.

### Implementation Tasks

#### Step 2.1: Upgrade Header Component

**File**: `frontend/components/layout/Header.tsx`

**Changes**:
1. Integrate theme toggle button
2. Upgrade navigation link styling
3. Add mobile responsive menu (hamburger → drawer)
4. Add smooth transitions for menu open/close
5. Add user menu dropdown with animations
6. Improve spacing and alignment

**Responsive Behavior**:
- **Desktop (≥1024px)**: Horizontal nav with all links visible
- **Tablet (768-1023px)**: Condensed nav with some links in dropdown
- **Mobile (≤767px)**: Hamburger menu with slide-out drawer

**Animation Details**:
```typescript
const drawerVariants = {
  closed: { x: '-100%' },
  open: { x: 0 },
};

const backdropVariants = {
  closed: { opacity: 0 },
  open: { opacity: 1 },
};
```

**Validation**:
- [ ] Theme toggle accessible and functional
- [ ] Navigation links hover states work
- [ ] Mobile menu animates smoothly
- [ ] Menu closes on route change
- [ ] Focus trap works in mobile menu
- [ ] Accessible to screen readers

#### Step 2.2: Upgrade EmptyState Component

**File**: `frontend/components/layout/EmptyState.tsx`

**Changes**:
1. Add illustration/icon support
2. Upgrade typography (heading + description)
3. Add call-to-action button
4. Add fade-in animation on mount
5. Improve spacing and centering

**Validation**:
- [ ] Fades in smoothly on mount
- [ ] Centered properly in container
- [ ] CTA button uses upgraded Button component
- [ ] Works in both light and dark themes

#### Step 2.3: Upgrade ErrorBoundary Component

**File**: `frontend/components/layout/ErrorBoundary.tsx`

**Changes**:
1. Upgrade error message styling
2. Add error icon with animation
3. Add retry button with loading state
4. Improve error details display (collapsible for devs)
5. Add dark mode support

**Validation**:
- [ ] Error displays clearly in both themes
- [ ] Retry button functional
- [ ] Error details collapsible
- [ ] Accessible error announcements

### Phase 2 Success Criteria

- [ ] Header upgraded with theme toggle and responsive nav
- [ ] Mobile navigation drawer functional with animations
- [ ] EmptyState component upgraded with animations
- [ ] ErrorBoundary upgraded with better error display
- [ ] All layout components responsive across breakpoints
- [ ] Navigation accessible with keyboard and screen readers

**Estimated Duration**: 6-8 hours

## Phase 3: Feature Components (Tasks)

**Goal**: Upgrade task management components with animations and improved styling.

### Implementation Tasks

#### Step 3.1: Upgrade TaskList Component

**File**: `frontend/components/tasks/TaskList.tsx`

**Changes**:
1. Add stagger animation for list items on mount
2. Add layout animation for add/remove transitions
3. Improve empty state integration
4. Add loading skeleton animations
5. Improve spacing and grid/list layout

**Animation Strategy**:
```typescript
import { motion, AnimatePresence } from 'framer-motion';

const listVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.05, // 50ms delay between items
    },
  },
};

const itemVariants = {
  hidden: { opacity: 0, y: -10 },
  visible: { opacity: 1, y: 0 },
  exit: { opacity: 0, x: -100 },
};
```

**Validation**:
- [ ] Items stagger in on mount
- [ ] New items animate in smoothly
- [ ] Deleted items animate out
- [ ] Loading skeletons pulse smoothly
- [ ] Layout shifts are smooth (no jank)

#### Step 3.2: Upgrade TaskItem Component

**File**: `frontend/components/tasks/TaskItem.tsx`

**Changes**:
1. Upgrade to use Card component (elevation on hover)
2. Add checkbox animation (checkmark draw-in)
3. Add completion state animation (strikethrough)
4. Improve action button styling (edit, delete)
5. Add hover state for entire card

**Animation Details**:
```typescript
const checkboxVariants = {
  checked: {
    pathLength: 1,
    transition: { duration: 0.2 },
  },
  unchecked: {
    pathLength: 0,
  },
};

const completedVariants = {
  completed: {
    opacity: 0.6,
    textDecoration: 'line-through',
  },
  active: {
    opacity: 1,
    textDecoration: 'none',
  },
};
```

**Validation**:
- [ ] Card elevation increases on hover
- [ ] Checkbox checkmark animates smoothly
- [ ] Completion state transitions smoothly
- [ ] Action buttons visible and accessible
- [ ] Responsive layout on mobile

#### Step 3.3: Upgrade Task Forms (Create & Edit)

**Files**:
- `frontend/components/tasks/TaskCreateForm.tsx`
- `frontend/components/tasks/TaskEditForm.tsx`

**Changes**:
1. Use upgraded Input components
2. Use upgraded Button components
3. Add form validation visual feedback
4. Add loading states during submit
5. Improve error message display
6. Add field-level animations (shake on error)

**Validation**:
- [ ] Form inputs use new Input component
- [ ] Buttons use new Button component with loading state
- [ ] Validation errors display clearly
- [ ] Error animations work (shake on invalid)
- [ ] Accessible form labels and error messages

#### Step 3.4: Upgrade Task Delete Confirmation

**File**: `frontend/components/tasks/TaskDeleteConfirm.tsx`

**Changes**:
1. Convert to modal with backdrop
2. Add modal enter/exit animations
3. Upgrade button styling (danger variant)
4. Add focus trap
5. Add keyboard handling (Escape to cancel)

**Modal Animation**:
```typescript
const modalVariants = {
  hidden: { opacity: 0, scale: 0.95 },
  visible: { opacity: 1, scale: 1 },
  exit: { opacity: 0, scale: 0.95 },
};

const backdropVariants = {
  hidden: { opacity: 0 },
  visible: { opacity: 1 },
  exit: { opacity: 0 },
};
```

**Validation**:
- [ ] Modal animates in/out smoothly
- [ ] Backdrop prevents interaction with background
- [ ] Focus trapped inside modal
- [ ] Escape key closes modal
- [ ] Accessible to screen readers

### Phase 3 Success Criteria

- [ ] TaskList items animate in with stagger effect
- [ ] TaskItem hover states and animations functional
- [ ] Task forms upgraded with new Input/Button components
- [ ] Delete confirmation modal animated and accessible
- [ ] All task components responsive across breakpoints
- [ ] No performance degradation with animations

**Estimated Duration**: 8-10 hours

## Phase 4: Auth & Chat Components

**Goal**: Upgrade authentication forms and chat interface.

### Implementation Tasks

#### Step 4.1: Upgrade Auth Forms

**Files**:
- `frontend/components/auth/SigninForm.tsx`
- `frontend/components/auth/SignupForm.tsx`
- `frontend/components/auth/AuthErrorDisplay.tsx`

**Changes**:
1. Use upgraded Input components
2. Use upgraded Button components with loading states
3. Improve error display with icons
4. Add form field animations
5. Improve accessibility (labels, error announcements)

**Validation**:
- [ ] Forms use new component variants
- [ ] Loading states work during submit
- [ ] Errors display clearly with animations
- [ ] Accessible to screen readers
- [ ] Responsive on mobile

#### Step 4.2: Upgrade Chat Interface

**File**: `frontend/components/chat/ChatInterface.tsx`

**Changes**:
1. Upgrade message bubble styling
2. Add message appear animations (stagger)
3. Upgrade input field and send button
4. Add typing indicator animation
5. Improve scrolling behavior
6. Add loading skeleton for messages

**Message Animation**:
```typescript
const messageVariants = {
  hidden: { opacity: 0, y: 20 },
  visible: { opacity: 1, y: 0 },
};
```

**Validation**:
- [ ] Messages animate in smoothly
- [ ] Message bubbles styled for sender/receiver
- [ ] Input and button upgraded
- [ ] Typing indicator animates
- [ ] Auto-scroll works properly
- [ ] Responsive on mobile

### Phase 4 Success Criteria

- [ ] Auth forms upgraded with new components
- [ ] Chat interface upgraded with message animations
- [ ] All forms accessible and responsive
- [ ] No regressions in authentication flow
- [ ] Chat messages load smoothly

**Estimated Duration**: 6-8 hours

## Phase 5: Pages & Final Polish

**Goal**: Upgrade page-level layouts and add final polish touches.

### Implementation Tasks

#### Step 5.1: Upgrade Landing Page

**File**: `frontend/app/page.tsx`

**Changes**:
1. Upgrade hero section styling
2. Add feature cards with hover animations
3. Upgrade call-to-action buttons
4. Add scroll animations (fade-in on scroll)
5. Improve responsive layout

**Validation**:
- [ ] Hero section visually appealing
- [ ] Feature cards animate on hover
- [ ] CTAs use upgraded Button component
- [ ] Responsive across breakpoints

#### Step 5.2: Upgrade Dashboard Page

**File**: `frontend/app/dashboard/page.tsx`

**Changes**:
1. Upgrade stat cards with hover states
2. Improve grid layout
3. Add loading states
4. Integrate upgraded TaskList
5. Improve responsive layout

**Validation**:
- [ ] Stat cards hover smoothly
- [ ] Layout adapts to screen size
- [ ] Loading states visible
- [ ] TaskList integrated properly

#### Step 5.3: Final Accessibility Audit

**Tools**:
- axe DevTools
- Lighthouse
- Keyboard navigation testing
- Screen reader testing (NVDA/VoiceOver)

**Checks**:
- [ ] All interactive elements keyboard accessible
- [ ] Focus indicators visible on all focusable elements
- [ ] Color contrast meets WCAG 2.1 Level AA (4.5:1 for normal text)
- [ ] Screen readers announce content correctly
- [ ] No accessibility regressions introduced
- [ ] Animations respect prefers-reduced-motion

#### Step 5.4: Performance Validation

**Checks**:
- [ ] Bundle size increase < 100KB (Framer Motion ~40KB)
- [ ] Lighthouse performance score ≥ 90
- [ ] Animations run at 60fps (use Chrome DevTools Performance tab)
- [ ] Theme switching < 300ms
- [ ] Page load time < 3s on 3G (Lighthouse throttling)
- [ ] No memory leaks from animations

#### Step 5.5: Visual Regression Testing

**Process**:
1. Take screenshots of all pages in light mode
2. Take screenshots of all pages in dark mode
3. Compare against Behance reference design
4. Verify color palette matches
5. Verify typography matches
6. Verify spacing matches
7. Document any intentional deviations

**Deliverable**: Visual comparison report with annotated screenshots

### Phase 5 Success Criteria

- [ ] Landing page upgraded and responsive
- [ ] Dashboard page upgraded and responsive
- [ ] Accessibility audit passed (no critical issues)
- [ ] Performance metrics meet targets
- [ ] Visual comparison confirms design match
- [ ] All user stories from spec testable and passing

**Estimated Duration**: 6-8 hours

## Testing Strategy

### Manual Testing Checklist

#### Theme Switching
- [ ] Toggle theme from Header component
- [ ] Theme persists after page reload
- [ ] Theme defaults to system preference on first visit
- [ ] All components update smoothly (no flash)
- [ ] Theme change completes within 300ms

#### Responsive Design
- [ ] Test at 320px (mobile minimum)
- [ ] Test at 375px (iPhone SE)
- [ ] Test at 768px (tablet portrait)
- [ ] Test at 1024px (desktop minimum)
- [ ] Test at 1920px (desktop large)
- [ ] Test navigation at each breakpoint
- [ ] Test forms at each breakpoint
- [ ] Test task list at each breakpoint

#### Animations
- [ ] Button hover animations smooth
- [ ] Task list animations smooth
- [ ] Modal enter/exit animations smooth
- [ ] Message animations smooth
- [ ] No janking or stutter
- [ ] Animations disabled with prefers-reduced-motion

#### Accessibility
- [ ] Tab through all interactive elements
- [ ] Focus indicators visible
- [ ] Screen reader announces content
- [ ] Color contrast meets WCAG 2.1 AA
- [ ] Forms have proper labels
- [ ] Error messages announced
- [ ] Modals trap focus

#### Cross-Browser
- [ ] Chrome (latest)
- [ ] Firefox (latest)
- [ ] Safari (latest)
- [ ] Edge (latest)

### Automated Testing

**Accessibility**:
```bash
# Install axe-core for automated accessibility testing
npm install --save-dev @axe-core/react

# Run in development mode to get console warnings
npm run dev
```

**Performance**:
```bash
# Lighthouse CI for performance metrics
npm install --save-dev @lhci/cli
npx lhci autorun
```

**Visual Regression** (optional):
```bash
# Percy or Chromatic for visual regression testing
npm install --save-dev @percy/cli
npx percy snapshot ./screenshots
```

## Architectural Decisions Requiring ADRs

The following decisions should be documented with `/sp.adr`:

### ADR-001: Font Selection
**Decision**: Choose between Behance reference font vs system fonts
**Context**: Typography is critical for readability and brand identity
**Options**:
- A) Use exact font from Behance (may require paid license)
- B) Use similar Google Font alternative (free, good performance)
- C) Use system font stack (best performance, no licensing)

**Considerations**:
- Licensing costs and restrictions
- Performance impact (font loading time)
- Visual fidelity to reference design
- Fallback behavior

**Recommendation**: Option B - Google Font alternative (balance of design fidelity and performance)

### ADR-002: Animation Library Choice
**Decision**: Framer Motion vs CSS-only vs alternative library
**Context**: Need smooth animations with accessibility support
**Options**:
- A) Framer Motion (~40KB gzipped, React hooks, accessibility built-in)
- B) CSS-only animations (no bundle size, limited React integration)
- C) React Spring (~20KB gzipped, physics-based animations)

**Tradeoffs**:
- Bundle size impact vs developer experience
- Animation capabilities vs performance
- Accessibility support out-of-box

**Recommendation**: Option A - Framer Motion (best DX, accessibility, React integration)

### ADR-003: Component Library Foundation
**Decision**: Build on existing components vs adopt component library
**Context**: Need consistent component APIs and styling
**Options**:
- A) Extend existing components (minimal dependencies, custom)
- B) Adopt shadcn/ui (unstyled primitives, copy-paste approach)
- C) Adopt Radix UI directly (headless components, full dependency)

**Tradeoffs**:
- Development time vs consistency
- Dependency management vs flexibility
- Learning curve vs best practices

**Recommendation**: Option A - Extend existing (already have base components, avoid large refactor)

### ADR-004: Theming Implementation Strategy
**Decision**: CSS custom properties vs Tailwind dark mode vs styled-components
**Context**: Need performant theme switching with persistence
**Options**:
- A) CSS custom properties + Tailwind dark: variant (current approach)
- B) Tailwind dark mode only (no custom properties)
- C) CSS-in-JS with styled-components (runtime styling)

**Tradeoffs**:
- Performance vs flexibility
- Build-time vs runtime theme switching
- Bundle size impact

**Recommendation**: Option A - CSS custom properties (current approach works, performant)

## Risk Mitigation

### Risk 1: Performance Degradation from Animations
**Likelihood**: Medium
**Impact**: High
**Mitigation**:
- Use GPU-accelerated properties (transform, opacity)
- Implement prefers-reduced-motion detection
- Monitor with Chrome DevTools Performance tab
- Set performance budget (60fps threshold)
- Lazy load Framer Motion where possible

### Risk 2: WCAG Contrast Violations
**Likelihood**: Medium
**Impact**: High (blocks deployment)
**Mitigation**:
- Validate colors with contrast checker during design phase
- Use automated tools (axe DevTools, Lighthouse)
- Test with actual color blindness simulators
- Document contrast ratios in design-tokens.md

### Risk 3: Theme Switching FOUC (Flash of Unstyled Content)
**Likelihood**: Low
**Impact**: Medium (poor UX)
**Mitigation**:
- Implement blocking script in `<head>` to set theme before render
- Use Next.js middleware to detect theme server-side
- Cache theme preference in cookie for SSR
- Test with slow 3G throttling

### Risk 4: Mobile Navigation Accessibility Issues
**Likelihood**: Medium
**Impact**: Medium
**Mitigation**:
- Implement proper focus trap in mobile menu
- Test with screen readers (NVDA, VoiceOver)
- Use semantic HTML (nav, button, aria-labels)
- Ensure keyboard navigation works

### Risk 5: Scope Creep (Additional Design Requests)
**Likelihood**: High
**Impact**: Medium
**Mitigation**:
- Reference spec.md for out-of-scope items
- Document all design decisions in ADRs
- Get stakeholder approval before expanding scope
- Defer non-critical improvements to future iterations

## Implementation Phases Summary

| Phase | Focus | Duration | Deliverables |
|-------|-------|----------|--------------|
| **Phase 0** | Research & Discovery | 4-6 hours | research.md, component-inventory.md, design-tokens.md |
| **Phase 1** | Design System Foundation | 8-12 hours | Theme system, upgraded primitives (Button, Input, Card) |
| **Phase 2** | Layout & Navigation | 6-8 hours | Header, EmptyState, ErrorBoundary, responsive nav |
| **Phase 3** | Feature Components (Tasks) | 8-10 hours | TaskList, TaskItem, Task forms, Delete modal |
| **Phase 4** | Auth & Chat | 6-8 hours | Auth forms, Chat interface |
| **Phase 5** | Pages & Final Polish | 6-8 hours | Landing page, Dashboard, accessibility audit, performance validation |

**Total Estimated Duration**: 38-52 hours

## Next Steps

1. ✅ Specification completed (`/sp.specify`)
2. ✅ Clarifications resolved (`/sp.clarify`)
3. ✅ Implementation plan created (`/sp.plan` - this document)
4. ⏳ **Next**: Generate task list (`/sp.tasks`)
5. ⏳ Execute Phase 0 (Research & Discovery)
6. ⏳ Create ADRs for key decisions (`/sp.adr`)
7. ⏳ Execute implementation phases sequentially
8. ⏳ Conduct final validation and testing
9. ⏳ Create pull request for review

**Ready for `/sp.tasks` command to generate ordered task list.**
