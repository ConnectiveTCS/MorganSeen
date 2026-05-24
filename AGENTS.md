# Repository Agent Instructions

## Project

This repository builds **Seen**, a privacy-first Progressive Web App for emotional presence and relationship follow-through.

Seen is not a therapy app, surveillance app, couples chat app, or relationship scoring system. It helps a user control their own attention, presence, follow-through, and repair.

## Product rule

Every feature must help the user do one or more of:

1. Notice
2. Ask
3. Listen
4. Remember
5. Repair

If a requested feature does not clearly support one of these actions, challenge it before implementing.

## Default architecture

Assume this stack unless existing repository files prove otherwise:

- Frontend: React + TypeScript + Vite
- PWA: Web App Manifest + Service Worker
- Backend: Python + Django + Django REST Framework
- Database: PostgreSQL
- Background jobs: Celery
- Queue/cache: Redis
- E2E testing: Playwright
- Backend testing: pytest + pytest-django
- Frontend testing: Vitest + Testing Library

## Sensitive domain rules

This product stores intimate relationship notes. Treat partner names, emotional needs, burdens, follow-ups, repair moments, check-ins, and reflection notes as sensitive data.

Do not implement:

- Partner monitoring
- Location tracking
- Mood scoring of the partner
- Relationship score
- Public sharing
- Social feed
- Manipulative notification loops
- AI therapist claims
- Abuse-enabling features

## Coding rules

- Prefer small vertical slices over large rewrites.
- Add tests with every meaningful change.
- Avoid hidden business logic in views/components.
- Keep domain language human and non-shaming.
- Never hard-code secrets.
- Never log sensitive emotional content.
- Use clear names: PartnerProfile, EmotionalNeed, SilentBurden, CheckIn, FollowUp, PresenceSession, RepairMoment, WeeklyReview.

## Pull request checklist

Before finishing any task, verify:

- Unit tests were added or updated.
- Relevant E2E path was considered.
- Sensitive data is not logged.
- API permissions prevent cross-user access.
- UI copy does not sound robotic, shame-based, or transactional.
- Data export/delete implications were considered.
