---
name: django-drf-api
description: Use when creating Django REST Framework models, serializers, permissions, viewsets, routes, migrations, and API tests for Seen.
license: MIT
---

# Django DRF API Skill

Follow this API implementation pattern.

## Model

- Add `user = ForeignKey(settings.AUTH_USER_MODEL, ...)` directly or through a user-owned parent entity.
- Add `created_at` and `updated_at`.
- Add model validation when data has business rules.
- Use explicit `related_name`.

## Serializer

- Never use `fields = "__all__"` for sensitive models.
- Mark `user` as read-only.
- Validate text lengths.
- Validate reminder dates/times as timezone-aware where applicable.

## ViewSet

- Require authentication.
- Scope `get_queryset()` by `request.user`.
- Set user or parent relation in `perform_create`.
- Use object-level permissions where needed.

## Tests

Add tests for:

1. Create own record
2. List only own records
3. Retrieve own record
4. Block cross-user retrieve
5. Block unauthenticated access
6. Validation error
7. Delete own record
