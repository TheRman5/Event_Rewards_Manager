# Database

Initial schema: `supabase/migrations/202701010001_init.sql`. All tables are in `public` with RLS enabled and no direct untrusted-client writes to attendance, points, locations or audit. Backend uses a server-only PostgreSQL connection with a least-privilege role.

## Entities

- `organizations`: university identity, timezone.
- `profiles`: Supabase Auth users with organization and role.
- `events`: PostGIS `geometry(Polygon, 4326)`, start/end, check count, status, config.
- `attendance_sessions`: one per student/event, status and override details.
- `verification_checks`: individual secret checks, their deadlines and outcomes.
- `location_samples`: temporary coordinates and accuracy.
- `point_transactions`: append-only point ledger with idempotency constraints and one earned reward per attendee/event.
- `audit_logs`: administrator actions with mandatory reason for overrides.
- `scheduled_jobs`: future reliable worker queue.

All timestamps are `timestamptz` in UTC; display event times using organization timezone.

## Migration process

Apply the initial SQL with the Supabase SQL editor to a new development project. It requires access to create extensions, triggers and policies. Do not rerun it blindly against an existing schema. Future changes use ordered SQL migrations. Never disable RLS to fix authorization problems.

## Future hardening

Provision a dedicated minimal-privilege backend role and automatic retention/cleanup job. Protect migration credentials. Auth profile creation must be initiated through a controlled backend onboarding flow or trusted trigger (not through arbitrary public table inserts).
