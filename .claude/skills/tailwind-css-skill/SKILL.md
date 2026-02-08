---
name: tailwind-css-skill
description: Build responsive and accessible layouts using Tailwind CSS that work seamlessly across desktop, tablet, and mobile screens without changing core functionality.
---

# Tailwind CSS Skill – Responsive Layouts & Accessibility

## Instructions

1. **Responsive Layouts**
   - Use Tailwind’s mobile-first classes (`sm:`, `md:`, `lg:`, `xl:`)
   - Structure layouts using flexbox (`flex`, `flex-col`, `justify-between`) or grid (`grid`, `grid-cols-2`, `gap-4`)
   - Adjust padding, margin, and width for different breakpoints
   - Stack elements vertically on small screens, horizontally on larger screens

2. **Component Styling**
   - Style buttons, cards, forms, and modals with Tailwind utility classes
   - Add hover, focus, and active states for interactive elements
   - Apply consistent color palette and spacing
   - Use rounded corners, shadows, and transitions for visual polish

3. **Accessibility**
   - Ensure text contrast meets WCAG standards (`text-gray-900`, `bg-white`)
   - Include focus states (`focus:outline-none`, `focus:ring`)
   - Use semantic HTML (`<header>`, `<main>`, `<section>`, `<footer>`)
   - Support keyboard navigation for interactive elements

4. **Layout Optimization**
   - Center content with `mx-auto` and `text-center`
   - Limit max width for readability (`max-w-screen-lg`, `max-w-xl`)
   - Use responsive images (`w-full`, `h-auto`)
   - Ensure consistent spacing using Tailwind’s spacing scale (`p-4`, `m-6`)

5. **Responsiveness Testing**
   - Test layouts on multiple screen sizes
   - Adjust breakpoints where necessary
   - Avoid horizontal scroll on small screens
   - Ensure all interactive elements remain accessible

---

## Best Practices

- Use mobile-first approach
- Keep consistent spacing, fonts, and colors
- Use Tailwind utilities instead of custom CSS when possible
- Apply semantic HTML for accessibility
- Avoid fixed widths that break responsiveness
- Reuse utility classes for maintainability
- Test layout on real devices and browser dev tools
- Use Tailwind’s dark mode classes if applicable (`dark:bg-gray-800`)

---

## Example Layout Structure

```html
<section class="min-h-screen flex flex-col justify-center items-center bg-gradient-to-r from-blue-500 to-indigo-600 p-6">
  <h1 class="text-4xl md:text-6xl font-bold text-white text-center mb-4">
    Welcome to Our App
  </h1>
  <p class="text-white text-center mb-6 max-w-xl">
    Build responsive and accessible layouts with Tailwind CSS seamlessly across all devices.
  </p>
  <button class="px-6 py-3 bg-white text-blue-600 rounded-lg shadow-lg hover:bg-gray-100 focus:outline-none focus:ring-2 focus:ring-white">
    Get Started
  </button>
</section>
