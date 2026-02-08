---
name: framer-motion-skill
description: Add smooth and interactive animations to UI components using Framer Motion without affecting core functionality, while maintaining accessibility.
---

# Framer Motion Skill – Interactive & Accessible Animations

## Instructions

1. **Animation Setup**
   - Install and configure Framer Motion in your project
   - Wrap components in `<motion.div>` or relevant motion elements
   - Define initial, animate, and exit states for smooth transitions

2. **Component Animations**
   - Animate buttons, cards, modals, and sections on load, hover, or scroll
   - Use scale, opacity, translate, and rotate effects for visual feedback
   - Animate only visual aspects, not core logic or data

3. **Accessibility Considerations**
   - Avoid animations that cause motion sickness or distraction
   - Respect `prefers-reduced-motion` media query
   - Ensure animations do not hide content from screen readers
   - Keep keyboard navigation and focus states intact

4. **Performance Optimization**
   - Keep animations smooth and lightweight
   - Limit simultaneous animations on complex components
   - Use `layout` prop for smooth layout transitions
   - Avoid animating large DOM trees unnecessarily

5. **Interaction & Feedback**
   - Animate on hover, tap, and focus for interactive cues
   - Add subtle entrance and exit animations for components
   - Maintain clarity and readability while animating

---

## Best Practices

- Use `transition` and `variants` for reusable animations
- Follow mobile-first principles for animated elements
- Keep animations subtle and purposeful
- Test on multiple devices and browsers
- Avoid animations that hinder accessibility
- Respect user’s reduced motion preferences
- Maintain component usability and responsiveness
- Ensure animations complement design, not distract

---

## Example Structure (React + Framer Motion)

```tsx
import { motion } from "framer-motion"

export function AnimatedButton({ children }: { children: React.ReactNode }) {
  return (
    <motion.button
      whileHover={{ scale: 1.05 }}
      whileTap={{ scale: 0.95 }}
      className="px-6 py-3 bg-blue-600 text-white rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-400"
    >
      {children}
    </motion.button>
  )
}
