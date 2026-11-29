# Deployment Architecture

## Target topology

NIRMAAN remains a modular monolith deployed as separately scalable runtime roles:

```text
Internet → Vercel Services project
                 ├→ Next.js `web` service at `/`
                 └→ FastAPI `api` service at `/api/*`
                           ├→ managed PostgreSQL
                           ├→ private S3-compatible object storage
                           ├→ separate worker/daemon target (outbox jobs, not yet deployed)
                           └→ transactional email, error monitoring, approved external processors
```

Vercel Services is the request-serving deployment model for the Next.js web application and FastAPI API. The services share one deployment and public domain; the API is exposed only through the `/api/*` top-level rewrite. The development PostgreSQL database currently runs on Neon in AWS Singapore. A separate production database, point-in-time recovery policy, and restore exercise have not been provisioned. Object storage uses private buckets, encryption, lifecycle rules, quarantine/final prefixes, and narrowly scoped signed access as the target design. The outbox worker remains a separate process/daemon of the same codebase, not a microservice; it is not configured by the current Vercel Services deployment.

## Vercel Services deployment

Configure one Vercel project at repository root with its framework set to **Services**. Root `vercel.json` defines `web` (`apps/web`, Next.js) and `api` (`apps/api`, FastAPI via `app.main:app`), preserving the existing workspace-aware `npm ci` and `npm run build:web` commands inside `web`. The ordered rewrites send `/api/(.*)` to `api` and every other path to `web`. Vercel Services preserves the `/api` prefix when it reaches FastAPI; `/api/health` and `/api/readyz` are safe public aliases for the existing local health endpoints.

Set `NEXT_PUBLIC_API_BASE_URL=/api/v1` in Vercel Project Environment Variables for Preview and Production. It is intentionally browser-visible and must contain no credential. The checked-in web environment example retains its localhost API value so independent local development continues to work. Configure private API, storage, identity, monitoring, payment, and email values only in their respective server-side host secret stores, never in Vercel public variables. Vercel is connected to the `Devan022/nirmaan-2.0` repository. The `main` branch has a Ready Production deployment, and pull-request branches create Preview deployments. A Neon-configured Preview deployment has passed `/api/health` and `/api/readyz` smoke tests. Neon secrets are scoped only to Preview; Production and Development database variables have not been configured.

## FastAPI runtime and background processing

Vercel discovers the supported `app/main.py` FastAPI entrypoint; root `vercel.json` makes that resolution explicit as `app.main:app`. Vercel runs the API as a function, so do not use the Dockerfile or Uvicorn command for this Vercel API service. The existing Dockerfile remains available for a future outbox worker/daemon or an approved alternate host and uses locked `uv` dependencies, a non-root user, and no persistent project files. Its production command is:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

`GET /api/health` is the public liveness probe; `GET /api/readyz` checks the configured PostgreSQL connection and returns only `ready` or `unavailable`. Local/container routes `/health` and `/readyz` remain unchanged. Run Alembic as a one-off release task before compatible application code, not in a function invocation. Background outbox execution must use an approved Vercel daemon/queue design or separate worker host before that module is implemented; a request-serving service must not poll continuously.

The API reads allowlisted CORS origins, trusted proxy IPs, database pool controls, and log level from environment settings. Set `DATABASE_URL` to Neon's **pooled** connection string for the running API and `MIGRATION_DATABASE_URL` to Neon's **direct** connection string for Alembic release tasks. In the Neon console, select the `nirmaan` database and `nirmaan_app` role, copy each respective connection string, change its scheme to `postgresql+psycopg`, and retain `sslmode=require`. Store both only as server-side environment secrets. Production startup rejects a missing `DATABASE_URL` or `CORS_ORIGINS`; Alembic rejects a missing `MIGRATION_DATABASE_URL`. Proxy headers are trusted only when `TRUSTED_PROXY_IPS` is explicit.

## Environments

Development, staging, and production have separate databases, buckets, provider accounts/keys, domains, and secret scopes. Development uses local `.env` files copied from examples; staging is the integration environment for migrations, webhook sandbox, and deployment rehearsal; production receives only reviewed, green artifacts. Production data never enters development or staging.

Required configuration is supplied through each platform's secret manager: database URL, OIDC configuration, object-storage credentials, allowed origins, email provider credentials, error-monitoring DSN, AI/provider configuration, and payment/webhook secrets once implemented. Browser-exposed variables must be deliberately prefixed and must contain no secrets. See `SECURITY.md` for handling rules.

## Release procedure

1. Merge reviewed change to `develop`; CI and staging deployment/rehearsal must be green.
2. Promote a reviewed release commit from `develop` to `main` through a pull request.
3. Apply backward-compatible database migrations before or with the application release; do not edit applied migrations.
4. Deploy the web application, API, and worker from the same approved source revision where their contracts change.
5. Run smoke checks for health, version, authentication boundary, migration state, queue/outbox processing, and error monitoring. Roll back application code only when database compatibility permits it.

No environment automatically deploys unreviewed pull-request code to production. Deployment credentials are environment-scoped GitHub/Vercel/hosting secrets, never repository variables or committed files.

## Reliability baseline

Configure health/readiness endpoints, structured logs with request IDs, error monitoring, uptime checks, alerting, database backups/PITR, encrypted periodic restore tests, object-storage lifecycle verification, and outbox queue lag/dead-letter alerts. Define RPO, RTO, on-call ownership, maintenance windows, incident process, retention/legal hold, and regional/data-residency requirements before production launch.

The API currently emits structured JSON request logs and returns a validated `X-Request-ID`; it has an environment hook for future monitoring configuration but no Sentry SDK, release tracking, or monitoring account is configured. Never include request bodies, authorization headers, document content, evidence metadata, access tokens, or raw external payloads in logs or monitoring events.

## Open provider decisions

Neon is selected for the development PostgreSQL database. The production PostgreSQL provider and recovery plan, S3-compatible provider, worker runner/scheduling mechanism, transactional email provider, monitoring vendor, WAF/CDN policy, backup targets, and production regional topology have not been selected. Select them through a security, availability, data-residency, and cost review; this document does not imply live infrastructure exists.
