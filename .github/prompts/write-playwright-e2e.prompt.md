---
description: Write Playwright E2E tests for a Seen flow.
---

Write Playwright E2E tests for this flow:

Flow: ${input:flow}

Include:

1. Happy path
2. Empty state
3. Validation failure
4. Logged-out access
5. Mobile viewport test
6. Accessibility-relevant selectors

Use stable selectors and avoid brittle text-only selectors unless the copy is central to the test.
