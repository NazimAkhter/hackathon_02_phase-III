---
name: accessibility-checks-skill
description: Ensure UI components meet accessibility standards, including color contrast, focus states, and usability without altering core functionality.
---

# Accessibility Checks – Contrast & Focus States

## Instructions

1. **Color Contrast**
   - Verify text and background colors meet WCAG AA or AAA standards
   - Ensure buttons, links, and interactive elements are distinguishable
   - Use tools like Lighthouse, axe, or Contrast Checker
   - Avoid using color as the only means to convey information

2. **Focus States**
   - Ensure all interactive elements (buttons, links, inputs) have visible focus outlines
   - Maintain logical tab order for keyboard navigation
   - Use `:focus` or Tailwind `focus:` utilities for styling
   - Ensure focus state is not hidden or too subtle

3. **Semantic HTML**
   - Use appropriate elements (`<button>`, `<nav>`, `<header>`, `<main>`, `<section>`)
   - Provide ARIA roles where necessary
   - Use labels for form inputs and accessible names for icons

4. **Usability Checks**
   - Ensure UI components are operable via keyboard only
   - Provide sufficient touch target sizes for mobile devices
   - Avoid content that flashes or moves excessively
   - Provide text alternatives for non-text content (images, icons)

5. **Accessibility Testing**
   - Test with screen readers (VoiceOver, NVDA, TalkBack)
   - Check responsiveness and readability on different devices
   - Validate with automated tools and manual audits
   - Document accessibility improvements

---

## Best Practices

- Maintain WCAG 2.1 AA compliance at minimum
- Keep interactive element focus states visible
- Use semantic HTML to improve screen reader experience
- Avoid relying solely on color for information
- Test accessibility continuously during development
- Provide ARIA labels and roles only when necessary
- Keep contrast ratios high for readability
- Maintain consistent and logical keyboard navigation

---

## Example Structure (Tailwind + HTML)

```html
<button class="px-4 py-2 bg-blue-600 text-white rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-400">
  Submit
</button>

<input type="text" aria-label="Username" class="border p-2 rounded focus:outline-none focus:ring-2 focus:ring-indigo-500" />
