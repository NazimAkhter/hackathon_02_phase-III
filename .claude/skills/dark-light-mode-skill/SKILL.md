---
name: dark-light-mode-skill
description: Implement and manage dark and light theme toggling in applications, ensuring seamless user experience and accessibility.
---

# Dark/Light Mode Toggle Handling

## Instructions

1. **Theme Detection**
   - Detect system preference using `prefers-color-scheme`
   - Allow users to manually toggle theme
   - Persist user preference (localStorage, cookies)

2. **Theme Implementation**
   - Define separate color variables for dark and light mode
   - Apply themes via CSS variables or Tailwind’s `dark:` utilities
   - Toggle theme class on root element (`<html>` or `<body>`)

3. **Toggle Mechanism**
   - Provide a visible toggle button or switch
   - Animate toggle for smooth UX
   - Update theme instantly without page reload
   - Ensure toggle works across all pages/components

4. **Accessibility Considerations**
   - Maintain sufficient color contrast in both themes
   - Avoid using color alone to convey meaning
   - Ensure focus states are visible in both themes
   - Test readability of all UI elements in dark mode

5. **Integration with Components**
   - Make all components theme-aware
   - Use conditional styling (`dark:` in Tailwind, `data-theme` in CSS)
   - Support dynamic updates when user switches theme
   - Avoid breaking existing functionality or layout

---

## Best Practices

- Follow user preference by default
- Allow overriding system theme
- Use semantic class names for themes (`light`, `dark`)
- Keep colors consistent across themes
- Animate theme switch subtly
- Test on multiple devices and browsers
- Preserve component responsiveness in both modes
- Maintain accessibility (WCAG contrast guidelines)

---

## Example Structure (React + Tailwind)

```tsx
// ThemeContext.tsx
import { createContext, useState, useEffect, ReactNode } from "react"

export const ThemeContext = createContext({ theme: "light", toggleTheme: () => {} })

export const ThemeProvider = ({ children }: { children: ReactNode }) => {
  const [theme, setTheme] = useState("light")

  useEffect(() => {
    const storedTheme = localStorage.getItem("theme")
    if (storedTheme) setTheme(storedTheme)
    else if (window.matchMedia("(prefers-color-scheme: dark)").matches) setTheme("dark")
  }, [])

  useEffect(() => {
    document.documentElement.className = theme
    localStorage.setItem("theme", theme)
  }, [theme])

  const toggleTheme = () => setTheme(theme === "light" ? "dark" : "light")

  return <ThemeContext.Provider value={{ theme, toggleTheme }}>{children}</ThemeContext.Provider>
}
