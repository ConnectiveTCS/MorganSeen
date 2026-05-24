---
name: seen-domain-modelling
description: Use when designing or modifying Seen domain models, workflows, user stories, or feature slices involving partner profiles, emotional needs, silent burdens, check-ins, follow-ups, presence sessions, repair moments, or weekly reviews.
license: MIT
---

# Seen Domain Modelling Skill

When working on Seen domain features, use this workflow:

## 1. Classify the feature

Map the feature to one or more product verbs:

- Notice
- Ask
- Listen
- Remember
- Repair

If the feature maps to none, challenge it.

## 2. Identify the entity

Prefer these domain objects:

- PartnerProfile
- EmotionalNeed
- SilentBurden
- CheckIn
- FollowUp
- PresenceSession
- RepairMoment
- WeeklyReview
- NotificationPreference

## 3. Define the minimum data

Do not over-collect. Store only what supports the user action.

For every field, ask:

- Why do we need this?
- Is it sensitive?
- Should it be included in export?
- Should it be deleted on account deletion?
- Can it appear in notifications?

## 4. Define acceptance criteria

Include:

- Authenticated user can create/read/update/delete their own object.
- Other users cannot access it.
- Empty state exists.
- Validation prevents unsafe or useless records.
- Sensitive content is not logged.

## 5. Avoid dangerous patterns

Do not add relationship scores, partner mood ratings, surveillance, public sharing, or therapy claims.
