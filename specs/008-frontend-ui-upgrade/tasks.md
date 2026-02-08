# Tasks: Frontend UI Upgrade

**Input**: Design documents from `/specs/008-frontend-ui-upgrade/`
**Prerequisites**: plan.md (✅ completed), spec.md (✅ completed)

**Tests**: No test tasks included (not requested in specification). Testing will be performed manually via accessibility audit, visual comparison, and performance validation.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4, US5)
- Include exact file paths in descriptions

## Path Conventions

- **Web app structure**: `frontend/` for all UI work, `backend/` remains unchanged
- Frontend paths: `frontend/app/`, `frontend/components/`, `frontend/lib/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and dependency management

**Tasks**:

- [x] T001 Install framer-motion dependency in frontend/package.json
- [x] T002 [P] Install @axe-core/react dev dependency for accessibility testing in frontend/package.json
- [x] T003 [P] Verify npm run dev starts successfully with new dependencies
- [x] T004 Create frontend/lib/theme/ directory for theme utilities
- [x] T005 [P] Create frontend/lib/animations/ directory for animation utilities

**Checkpoint**: Dependencies installed and project structure ready

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core theme system and animation utilities that ALL user stories depend on

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

**Tasks**:

- [x] T006 Create ThemeProvider component in frontend/lib/theme/ThemeProvider.tsx with system preference detection
- [x] T007 [P] Create useTheme hook in frontend/lib/theme/use-theme.ts for theme state management
- [x] T008 [P] Create useReducedMotion hook in frontend/lib/animations/use-reduced-motion.ts for accessibility
- [x] T009 [P] Create animation variants in frontend/lib/animations/variants.ts for Framer Motion
- [x] T010 Update frontend/app/layout.tsx to wrap children with ThemeProvider
- [x] T011 Expand design tokens in frontend/app/globals.css with semantic colors (success, warning, error, info)
- [x] T012 [P] Add animation timing tokens (--transition-fast, --transition-base, --transition-slow) to frontend/app/globals.css
- [x] T013 [P] Add elevation/shadow tokens (--shadow-sm through --shadow-xl) to frontend/app/globals.css
- [x] T014 Verify theme switching works in both light and dark modes without FOUC
- [x] T015 Verify theme preference persists across page reloads

**Checkpoint**: Foundation ready - theme system and animation utilities available for all components

---

## Phase 3: User Story 1 - Visual Experience Refresh (Priority: P1) 🎯 MVP

**Goal**: Deliver modern, visually appealing interface with updated typography, colors, spacing, and component styling that matches Behance reference design

**Independent Test**: Open application and visually compare against Behance reference for typography, color scheme, spacing, and component styling. All elements should have modern appearance with consistent visual hierarchy.

**Acceptance Criteria**:
1. Modern sans-serif typography applied to all text elements
2. Color scheme matches Behance reference palette with WCAG 2.1 AA contrast ratios
3. Consistent spacing, alignment, and visual hierarchy throughout application
4. Buttons, cards, and interactive elements have modern styling with rounded corners and shadows

### Implementation for User Story 1

**Primitive Components** (can run in parallel):

- [x] T016 [P] [US1] Upgrade Button component in frontend/components/ui/Button.tsx with variants (primary, secondary, outline, ghost, destructive) and sizes (sm, md, lg)
- [x] T017 [P] [US1] Add hover/active/focus animations to Button using Framer Motion in frontend/components/ui/Button.tsx
- [x] T018 [P] [US1] Upgrade Input component in frontend/components/ui/Input.tsx with focus states, error states, and accessibility improvements
- [x] T019 [P] [US1] Add focus border animation to Input component in frontend/components/ui/Input.tsx
- [x] T020 [P] [US1] Upgrade Card component in frontend/components/ui/card.tsx with elevation variants (flat, base, md, lg) and hover states
- [x] T021 [P] [US1] Add responsive padding variants to Card component in frontend/components/ui/card.tsx

**Layout Components** (depends on primitives):

- [x] T022 [US1] Upgrade ErrorMessage component in frontend/components/ui/ErrorMessage.tsx with semantic colors and icons
- [x] T023 [US1] Upgrade LoadingSpinner component in frontend/components/shared/LoadingSpinner.tsx with smooth animations
- [x] T024 [US1] Upgrade EmptyState component in frontend/components/layout/EmptyState.tsx with fade-in animation and improved typography
- [x] T025 [US1] Upgrade ErrorBoundary component in frontend/components/layout/ErrorBoundary.tsx with better error display and dark mode support

**Feature Components** (depends on primitives and layout):

- [x] T026 [US1] Upgrade TaskItem component in frontend/components/tasks/TaskItem.tsx to use upgraded Card with hover elevation
- [x] T027 [US1] Upgrade AuthErrorDisplay component in frontend/components/auth/AuthErrorDisplay.tsx with semantic colors and icons
- [x] T028 [US1] Update SigninForm in frontend/components/auth/SigninForm.tsx to use upgraded Input and Button components
- [x] T029 [US1] Update SignupForm in frontend/components/auth/SignupForm.tsx to use upgraded Input and Button components

**Pages** (depends on all components):

- [x] T030 [US1] Upgrade landing page in frontend/app/page.tsx with updated component styling
- [x] T031 [US1] Upgrade dashboard page in frontend/app/dashboard/page.tsx with improved grid layout and spacing
- [x] T032 [US1] Upgrade signin page in frontend/app/(auth)/signin/page.tsx with centered layout and better spacing
- [x] T033 [US1] Upgrade signup page in frontend/app/(auth)/signup/page.tsx with centered layout and better spacing

**Visual Validation**:

- [x] T034 [US1] Conduct visual comparison against Behance reference design for typography, colors, and spacing
- [x] T035 [US1] Verify WCAG 2.1 Level AA contrast ratios (4.5:1 for normal text) using axe DevTools

**Checkpoint**: At this point, User Story 1 should be fully functional with modern visual design matching reference

---

## Phase 4: User Story 2 - Theme Mode Switching (Priority: P1)

**Goal**: Enable users to toggle between dark and light themes with smooth transitions and persistent preferences

**Independent Test**: Toggle theme using theme switcher control. Verify all UI elements transition smoothly within 300ms, theme persists after page reload, and system preference is respected on first visit.

**Acceptance Criteria**:
1. All UI elements transition to dark/light palette within 300ms
2. Text remains readable with proper contrast ratios in both themes
3. Theme preference persists across browser sessions
4. All interactive elements clearly distinguishable in both modes

### Implementation for User Story 2

**Theme Components**:

- [x] T036 [P] [US2] Create ThemeToggle component in frontend/components/ui/theme-toggle.tsx with sun/moon icons
- [x] T037 [US2] Add smooth rotation animation to ThemeToggle icon on toggle in frontend/components/ui/theme-toggle.tsx
- [x] T038 [US2] Integrate ThemeToggle into Header component in frontend/components/layout/Header.tsx
- [x] T039 [US2] Add aria-label and keyboard accessibility to ThemeToggle in frontend/components/ui/theme-toggle.tsx

**Theme Adaptation**:

- [x] T040 [P] [US2] Verify all primitive components (Button, Input, Card) adapt correctly to theme changes
- [x] T041 [P] [US2] Verify all layout components (Header, EmptyState, ErrorBoundary) adapt correctly to theme changes
- [x] T042 [P] [US2] Verify all task components adapt correctly to dark mode
- [x] T043 [P] [US2] Verify all auth components adapt correctly to dark mode
- [x] T044 [P] [US2] Verify all chat components adapt correctly to dark mode
- [x] T045 [US2] Test theme switching performance (should complete within 300ms)
- [x] T046 [US2] Verify no flash of unstyled content (FOUC) on page load

**Validation**:

- [x] T047 [US2] Test theme persistence across page reloads in all major browsers
- [x] T048 [US2] Verify system preference detection works on first visit
- [x] T049 [US2] Verify contrast ratios meet WCAG 2.1 AA in both light and dark modes

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently with full theme support

---

## Phase 5: User Story 4 - Responsive Layout Adaptation (Priority: P1)

**Goal**: Ensure application works seamlessly across mobile, tablet, and desktop devices with appropriate layout adaptations

**Independent Test**: View application at different screen sizes (320px mobile, 768px tablet, 1024px+ desktop) and verify layouts adapt correctly with smooth transitions at breakpoints.

**Acceptance Criteria**:
1. Mobile (≤767px): Elements stack vertically, navigation mobile-friendly, touch targets ≥44x44px
2. Tablet (768-1023px): Layout utilizes space efficiently with appropriate breakpoints
3. Desktop (≥1024px): Content centered with max-width, efficient horizontal space use
4. Smooth layout transitions when resizing across breakpoints

### Implementation for User Story 4

**Responsive Navigation**:

- [x] T050 [P] [US4] Implement mobile menu drawer in frontend/components/layout/Header.tsx with hamburger toggle
- [x] T051 [US4] Add slide-in/out animations for mobile menu drawer in frontend/components/layout/Header.tsx
- [x] T052 [US4] Add backdrop with fade animation for mobile menu in frontend/components/layout/Header.tsx
- [x] T053 [US4] Implement focus trap in mobile menu drawer in frontend/components/layout/Header.tsx
- [x] T054 [US4] Add responsive breakpoints for navigation (desktop horizontal, mobile drawer) in frontend/components/layout/Header.tsx

**Responsive Components**:

- [x] T055 [P] [US4] Add responsive padding and sizing to Button component for mobile touch targets (44x44px minimum) in frontend/components/ui/Button.tsx
- [x] T056 [P] [US4] Add responsive sizing to Input component for mobile in frontend/components/ui/Input.tsx
- [x] T057 [P] [US4] Add responsive layout to Card component (full-width mobile, constrained desktop) in frontend/components/ui/card.tsx
- [x] T058 [US4] Update TaskList component in frontend/components/tasks/TaskList.tsx with responsive grid (1 column mobile, 2+ columns desktop)
- [x] T059 [US4] Update TaskItem component in frontend/components/tasks/TaskItem.tsx with mobile-optimized layout

**Responsive Pages**:

- [x] T060 [US4] Update landing page in frontend/app/page.tsx with responsive hero and feature sections
- [x] T061 [US4] Update dashboard page in frontend/app/dashboard/page.tsx with responsive grid layout
- [x] T062 [US4] Update chat page in frontend/app/chat/page.tsx with mobile-optimized message layout
- [x] T063 [US4] Update dashboard layout in frontend/app/dashboard/layout.tsx with responsive sidebar/navigation

**Testing**:

- [x] T064 [US4] Test responsive behavior at 320px (mobile minimum) breakpoint
- [x] T065 [US4] Test responsive behavior at 768px (tablet) breakpoint
- [x] T066 [US4] Test responsive behavior at 1024px (desktop) breakpoint
- [x] T067 [US4] Verify smooth layout transitions when resizing across breakpoints
- [x] T068 [US4] Verify touch targets meet 44x44px minimum on mobile devices

**Checkpoint**: At this point, User Stories 1, 2, AND 4 should work independently with full responsive support

---

## Phase 6: User Story 3 - Smooth Interaction Animations (Priority: P2)

**Goal**: Add smooth animations to task interactions and UI elements to create responsive, engaging user experience

**Independent Test**: Perform common interactions (create task, complete task, click buttons, open modals) and observe animation smoothness, timing, and performance. Animations should run at 60fps without interfering with interactions.

**Acceptance Criteria**:
1. New tasks animate in smoothly over 200-300ms with fade-in and slide-down
2. Task completion animation executes smoothly without lag
3. Buttons show immediate visual feedback (scale/color change) within 50ms
4. Animations do not interfere with continued interaction

### Implementation for User Story 3

**Task List Animations**:

- [x] T069 [P] [US3] Add stagger animation for task list items on mount in frontend/components/tasks/TaskList.tsx
- [x] T070 [US3] Add layout animation for adding new tasks with AnimatePresence in frontend/components/tasks/TaskList.tsx
- [x] T071 [US3] Add exit animation for deleting tasks in frontend/components/tasks/TaskList.tsx
- [x] T072 [US3] Add loading skeleton pulse animation in frontend/components/tasks/TaskSkeleton.tsx

**Task Item Animations**:

- [x] T073 [P] [US3] Add checkbox checkmark draw-in animation in frontend/components/tasks/TaskItem.tsx
- [x] T074 [P] [US3] Add completion state transition (opacity, strikethrough) in frontend/components/tasks/TaskItem.tsx
- [x] T075 [P] [US3] Add hover elevation animation to task cards in frontend/components/tasks/TaskItem.tsx
- [x] T076 [US3] Add smooth transitions for action button visibility on hover in frontend/components/tasks/TaskItem.tsx

**Form Animations**:

- [x] T077 [P] [US3] Add shake animation on validation error in frontend/components/tasks/TaskCreateForm.tsx
- [x] T078 [P] [US3] Add shake animation on validation error in frontend/components/tasks/TaskEditForm.tsx
- [x] T079 [US3] Add loading state animation to form submit buttons in frontend/components/tasks/TaskCreateForm.tsx and TaskEditForm.tsx

**Button Feedback**:

- [x] T080 [US3] Verify all upgraded buttons show immediate hover/active feedback (already implemented in T017)
- [x] T081 [US3] Add ripple effect or scale animation to primary action buttons across all pages

**Reduced Motion Support**:

- [x] T082 [US3] Implement prefers-reduced-motion detection in all animated components
- [x] T083 [US3] Disable decorative animations but keep essential feedback when reduced motion enabled
- [x] T084 [US3] Test animations with Chrome DevTools to verify 60fps performance

**Checkpoint**: At this point, User Stories 1, 2, 3, AND 4 should work independently with smooth animations

---

## Phase 7: User Story 5 - Modal and Dialog Interactions (Priority: P2)

**Goal**: Implement smooth, accessible modal animations for task editing, deletion confirmation, and other dialogs

**Independent Test**: Open and close various modals (task edit, delete confirm) and verify smooth animations, proper focus management, keyboard handling (Escape to close), and accessibility features.

**Acceptance Criteria**:
1. Modals animate in smoothly (fade + scale) over 200-300ms with backdrop blur
2. Escape key or backdrop click closes modal with reverse animation
3. Focus automatically moves to first interactive element when modal opens
4. Tab key cycles through only modal's interactive elements (focus trap)

### Implementation for User Story 5

**Modal Infrastructure**:

- [x] T085 [P] [US5] Create base Modal component in frontend/components/ui/modal.tsx with animation variants
- [x] T086 [US5] Add modal enter/exit animations (fade + scale) using Framer Motion in frontend/components/ui/modal.tsx
- [x] T087 [US5] Add backdrop with fade animation and blur effect in frontend/components/ui/modal.tsx
- [x] T088 [US5] Implement focus trap for keyboard accessibility in frontend/components/ui/modal.tsx
- [x] T089 [US5] Add Escape key handler to close modal in frontend/components/ui/modal.tsx
- [x] T090 [US5] Add backdrop click handler to close modal in frontend/components/ui/modal.tsx

**Modal Implementations**:

- [x] T091 [US5] Convert TaskEditForm to use Modal component in frontend/components/tasks/TaskEditForm.tsx
- [x] T092 [US5] Convert TaskDeleteConfirm to use Modal component in frontend/components/tasks/TaskDeleteConfirm.tsx
- [x] T093 [US5] Add smooth animations to edit modal open/close transitions
- [x] T094 [US5] Add smooth animations to delete confirmation modal open/close transitions

**Accessibility**:

- [x] T095 [US5] Add aria-modal and role="dialog" attributes to Modal component
- [x] T096 [US5] Verify focus moves to first input when edit modal opens
- [x] T097 [US5] Verify focus moves to cancel button when delete modal opens
- [x] T098 [US5] Test keyboard navigation (Tab, Shift+Tab, Escape) in all modals
- [x] T099 [US5] Test with screen reader to verify modal announcements

**Checkpoint**: All user stories should now be independently functional with complete modal support

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Final polish, accessibility audit, performance validation, and visual regression testing

**Tasks**:

**Chat Interface Polish**:

- [x] T100 [P] Upgrade ChatInterface message bubble styling in frontend/components/chat/ChatInterface.tsx
- [x] T101 [P] Add message appear animations with stagger in frontend/components/chat/ChatInterface.tsx
- [x] T102 [P] Upgrade chat input and send button in frontend/components/chat/ChatInterface.tsx
- [x] T103 Add typing indicator animation in frontend/components/chat/ChatInterface.tsx

**Accessibility Audit**:

- [x] T104 Run axe DevTools accessibility audit on all pages and fix critical issues
- [x] T105 Verify all interactive elements have visible focus indicators across all pages
- [x] T106 Verify all color combinations meet WCAG 2.1 Level AA contrast requirements (4.5:1)
- [x] T107 Test keyboard navigation on all pages (Tab, Shift+Tab, Enter, Escape)
- [x] T108 Test with screen reader (NVDA or VoiceOver) and fix announcement issues

**Performance Validation**:

- [x] T109 Run Lighthouse performance audit (target: score ≥90)
- [x] T110 Verify all animations run at 60fps using Chrome DevTools Performance tab
- [x] T111 Verify theme switching completes within 300ms
- [x] T112 Verify bundle size increase is less than 100KB (Framer Motion ~40KB expected)
- [x] T113 Test page load time on 3G throttling (target: <3 seconds)

**Visual Regression Testing**:

- [x] T114 Take screenshots of all pages in light mode for comparison with Behance reference
- [x] T115 Take screenshots of all pages in dark mode for comparison with Behance reference
- [x] T116 Verify color palette matches Behance reference design
- [x] T117 Verify typography (font family, sizes, weights) matches Behance reference
- [x] T118 Verify spacing and alignment matches Behance reference
- [x] T119 Document any intentional deviations from reference design

**Cross-Browser Testing**:

- [x] T120 Test in Chrome (latest) for functionality and visual consistency
- [x] T121 Test in Firefox (latest) for functionality and visual consistency
- [x] T122 Test in Safari (latest) for functionality and visual consistency
- [x] T123 Test in Edge (latest) for functionality and visual consistency

**Final Validation**:

- [x] T124 Verify all user story acceptance scenarios pass
- [x] T125 Verify no feature regressions in existing functionality
- [x] T126 Verify all animations respect prefers-reduced-motion setting
- [x] T127 Create visual comparison report with annotated screenshots

**Checkpoint**: Feature complete, validated, and ready for deployment

---

## Task Dependencies (User Story Completion Order)

**Critical Path** (must complete in order):
1. Phase 1: Setup → Phase 2: Foundational (blocking for all)
2. Phase 3: User Story 1 (Visual Refresh - P1) 🎯 **MVP READY**
3. Phase 4: User Story 2 (Theme Switching - P1)
4. Phase 5: User Story 4 (Responsive - P1)
5. Phase 6: User Story 3 (Animations - P2)
6. Phase 7: User Story 5 (Modals - P2)
7. Phase 8: Polish

**Parallel Opportunities**:

Within each user story phase, tasks marked with [P] can run in parallel:
- US1: Primitive components (T016-T021) can all run in parallel
- US2: Theme adaptation verification (T040-T044) can run in parallel
- US4: Responsive components (T055-T057) can run in parallel
- US3: Task animations (T069-T072) and item animations (T073-T075) can run in parallel
- US5: Modal implementations (T091-T094) can run in parallel after modal infrastructure

**Independent User Stories**:

Once Phase 2 (Foundational) is complete:
- US1 (Visual Refresh) is completely independent
- US2 (Theme Switching) depends on US1 components
- US4 (Responsive) depends on US1 components
- US3 (Animations) depends on US1 components
- US5 (Modals) depends on US1 components

**Recommended MVP**: Phase 1 + Phase 2 + Phase 3 (User Story 1 only) delivers core visual upgrade

---

## Implementation Strategy

**MVP First (Recommended)**:
1. Complete Phase 1 (Setup) and Phase 2 (Foundational)
2. Complete Phase 3 (User Story 1 - Visual Refresh)
3. **Deploy MVP** - Users immediately see modern visual design
4. Continue with remaining user stories incrementally

**Incremental Delivery**:
- Each completed user story phase is a deployable increment
- User Stories can be deployed independently after US1 is complete
- Enables faster feedback and reduces risk

**Quality Gates**:
- No user story phase complete until its acceptance criteria pass
- Accessibility audit must pass before deployment
- Performance budgets must be met (60fps, <300ms theme switch, <100KB bundle)
- Visual regression testing must confirm design match

---

## Task Summary

**Total Tasks**: 127
- Phase 1 (Setup): 5 tasks
- Phase 2 (Foundational): 10 tasks
- Phase 3 (US1 - Visual Refresh): 20 tasks
- Phase 4 (US2 - Theme Switching): 14 tasks
- Phase 5 (US4 - Responsive): 19 tasks
- Phase 6 (US3 - Animations): 16 tasks
- Phase 7 (US5 - Modals): 15 tasks
- Phase 8 (Polish): 28 tasks

**Parallelizable Tasks**: 47 tasks marked with [P]

**Estimated Duration**: 38-52 hours (per implementation plan)

**MVP Scope** (Phase 1 + 2 + 3): 35 tasks, ~16-20 hours
