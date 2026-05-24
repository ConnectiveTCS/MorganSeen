# Seen Privacy Review

Seen stores relationship notes, needs, burdens, follow-ups, repair moments, check-ins, and reflections as sensitive data.

## MVP safeguards

- All API routes that expose sensitive data require authentication.
- Viewsets scope querysets to `request.user`.
- Serializers reject records attached to another user's partner profile.
- Service worker caching skips `/api/` requests and caches only the app shell.
- Push notification language is generic by default and must not include partner names, burdens, check-in notes, repair details, or emotional content.
- Export and account deletion endpoints are present from the first build.

## Rejected scope

- No partner monitoring.
- No location tracking.
- No partner mood scoring.
- No relationship score.
- No public sharing or social feed.
- No AI therapist claims.

## Follow-up before pilot

- Add production-grade secret management.
- Add rate limiting for authentication.
- Add a full logging audit in deployed infrastructure.
- Expand Playwright coverage for authenticated create/edit and push-settings flows.
