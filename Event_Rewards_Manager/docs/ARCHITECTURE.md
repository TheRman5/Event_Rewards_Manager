# Architecture

## Components

1. **Expo React Native mobile:** Supabase Auth, event list, point balance, future native OS geofence and TaskManager. Foreground-only `reportCurrentLocation()` is implemented as a safe early integration.
2. **Next.js admin:** browser Supabase Auth session; form sends bearer-token-protected requests to FastAPI.
3. **FastAPI backend:** verifies Supabase JWTs (JWKS and audience), role/organization, validates event geometry, schedules checks and verifies submitted samples using PostGIS.
4. **PostgreSQL/PostGIS:** source of truth for events, profiles, attendance, checks, location data, point ledger and audit.
5. **Future worker:** leases scheduled jobs using `FOR UPDATE SKIP LOCKED`, evaluates checks at deadlines, finalizes sessions and awards points atomically.

## Trust boundaries

Mobile/browser clients are **untrusted**. Do not accept a client-provided `passed` status, event points, role, or schedule. Verify JWTs at backend. Do not expose the Postgres credentials or service keys to clients. Location spoofing and device-time tampering require further defenses.

## Automatic polygon entry (planned)

- Native Expo geofencing only supports circles. Register a *covering circle* to wake app; request a real sample when permitted and verify against the exact event polygon server-side. Covering-circle entry alone must not create a verified session.
- Native geofences may not fire if permissions, location services, battery policy or OS constraints prevent execution. Therefore automatic attendance is a best-effort capability and needs a documented exception policy.
- Keep locations restricted to event windows, opt-in permission, and delete raw samples promptly.

## Verification semantics

Schedule the two boundary checks and `N` per-attendee random checks, generated from a cryptographic RNG and stored only on backend. Sample evaluation uses actual `received_at` server timestamp and recorded `captured_at`; device timestamps are not trusted by themselves. A sample with insufficient accuracy cannot pass automatically. A reliable outside-boundary sample does not qualify for retry. Finalization requires all checks marked passed. This starter ships the schedule generator and PostGIS sample evaluator, but not automated check matching, mobile background collection, or completion worker.

## Scaling

Batch location uploads where possible, index geospatial columns with GiST, index jobs by due timestamp, and load-test 1,000 concurrent users. Store raw samples temporarily and separate them from permanent pass/fail check records.
