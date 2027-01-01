# Local WSL development

1. Install Node.js 22+, Python 3.12+, Git. Clone `https://github.com/TheRman5/Event_Rewards_Manager.git` in your WSL home directory.
2. Create a Supabase development project. In SQL Editor, apply `supabase/migrations/202701010001_init.sql` once to a clean project. Enable email/password signup in Supabase Auth. Before using the app, provision an organization row and an admin profile *through a trusted SQL console* (not by client self-promotion).
3. Backend: `cd backend && python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && cp ../.env.example .env && uvicorn app.main:app --reload`.
4. Set backend `DATABASE_URL` with TLS-appropriate parameters and `SUPABASE_URL` for JWT verification. Use valid Supabase provider-issued tokens; avoid a custom signing secret in your client.
5. Admin: `cd apps/admin && npm install && cp .env.example .env.local && npm run dev`. Configure public keys and backend URL.
6. Mobile: `cd apps/mobile && npm install && cp .env.example .env && npx expo start`. Replace localhost API URL with a device-reachable host or secure tunnel.
7. Backend tests: `cd backend && pytest -q`. No live database needed for unit tests.
8. Physical device background testing requires Expo EAS development builds and native permissions. This codebase currently reports *foreground* readings only.

## Bootstrap an admin for development

After a student has registered through Supabase Auth, use a trusted SQL console to create the organization and profile with matching auth UUID. Example (replace UUIDs, do not embed real passwords):

```sql
INSERT INTO public.organizations (name, slug) VALUES ('Example University','example-university') RETURNING id;
INSERT INTO public.profiles (id, organization_id, role, first_name)
VALUES ('REPLACE_AUTH_USER_UUID', 'REPLACE_ORG_UUID', 'admin', 'Admin');
```

Student profiles need trusted onboarding as well. The current starter does not automatically provision them, so registration can succeed before event data becomes available.
