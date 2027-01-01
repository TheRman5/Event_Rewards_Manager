# Backend API (initial scaffold)

## Available

- `GET /health`: health check, public.
- `GET /api/v1/events`: published active/upcoming events from database; authenticated.
- `GET /api/v1/points/balance`: ledger sum for current user; authenticated.
- `POST /api/v1/attendance/location`: accepts `{event_id, latitude, longitude, accuracy_meters, captured_at}` and stores a sample only if an attendance session already exists. **Does not award a point or count as a passed check yet.** Authenticated.
- `GET /api/v1/admin/events`: events for administrator's organization; admin only.
- `POST /api/v1/admin/events`: create draft with RFC7946-style GeoJSON Polygon coordinates, ISO UTC start/end, and checks. Admin only.

## Planned

- `/api/v1/attendance/detect`, active/history endpoints; secure session activation.
- Server-only randomized schedule creation on session activation.
- Worker to match samples against secret checks with retry policy.
- Event publishing/canceling/extending and admin override with audit.
- Attendance reports, profile/account deletion, location retention.

Bearer token: `Authorization: Bearer <Supabase access JWT>`. Backend validates signature, issuer and audience. Configure CORS for known origin. No insecure dev bypass in the running backend.
