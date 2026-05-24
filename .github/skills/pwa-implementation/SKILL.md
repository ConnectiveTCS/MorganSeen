---
name: pwa-implementation
description: Use when implementing the React/Vite Progressive Web App shell, manifest, service worker, offline fallback, installability, or caching strategy.
license: MIT
---

# PWA Implementation Skill

## Required pieces

- `manifest.webmanifest`
- App name and short name
- Theme color and background color
- Icons
- Service worker registration
- Offline fallback route/page
- Safe caching strategy

## Sensitive-data rule

Do not cache sensitive API responses unless there is an explicit privacy design. Relationship notes, partner data, check-ins, repair moments, and follow-ups are sensitive.

## UX rules

- App must be usable on mobile first.
- Dashboard should show one primary action.
- Offline fallback should be calm and clear.
- Do not show raw sensitive content in push notifications unless user explicitly enabled detailed notifications.

## Acceptance criteria

- App can be installed.
- Reload works.
- Offline fallback appears when offline.
- Static assets cache.
- Sensitive API data is not blindly cached.
