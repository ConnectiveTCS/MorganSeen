---
name: privacy-threat-model
description: Use when reviewing features that store, display, export, delete, log, notify, or transmit sensitive relationship data.
license: MIT
---

# Privacy Threat Model Skill

Review the feature using this checklist.

## Sensitive data inventory

Identify whether the change touches:

- Partner names
- Emotional needs
- Silent burdens
- Check-in responses
- Follow-up context
- Repair scripts or repair notes
- Weekly reviews
- Notification text
- Export/delete flows

## Access control

Check:

- Auth required?
- Queryset scoped by user?
- Cross-user access tested?
- Object-level permissions present?

## Logging

Reject raw sensitive-content logging.

Allowed logs:

- Object ID
- User ID only if needed and protected
- Event type
- Timestamp
- Non-sensitive status

## Notifications

Notification content should be privacy-preserving by default.

Prefer:
- "You have a follow-up tonight."

Avoid:
- "Ask Morgan about feeling unseen and crying last night."

## Abuse-risk review

Reject features that enable control, surveillance, coercion, public shame, or manipulation.
