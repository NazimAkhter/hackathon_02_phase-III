---
name: performance-aware-skill
description: Ensure animations are smooth, efficient, and accessible without affecting core functionality, maintaining high app performance.
---

# Performance-Aware Animation Skill

## Instructions

1. **Animation Performance**
   - Prefer transform and opacity changes over layout-altering properties (`width`, `height`, `top`, `left`)
   - Use GPU-accelerated properties (`translate`, `scale`, `rotate`) for smoother animations
   - Limit simultaneous animations to prevent frame drops
   - Use requestAnimationFrame or optimized animation libraries (Framer Motion, GSAP)

2. **Efficient Component Structure**
   - Keep DOM light; avoid deeply nested animated elements
   - Wrap only the necessary elements in motion containers
   - Use React.memo or PureComponent to prevent unnecessary re-renders
   - Avoid animating large images or complex SVGs without optimization

3. **Responsive & Accessibility Considerations**
   - Respect `prefers-reduced-motion` to reduce or disable animations for sensitive users
   - Maintain clear focus states and keyboard navigation
   - Ensure animations do not hinder readability or usability
   - Keep motion subtle to prevent distraction

4. **Transition Optimization**
   - Apply Tailwind’s `transition`, `duration`, and `ease` classes for lightweight transitions
   - Use staggered animations for lists instead of animating all items at once
   - Avoid heavy shadows or filters that can reduce frame rate
   - Cache static elements outside animation loops

5. **Testing & Validation**
   - Test on low-end devices and multiple browsers
   - Monitor FPS and frame drops using browser dev tools
   - Profile animation performance to detect bottlenecks
   - Adjust timing and complexity to maintain 60 FPS

---

## Best Practices

- Animate transform and opacity, avoid layout thrashing
- Keep animations short and purposeful (150–500ms)
- Respect user’s motion preference (`prefers-reduced-motion`)
- Optimize images, icons, and SVGs for animations
- Use CSS `will-change` sparingly to hint the browser
- Minimize simultaneous or nested animations
- Ensure accessibility is never compromised
- Test responsiveness and performance together

---

## Example: Smooth, Efficient Animation (React + Framer Motion)

```tsx
import { motion } from "framer-motion"

export function AnimatedCard() {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, ease: "easeOut" }}
      className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-lg w-full max-w-md transition-transform transform-gpu hover:scale-105 focus:outline-none focus:ring-2 focus:ring-blue-400"
    >
      <h3 className="text-xl font-bold text-gray-900 dark:text-gray-100 mb-2">
        Performance-Aware Card
      </h3>
      <p className="text-gray-700 dark:text-gray-300">
        Smooth animation with optimized performance and accessibility.
      </p>
    </motion.div>
  )
}
