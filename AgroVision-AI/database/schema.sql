-- Run once in Supabase SQL Editor as the project administrator.
-- Set the login password separately; never commit it to this file.
BEGIN;
CREATE ROLE agrovision_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
CREATE TABLE public.visitors (
    token_hash varchar(64) PRIMARY KEY,
    expires_at double precision NOT NULL
);
CREATE TABLE public.detections (
    id varchar(36) PRIMARY KEY,
    owner varchar(64) NOT NULL REFERENCES public.visitors(token_hash) ON DELETE CASCADE,
    created_at varchar(40) NOT NULL,
    result json NOT NULL,
    advisories json NOT NULL DEFAULT '[]'::json
);
CREATE INDEX detections_owner_created ON public.detections(owner, created_at DESC);
ALTER TABLE public.visitors ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.detections ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.detections FORCE ROW LEVEL SECURITY;
REVOKE ALL ON public.visitors, public.detections FROM PUBLIC, anon, authenticated;
GRANT USAGE ON SCHEMA public TO agrovision_app;
GRANT SELECT, INSERT, DELETE ON public.visitors TO agrovision_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON public.detections TO agrovision_app;
CREATE POLICY backend_sessions ON public.visitors FOR ALL TO agrovision_app USING (true) WITH CHECK (true);
CREATE POLICY private_detections ON public.detections FOR ALL TO agrovision_app
    USING (owner = current_setting('app.owner', true))
    WITH CHECK (owner = current_setting('app.owner', true));
COMMIT;
-- In a PRIVATE SQL editor execution, set a generated strong password:
-- ALTER ROLE agrovision_app PASSWORD 'your-generated-password';
-- Use this role in DATABASE_URL, never the postgres owner or a service-role key.
-- Verify: SELECT current_user; SHOW row_security; must be agrovision_app and on.
