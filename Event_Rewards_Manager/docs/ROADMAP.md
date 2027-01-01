# Roadmap and deliverables

## Milestone 1: Scaffold (this commit)

- Monorepo; WSL setup, docs, env templates; FastAPI backend; Expo mobile UI; Next.js admin UI.
- Supabase/PostGIS migration, minimal API, schedule generator, location persistence and unit tests.

## Milestone 2: Location feasibility proof (must pass before remaining UI)

- Native development builds on real iOS and Android devices.
- Explicit background permissions; OS circle-to-PostGIS polygon entry detection.
- Locked-screen, battery restrictions, force-close and offline behavior; document fallback and appeal path.

## Milestone 3: Attendance engine

- Automatic secure session activation; secret personalized check schedules; retry-window and sampling policy.
- Worker matching and evaluation, eventual event finalization.
- Idempotent one-point award, revocation audit and reliable cleanup.

## Milestone 4: Admin and mobile UX

- Interactive Leaflet-Geoman polygon editing, event publishing, attendees, reports and overrides.
- Event details, background status/consent, participation history and point transactions.

## Milestone 5: Release

- Security/privacy review, load tests at 1,000 attendees, CI, 10–25 participant pilot, staged rollout.
