# GitHub Copilot Instructions for Seen

## Repository purpose

This repository implements **Seen**, a privacy-first PWA that helps users convert care into consistent emotional presence. The app supports daily emotional check-ins, silent-burden tracking, follow-up reminders, repair scripts, presence sessions, and weekly emotional reviews.

## Product positioning

Seen is a private emotional follow-through system. It is not:

- A therapy app
- A crisis-response product
- A relationship-scoring app
- A partner-monitoring product
- A couples surveillance tool
- A generic habit tracker

## Core product principle

Every feature must help the user do one or more of:

```text
Notice.
Ask.
Listen.
Remember.
Repair.
```

Challenge features that do not support those outcomes.

## Default technical stack

Unless the repository proves otherwise, assume:

- Frontend: React + TypeScript + Vite
- PWA: Web App Manifest + Service Worker
- Backend: Django + Django REST Framework
- Database: PostgreSQL
- Background jobs: Celery
- Queue/cache: Redis
- Backend tests: pytest + pytest-django
- Frontend tests: Vitest + Testing Library
- E2E tests: Playwright
- Deployment: Docker Compose first; production hardening later

## Domain model

Use these core entities unless the existing codebase already defines alternatives:

- User
- PartnerProfile
- EmotionalNeed
- SilentBurden
- CheckIn
- FollowUp
- PresenceSession
- RepairMoment
- WeeklyReview
- NotificationPreference

## Security and privacy expectations

Treat all relationship content as sensitive. Do not log raw emotional notes, partner details, check-in responses, repair content, or follow-up context.

Always enforce object-level access control. A user must never access another user's partner profile, check-ins, burdens, reminders, reviews, or repair moments.

Include export/delete thinking when adding new data models.

Never add dark-pattern features. Never build partner surveillance.

## UI/UX rules

The UX must be ADHD-friendly and emotionally safe:

- One primary action per screen.
- Short labels.
- Low clutter.
- No shame-based language.
- No “complete wife task” wording.
- Prefer human prompts such as “Make them feel seen before they have to ask.”
- Keep forms short and progressive.
- Allow the user to capture an emotional need in under 30 seconds.

## Backend rules

- Use explicit serializers.
- Use queryset filtering by authenticated user.
- Add model-level validation where appropriate.
- Use service-layer functions for non-trivial domain workflows.
- Add tests for permissions, validation, and user isolation.
- Use timezone-aware datetimes.

## Frontend rules

- Use accessible semantic HTML.
- Keep components small.
- Separate API clients from UI components.
- Handle loading, empty, error, and success states.
- Add clear keyboard focus states.
- Design mobile-first.

## Testing expectations

For each feature slice:

- Backend: model tests, serializer tests, API tests, permission tests.
- Frontend: component tests for states and copy.
- E2E: at least one critical happy path and one error/empty path.
- Privacy: verify cross-user access is blocked.

## Before final response to user

When implementing code, state:

1. Files changed
2. Tests added
3. Commands to run
4. Known limitations
5. Next recommended step
