---
name: tailwind-animation-ready-skill
description: Style and prepare UI components with Tailwind CSS to be ready for animations, ensuring accessibility and responsive design without altering core functionality.
---

# Tailwind CSS for Animation-Ready Components

## Instructions

1. **Component Structure**
   - Build semantic, modular components (buttons, cards, modals)
   - Keep DOM structure simple and predictable for animation libraries
   - Ensure components are reusable and configurable via props

2. **Styling for Animations**
   - Use Tailwind utilities for spacing (`p-4`, `m-6`), sizing (`w-full`, `h-auto`), and positioning (`relative`, `absolute`, `flex`, `grid`)
   - Apply consistent color, typography, and border styles
   - Add transition classes (`transition`, `duration-300`, `ease-in-out`) for smooth animations
   - Prepare hover, focus, and active states (`hover:scale-105`, `focus:ring-2`)

3. **Responsive & Accessible Design**
   - Use responsive breakpoints (`sm:`, `md:`, `lg:`) for layout and sizing
   - Ensure sufficient color contrast in all states
   - Include focus states for interactive elements
   - Avoid styling that hides or removes elements from screen readers

4. **Animation Integration**
   - Keep elements ready for animation libraries like Framer Motion (`motion.div`) or CSS transitions
   - Avoid conflicting Tailwind classes that override dynamic animation transforms
   - Use `will-change` or `transform-gpu` utilities for smoother rendering
   - Apply Tailwind’s `overflow-hidden` where needed for entrance/exit animations

---

## Best Practices

- Keep components visually consistent across the app
- Use Tailwind’s utility-first classes for rapid prototyping
- Apply subtle transitions to enhance UX without distraction
- Respect accessibility standards (WCAG) in all states
- Test on multiple devices and screen sizes
- Maintain separation of styling and core functionality
- Reuse common utility classes for animation readiness

---

## Example Component Structure

```tsx
// Card Component (Tailwind + Animation Ready)
<div className="bg-white dark:bg-gray-800 rounded-lg shadow-lg p-6 max-w-sm mx-auto transition-transform duration-300 ease-in-out hover:scale-105 focus:outline-none focus:ring-2 focus:ring-blue-400">
  <h3 className="text-xl font-bold mb-2 text-gray-900 dark:text-gray-100">Card Title</h3>
  <p className="text-gray-700 dark:text-gray-300">This card is ready for smooth animations.</p>
  <button className="mt-4 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 focus:ring-2 focus:ring-blue-400">
    Action
  </button>
</div>
