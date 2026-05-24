---
applyTo: "frontend/**/*.ts,frontend/**/*.tsx,frontend/**/*.js,frontend/**/*.jsx,frontend/**/*.css,frontend/**/*.html,frontend/**/*.json"
---

# Frontend PWA Instructions

Build the frontend as an ADHD-friendly, mobile-first PWA.

## UX principles

- Show one primary action per screen.
- Make the next action obvious.
- Use short copy.
- Avoid clutter.
- Provide empty states.
- Provide recovery paths after errors.
- Avoid shame-based language.
- Never make the partner feel like a task.

## Emotional copy rules

Bad:
- "Complete wife task"
- "You failed your check-in"
- "Partner mood score"

Better:
- "Make them feel seen today"
- "Follow up on what they shared"
- "Start presence mode"
- "Repair a missed moment"

## PWA expectations

Implement:

- `manifest.webmanifest`
- Service worker registration
- App install readiness
- Offline fallback page
- Cache static assets safely
- Do not cache sensitive API responses unless explicitly encrypted/protected

## Accessibility

- Use semantic HTML.
- Ensure keyboard navigation.
- Label form controls.
- Use focus-visible states.
- Avoid color-only meaning.
- Ensure buttons describe the action clearly.
