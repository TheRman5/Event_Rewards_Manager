# Event Tracking requirements v1.0

## Confirmed product decisions

- University students, email registration unrestricted by domain.
- iOS and Android mobile app; separate admin web dashboard.
- Automatic attendance initiation on **actual entry** into an event's custom polygon, subject to native OS location restrictions. The current starter does not implement automatic background initiation.
- Admin configures name, description, location polygon, start, duration, and randomized checks.
- Required verification window begins 2 minutes after the event begins and ends 5 minutes before it ends. A required check at each boundary plus per-user randomized checks.
- Each student receives different server-private check times.
- One point after event completion only when all checks pass (or a logged admin override). One award maximum per user/event.
- Short retry windows for poor GPS accuracy/network outages, without excusing a known reliable outside-boundary sample.
- Custom polygon geofences (not circle-based award eligibility).
- Admin overrides require reason and immutable audit record. One organization initially, data model prepares for more.
- 100–1,000 initial users; point redemption purpose undecided.

## Proposed defaults requiring field validation

- Six random checks per attendee, 60-second retry, target 30m maximum accuracy, 30-second sampling target.
- Minimum event length 15 minutes, 2-minute minimum check spacing (reduce count or reject if impossible).
- Raw location data retained at most 7 days pending policy review.
- User cannot view private future check schedule.

## Acceptance scenarios

1. Student signs in, sees active/upcoming events and a transaction-derived point bank.
2. Admin signs in and can create a valid event, including polygon (editor to follow).
3. Mobile native geofence wakes app if OS permits, submits a GPS sample, and backend validates against exact polygon (planned, not in starter).
4. Initial, random and final checks are independently validated server-side, with retries for unavailable/poor-accuracy readings (integration pending).
5. Worker finalizes event exactly once and awards 1 point per passing attendance session, with idempotency guarantees (planned).
6. Admin can override with reason and audit trail (planned).
7. Application restricts location collection to valid time windows and consent; deletion and privacy controls included before pilot.

## Out of scope for MVP

Redemption, leaderboards, payments, AI, multi-tenant administration UI, university SSO, and marketing analytics.
