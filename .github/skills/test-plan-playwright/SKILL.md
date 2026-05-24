---
name: test-plan-playwright
description: Use when creating Playwright E2E tests or test plans for Seen user flows.
license: MIT
---

# Playwright Test Plan Skill

Create E2E tests for critical user journeys.

## Critical flows

1. Register/login
2. Create partner profile
3. Add emotional need
4. Add silent burden
5. Start Presence Mode
6. Complete Presence Mode
7. Create daily check-in
8. Create follow-up from check-in
9. Complete weekly review
10. Export/delete data

## Required states

Each major screen should have:

- Empty state
- Loading state
- Error state
- Success state
- Mobile viewport coverage

## Security tests

Include:

- Logged-out user redirected from sensitive pages.
- User cannot access another user's object by URL.
- Sensitive notes do not appear on public/login pages.

## Accessibility

Check:

- Labels
- Keyboard navigation
- Focus state
- Button text
- No color-only meaning
