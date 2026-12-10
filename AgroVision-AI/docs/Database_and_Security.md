# Database and security

## Local mode

SQLite is the no-account development option. SQLAlchemy creates two tables on startup. Foreign keys are enabled on every connection. `visitors` contains a token hash and expiry, while `detections` contains UUID, owner hash, timestamp, structured results and advice history. Deleting expired visitor records cascades their observations. Expiry cleanup occurs when a new session is created; a scheduled SQL cleanup may be added on hosted infrastructure.

No original image is persisted. Reports contain dimensions, boxes and image hash so findings remain interpretable without retaining photos. A user may download JSON and print the visible detection page to PDF. The system stores up to the latest 20 advice turns per observation.

## Supabase mode

1. Create a free Supabase project. Store its database password privately.
2. Open SQL Editor and run `database/schema.sql` once. This creates tables, indexes, a dedicated `agrovision_app` role and policies. Do not rerun it blindly against existing data.
3. In a separate private SQL Editor query, set a generated password on that role using the commented example. Never commit the resulting query.
4. Open Connect, choose the session pooler for an IPv4-compatible connection, and adapt the username to the dedicated role (commonly `agrovision_app.PROJECT_REF`). URL-encode special password characters. Use `postgresql+psycopg://...:5432/postgres?sslmode=require`.
5. Save it as backend `DATABASE_URL`. Use the dedicated role, not postgres/service-role credentials. Restart and verify `/health`.
6. Confirm `current_user` is the dedicated role. Verify reads without `app.owner` cannot see detections, and reads with one owner cannot see a second owner. Use two browser profiles for the HTTP isolation test.

Every protected operation validates the session token hash, then queries records with an explicit owner predicate. PostgreSQL transactions also set `app.owner` using a bound parameter; RLS enforces the matching owner. The setting is local to the transaction so pooled connections do not carry it forward. Supabase anon/authenticated roles receive no table privileges. The browser never connects directly to the database.

This is private anonymous session access, not an account login system. A copied token grants access to its records, so treat it like a password. localStorage is vulnerable to successful same-origin script injection; the UI escapes rendered text and does not inject model HTML. Clearing storage or session expiry loses access. Cross-device recovery is intentionally not advertised. Use Supabase Auth and stronger session recovery if the product evolves beyond a capstone.

## Operational controls

Restrict CORS to exact deployed frontend origins. Use HTTPS in production. Keep secrets in hosting secret stores. Avoid logging request bodies, API keys, bearer tokens or full database URLs. Uploads are limited by bytes, decoded pixels and format. Single-model inference uses two CPU threads and a nonblocking lock. User/global advisor limits reduce free-tier abuse but are not a substitute for a provider billing cap.

The included single-worker limiter is memory-local and resets after restart. History filtering and analytics load a session's records in memory, suitable for a small capstone; larger deployments should move aggregation/filtering into indexed SQL and add retention/record-count limits. The app does not claim enterprise security, anonymization of arbitrary user-entered questions, or completed external penetration testing.
