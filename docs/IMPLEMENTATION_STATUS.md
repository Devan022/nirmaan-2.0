# Implementation Status

## Completed foundation

- Modular-monolith repository conventions and engineering rules
- Next.js App Router web workspace configuration
- FastAPI, SQLAlchemy, Alembic, Pydantic, and pytest API workspace configuration
- Linting, formatting, test, environment, and documentation conventions
- Implementation-ready architecture, database, API, security, and frontend specifications
- Production-readiness architecture for tenancy, billing/entitlements, public-only advertising, deployment, and GitHub delivery controls
- Shared Tailwind/shadcn-aligned token layer and reusable UI primitives
- Responsive public NIRMAAN website, route-level metadata, and frontend-only accessible forms
- Public Git repository, `develop` integration branch, contribution guide, PR template, and baseline GitHub Actions/Dependabot configuration
- API runtime foundation: pooled SQLAlchemy engine factory, safe liveness/readiness endpoints, CORS/proxy settings, request correlation IDs, structured logs, graceful pool disposal, and production Dockerfile
- Phase 1 database foundation: SQLAlchemy 2.x models, tenant-scoped repository helpers, session transaction dependency, and initial Alembic migration for identity, organization, access, project-scope, audit, outbox, and idempotency tables
- Neon configuration separates the pooled runtime `DATABASE_URL` from direct `MIGRATION_DATABASE_URL`; no Neon connection or migration has been run from this repository
- Deployment, infrastructure, and operations runbooks for Vercel Services, PostgreSQL, private S3-compatible storage, transactional outbox worker, and cost controls
- Vercel Services configuration for Next.js `web` at `/` and FastAPI `api` only through `/api/*`; no Vercel project or deployment has been created or verified

## Not started

- Authentication and authorization
- Remaining domain data models and migrations beyond the Phase 1 identity/tenant foundation
- Product API endpoints and UI screens
- Document storage, evidence, audit history, approvals, notifications, and AI features
- Billing provider adapter, checkout, webhooks, invoices, subscriptions, entitlements, usage metering, and public advertising
- Staging/production infrastructure provisioning, Vercel project/environment setup, worker/daemon deployment, Sentry integration, backups/restore exercises, and security hardening

## Audit — 2026-11-29

### Verified

- Prettier, web ESLint, TypeScript type checking, and the production Next.js 16.4.6 build pass.
- Playwright 1.65.1 installs Chromium locally and all 10 public-site browser tests pass. The CI job uses Ubuntu 24.04, which is supported by this Playwright release.
- Both the production audit (`npm audit --omit=dev --audit-level=high`) and the complete npm audit report no vulnerabilities after the Next.js, React, Playwright, PostCSS-transitive, Sharp-transitive, and ESLint dependency upgrades.
- The production server returns HTTP 200 for `/`, `/about`, `/features`, `/solutions`, `/how-it-works`, `/contact`, `/login`, and `/register`.
- API Ruff lint/format checks and the health test pass; Uvicorn starts and `GET /health` returns `200 {"status":"ok"}`.
- Initial migration `cfa6fb115eb0` has passed upgrade → downgrade → upgrade on an isolated disposable database. API tests include tenant-scope negative checks for organization memberships and projects.
- Root `package-lock.json` and API `uv.lock` exist. Alembic now reads `DATABASE_URL` only from application settings rather than an INI connection string.
- Production settings validation and structured request logging smoke test pass with an explicit database URL and CORS origin. API tests now cover liveness and safe unavailable readiness responses.
- GitHub workflow YAML parses locally; workflows use immutable reviewed action commits and contain no application/deployment secrets.

### Not verified / blocked

- GitHub Actions pull request run 46233454043 passed all configured checks: web quality/build, API quality/tests, Playwright browser tests, production npm audit, and Dependency Review.
- A real Neon/PostgreSQL connection has not been verified because no database credentials or instance have been provisioned. The migration cycle was verified only against an isolated disposable database; no production database behavior is claimed.
- Docker is unavailable in this development environment, so the production API Dockerfile has not been built locally.
- Vercel Services is documented by Vercel as Beta. Its project-level framework setting, Vercel environment variable, actual build, and preview/production deployment have not been verified.

### Findings requiring follow-up

- Branch protection, GitHub Environments, required reviewers, and code scanning settings have not yet been verified. GitHub Dependency Graph, secret scanning, and push protection are enabled.
- Dependabot alerts and security updates are disabled. They are not required for Dependency Review in this public repository, but should be enabled to receive future repository vulnerability alerts and automated security-update pull requests.
- The API now validates `DATABASE_URL` and explicit `CORS_ORIGINS` on production startup; confirm the final host's proxy IP range, pool sizing, and failure/restart policy before deployment.
- `class-variance-authority` is declared but not imported by the current web source. Remove it or adopt it when a component needs variant composition.

## Explicitly unresolved

- Identity provider and enterprise SSO requirements
- Jurisdiction-specific government approval integration and evidence standard
- Object storage provider, malware-scanning provider, and retention/legal-hold policy
- Approval template authoring scope, workflow delegation/escalation policy, and required quorum rules
- Contractual P1/P2/P3 definitions, delay taxonomy, and responsibility adjudication policy
- AI model/provider, data-processing agreement, citation UX, and retention policy
- Billing price/tax/currency, trial/grace/refund authority, invoice jurisdiction, and Enterprise contract policy
- Hosting/provider selection, RPO/RTO, residency, deployment approvals, and production incident ownership
- Advertising network/sponsorship policy, creative review, consent, and third-party tracking approval
- Production host/vendor selection, worker schedule/lease policy, monitoring/Sentry data-processing review, and concrete RPO/RTO targets
