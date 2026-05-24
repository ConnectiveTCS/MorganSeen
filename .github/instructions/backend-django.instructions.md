---
applyTo: "backend/**/*.py,backend/**/*.md,backend/**/tests/**/*.py"
---

# Backend Django Instructions

Use Django and Django REST Framework conventions.

## Required behaviour

- Enforce authentication on all sensitive endpoints.
- Filter querysets by `request.user`.
- Add object-level permissions for every model tied to a user.
- Never expose another user's partner data.
- Never log raw emotional notes, check-in responses, or repair content.
- Prefer explicit serializers over `fields = "__all__"` for sensitive models.
- Add tests for cross-user access denial.

## Domain workflows

Use service functions for workflows such as:

- Creating a follow-up from a check-in
- Completing a presence session
- Creating weekly review action items
- Scheduling reminder jobs
- Exporting user data
- Deleting user data

## Model naming

Prefer:

- `PartnerProfile`
- `EmotionalNeed`
- `SilentBurden`
- `CheckIn`
- `FollowUp`
- `PresenceSession`
- `RepairMoment`
- `WeeklyReview`
- `NotificationPreference`

## Testing

Use `pytest`, `pytest-django`, and API client tests.

Each endpoint test should include:

1. Authenticated success path
2. Unauthenticated rejection
3. Cross-user access rejection
4. Validation failure
