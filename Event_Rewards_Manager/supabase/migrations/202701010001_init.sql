-- Event Tracking initial PostgreSQL/PostGIS schema; execute once in a fresh Supabase project.
CREATE EXTENSION IF NOT EXISTS postgis WITH SCHEMA extensions;
CREATE EXTENSION IF NOT EXISTS pgcrypto WITH SCHEMA extensions;

CREATE TYPE public.profile_role AS ENUM ('student','admin');
CREATE TYPE public.event_status AS ENUM ('draft','published','active','finalizing','completed','canceled');
CREATE TYPE public.attendance_status AS ENUM ('pending','verified','failed','overridden');
CREATE TYPE public.verification_type AS ENUM ('initial','random','final');
CREATE TYPE public.check_status AS ENUM ('pending','passed','failed','needs_review');
CREATE TYPE public.transaction_type AS ENUM ('earned','revoked','restored');
CREATE TYPE public.job_status AS ENUM ('pending','running','completed','failed');

CREATE TABLE public.organizations (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 name text NOT NULL CHECK (length(name) BETWEEN 2 AND 200),
 slug text UNIQUE NOT NULL,
 timezone text NOT NULL DEFAULT 'America/New_York',
 is_active boolean NOT NULL DEFAULT true,
 created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE public.profiles (
 id uuid PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
 organization_id uuid NOT NULL REFERENCES public.organizations(id),
 first_name text NOT NULL DEFAULT '', last_name text NOT NULL DEFAULT '',
 role public.profile_role NOT NULL DEFAULT 'student',
 is_active boolean NOT NULL DEFAULT true,
 created_at timestamptz NOT NULL DEFAULT now(),
 updated_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX profiles_org_idx ON public.profiles(organization_id);

CREATE TABLE public.events (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 organization_id uuid NOT NULL REFERENCES public.organizations(id),
 created_by uuid NOT NULL REFERENCES public.profiles(id),
 name text NOT NULL CHECK (length(name) BETWEEN 3 AND 200),
 description text NOT NULL DEFAULT '', venue_name text NOT NULL,
 address text NOT NULL DEFAULT '',
 geofence extensions.geometry(Polygon,4326) NOT NULL,
 start_time timestamptz NOT NULL, end_time timestamptz NOT NULL,
 random_check_count integer NOT NULL DEFAULT 6 CHECK (random_check_count BETWEEN 0 AND 30),
 min_check_interval_seconds integer NOT NULL DEFAULT 120 CHECK (min_check_interval_seconds >= 1),
 retry_window_seconds integer NOT NULL DEFAULT 60 CHECK (retry_window_seconds BETWEEN 10 AND 180),
 max_gps_accuracy_meters integer NOT NULL DEFAULT 30 CHECK (max_gps_accuracy_meters BETWEEN 5 AND 500),
 status public.event_status NOT NULL DEFAULT 'draft',
 created_at timestamptz NOT NULL DEFAULT now(), updated_at timestamptz NOT NULL DEFAULT now(),
 CONSTRAINT event_min_duration CHECK (end_time >= start_time + interval '15 minutes'),
 CONSTRAINT event_valid_polygon CHECK (extensions.ST_IsValid(geofence) AND NOT extensions.ST_IsEmpty(geofence) AND extensions.ST_Area(geofence) > 0)
);
CREATE INDEX events_org_time_idx ON public.events(organization_id,start_time);
CREATE INDEX events_geofence_gist ON public.events USING gist(geofence);

CREATE TABLE public.attendance_sessions (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 user_id uuid NOT NULL REFERENCES public.profiles(id),
 event_id uuid NOT NULL REFERENCES public.events(id),
 detected_at timestamptz NOT NULL DEFAULT now(),
 status public.attendance_status NOT NULL DEFAULT 'pending',
 finalized_at timestamptz,
 failure_reason text,
 overridden_by uuid REFERENCES public.profiles(id),
 override_reason text,
 created_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE(user_id,event_id),
 CONSTRAINT override_reason_required CHECK (overridden_by IS NULL OR length(trim(coalesce(override_reason,''))) > 0)
);
CREATE INDEX sessions_event_status_idx ON public.attendance_sessions(event_id,status);

CREATE TABLE public.verification_checks (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 attendance_session_id uuid NOT NULL REFERENCES public.attendance_sessions(id) ON DELETE CASCADE,
 check_type public.verification_type NOT NULL,
 scheduled_at timestamptz NOT NULL,
 expires_at timestamptz NOT NULL,
 verified_at timestamptz,
 status public.check_status NOT NULL DEFAULT 'pending',
 accuracy_meters double precision,
 attempt_count integer NOT NULL DEFAULT 0 CHECK (attempt_count >= 0),
 failure_reason text,
 CHECK (expires_at >= scheduled_at)
);
CREATE INDEX checks_session_time_idx ON public.verification_checks(attendance_session_id,scheduled_at);

CREATE TABLE public.location_samples (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 attendance_session_id uuid NOT NULL REFERENCES public.attendance_sessions(id) ON DELETE CASCADE,
 location extensions.geography(Point,4326) NOT NULL,
 accuracy_meters double precision NOT NULL CHECK (accuracy_meters > 0),
 captured_at timestamptz NOT NULL,
 received_at timestamptz NOT NULL DEFAULT now(),
 expires_at timestamptz NOT NULL DEFAULT (now() + interval '7 days')
);
CREATE INDEX location_samples_session_captured_idx ON public.location_samples(attendance_session_id,captured_at);
CREATE INDEX location_samples_expiry_idx ON public.location_samples(expires_at);

CREATE TABLE public.point_transactions (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 user_id uuid NOT NULL REFERENCES public.profiles(id),
 event_id uuid NOT NULL REFERENCES public.events(id),
 attendance_session_id uuid NOT NULL REFERENCES public.attendance_sessions(id),
 amount integer NOT NULL CHECK (amount IN (-1,1)),
 transaction_type public.transaction_type NOT NULL,
 reason text NOT NULL DEFAULT '',
 created_by uuid REFERENCES public.profiles(id),
 idempotency_key text NOT NULL UNIQUE,
 created_at timestamptz NOT NULL DEFAULT now(),
 CHECK ((transaction_type IN ('earned','restored') AND amount=1) OR
        (transaction_type='revoked' AND amount=-1))
);
CREATE UNIQUE INDEX one_earned_point_per_event ON public.point_transactions(user_id,event_id)
 WHERE transaction_type='earned';
CREATE INDEX point_transactions_user_idx ON public.point_transactions(user_id,created_at DESC);

CREATE TABLE public.audit_logs (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 organization_id uuid NOT NULL REFERENCES public.organizations(id),
 actor_id uuid NOT NULL REFERENCES public.profiles(id),
 action text NOT NULL, entity_type text NOT NULL, entity_id uuid NOT NULL,
 previous_value jsonb, new_value jsonb, reason text NOT NULL DEFAULT '',
 created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX audit_org_time_idx ON public.audit_logs(organization_id,created_at DESC);

CREATE TABLE public.scheduled_jobs (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 job_type text NOT NULL,
 payload jsonb NOT NULL DEFAULT '{}'::jsonb,
 run_at timestamptz NOT NULL,
 status public.job_status NOT NULL DEFAULT 'pending',
 attempts integer NOT NULL DEFAULT 0,
 max_attempts integer NOT NULL DEFAULT 5,
 locked_at timestamptz,
 last_error text,
 created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX scheduled_jobs_due_idx ON public.scheduled_jobs(status,run_at);

-- Enforce row security even if future endpoints access tables via PostgREST.
ALTER TABLE public.organizations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.events ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.attendance_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.verification_checks ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.location_samples ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.point_transactions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.audit_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.scheduled_jobs ENABLE ROW LEVEL SECURITY;

-- The API uses its server-only SQL connection; PostgREST is read-only for
-- self profile, own ledger and published events. No direct client writes.
CREATE POLICY profiles_read_own ON public.profiles
 FOR SELECT TO authenticated USING (id = (select auth.uid()));
CREATE POLICY points_read_own ON public.point_transactions
 FOR SELECT TO authenticated USING (user_id = (select auth.uid()));
CREATE POLICY events_read_published ON public.events
 FOR SELECT TO authenticated USING (
  status IN ('published','active','completed') AND organization_id IN (
   SELECT organization_id FROM public.profiles WHERE id=(select auth.uid()) AND is_active
  )
 );
CREATE POLICY sessions_read_own ON public.attendance_sessions
 FOR SELECT TO authenticated USING (user_id = (select auth.uid()));

-- Do not expose worker tasks, future check schedules, raw GPS locations or
-- audit logs to ordinary client roles via the REST API.
