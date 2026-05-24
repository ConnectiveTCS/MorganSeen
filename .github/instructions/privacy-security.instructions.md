---
applyTo: "**/*.py,**/*.ts,**/*.tsx,**/*.js,**/*.jsx,**/*.md,**/*.yml,**/*.yaml"
---

# Privacy and Security Instructions

This app handles emotionally sensitive relationship data.

## Never implement

- Partner surveillance
- Location tracking
- Mood scoring of the partner
- Relationship score
- Public sharing
- Social feed
- Secret data in frontend code
- Raw sensitive-content logging
- AI therapist or diagnosis claims

## Sensitive data

Treat these as sensitive:

- Partner names
- Relationship notes
- Emotional needs
- Silent burdens
- Check-in responses
- Repair moments
- Follow-up context
- Weekly review notes
- Notification content

## Logging rule

Never log raw sensitive content. Log only IDs, event types, timestamps, and non-sensitive metadata.

## Access control

All user-owned objects must be scoped by authenticated user. Add tests for cross-user access.

## Data rights

When adding a model, consider:

- Should it be included in user export?
- Should it be deleted on account deletion?
- Should it be anonymized anywhere?
- Does it appear in notifications?
