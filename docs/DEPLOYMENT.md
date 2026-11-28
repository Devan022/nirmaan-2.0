# Deployment Architecture

## Target topology

NIRMAAN remains a modular monolith deployed as separately scalable runtime roles:

```text
Internet → Vercel (Next.js public web and authenticated UI)
                 → Python hosting (FastAPI /api/v1 and webhook ingress)
                 → managed PostgreSQL
                 → private S3-compatible object storage
                 → same-codebase worker process (outbox jobs)
                 → transactional email, error monitoring, approved external processors
```

Vercel is the recommended Next.js host. FastAPI runs on separate managed Python/container hosting behind TLS and a private database/object-storage network policy. PostgreSQL is managed with point-in-time recovery. Object storage uses private buckets, encryption, lifecycle rules, quarantine/final prefixes, and narrowly scoped signed access. The worker is a separate process of the API codebase, not a microservice.

## Web deployment on Vercel

Configure the Vercel project with repository root directory `apps/web`, framework **Next.js**, and the root `package-lock.json`. `apps/web/vercel.json` runs `npm ci` and `npm run build:web` from the repository root so npm workspaces and the lockfile remain authoritative. Configure Vercel's Git integration for preview deployments on pull requests and production deployment only from `main`; no Vercel deployment has been created or verified by this repository.

Set `NEXT_PUBLIC_API_BASE_URL` to the environment-specific public API base URL. It is intentionally browser-visible and must contain no credential. Configure private API, storage, identity, monitoring, payment, and email values only in their respective server-side host secret stores, never in Vercel public variables.

## API deployment on separate Python hosting

Build `apps/api/Dockerfile` with the `apps/api` directory as the build context. It uses the locked `uv.lock`, runs as a non-root user, and keeps no persistent project bytes in its filesystem. The production startup command is:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Provide `PORT` from the host where required. `GET /health` is a process liveness probe; `GET /readyz` checks the configured PostgreSQL connection and returns only `ready` or `unavailable`. Configure platform health checks to use `/health` for restart decisions and `/readyz` for traffic readiness. Run Alembic as a one-off release job before compatible application code, not in every web worker startup.

The API reads allowlisted CORS origins, trusted proxy IPs, database pool controls, and log level from environment settings. Production startup rejects a missing `DATABASE_URL` or `CORS_ORIGINS`; proxy headers are trusted only when `TRUSTED_PROXY_IPS` is explicit. See `apps/api/.env.example` for variable names, never values.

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

The managed PostgreSQL vendor, Python host, S3-compatible provider, worker runner/scheduling mechanism, transactional email provider, monitoring vendor, WAF/CDN policy, backup targets, and regional topology have not been selected. Select them through a security, availability, data-residency, and cost review; this document does not imply live infrastructure exists.
