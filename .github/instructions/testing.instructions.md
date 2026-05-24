---
applyTo: "**/*test*.py,**/*.spec.ts,**/*.spec.tsx,**/*.test.ts,**/*.test.tsx,tests/**/*,e2e/**/*"
---

# Testing Instructions

## Testing strategy

Every meaningful feature should include:

- Backend unit/API tests
- Frontend component tests
- Permission tests
- E2E tests for critical flows

## Backend tests

Test:

1. Authenticated success
2. Unauthenticated rejection
3. Cross-user rejection
4. Validation errors
5. Sensitive data is not exposed unexpectedly

## Frontend tests

Test:

1. Loading state
2. Empty state
3. Error state
4. Success state
5. Form validation
6. Accessible labels

## E2E critical flows

Prioritize:

- Create partner profile
- Add silent burden
- Start and complete presence mode
- Create check-in and follow-up
- Complete weekly review
- Export/delete data flow
