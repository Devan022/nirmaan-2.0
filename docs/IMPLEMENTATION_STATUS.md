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
- Neon runtime configuration separates pooled `DATABASE_URL` from direct `MIGRATION_DATABASE_URL`; both are stored as sensitive Vercel Preview-only variables
- Auth0 development Regular Web Application `NIRMAAN Development Web` is configured with authorization-code grant and exact localhost/Preview callback and logout URLs. Phase 2 OIDC implementation provides PKCE login transactions, Auth0 ID-token/JWKS verification, opaque hashed server-side sessions, CSRF protection, and frontend login/logout wiring; Phase 2.1 adds multi-tab transaction handling, secure Preview-cookie rules, no-store session responses, CORS CSRF-header support, and local RSA/JWKS tests. A real provider login and Neon migration execution remain unverified.
- Neon development database `nirmaan-dev` provisioned in AWS Singapore (PostgreSQL 17); initial identity schema revision `cfa6fb115eb0` applied and verified on the `development` branch
- Vercel Services project configured for Next.js `web` at `/` and FastAPI `api` through `/api/*`; current Neon-configured Preview deployment reached Ready
- Deployment, infrastructure, and operations runbooks for Vercel Services, PostgreSQL, private S3-compatible storage, transactional outbox worker, and cost controls

## Not started

- Authentication and authorization
- Remaining domain data models and migrations beyond the Phase 1 identity/tenant foundation
- Product API endpoints and UI screens
- Document storage, evidence, audit history, approvals, notifications, and AI features
- Billing provider adapter, checkout, webhooks, invoices, subscriptions, entitlements, usage metering, and public advertising
- Production database provisioning/configuration, worker/daemon deployment, Sentry integration, backups/restore exercises, and final security hardening

## Audit — 2026-11-29

### Verified

- Prettier, web ESLint, TypeScript type checking, and the production Next.js 16.4.6 build pass.
- Playwright 1.65.1 installs Chromium locally and all 10 public-site browser tests pass. The CI job uses Ubuntu 24.04, which is supported by this Playwright release.
- Both the production audit (`npm audit --omit=dev --audit-level=high`) and the complete npm audit report no vulnerabilities after the Next.js, React, Playwright, PostCSS-transitive, Sharp-transitive, and ESLint dependency upgrades.
- The production server returns HTTP 200 for `/`, `/about`, `/features`, `/solutions`, `/how-it-works`, `/contact`, `/login`, and `/register`.
- API Ruff lint/format checks and health tests pass; Uvicorn starts and `GET /health` returns `200 {"status":"ok"}`.
- Initial migration `cfa6fb115eb0` passed upgrade → downgrade → upgrade on an isolated disposable database.
- The same initial identity schema revision `cfa6fb115eb0` is now applied to the Neon `nirmaan-dev` development branch. The Neon database reports 19 tables including `alembic_version`, and the `nirmaan_app` role successfully queried PostgreSQL 17.12.
- GitHub PR #12 (Neon runtime/migration URL configuration) was merged to `main` as `031503268926326cbf57be245dfb836704208ede`; all five CI jobs passed on its final commit.
- Vercel Preview-only sensitive variables `DATABASE_URL` (pooled) and `MIGRATION_DATABASE_URL` (direct) were created. Production and Development targets were not changed.
- A new Preview deployment for `feature/neon-database-configuration` reached Vercel state `READY`.
- Through the authenticated Vercel deployment-access connector, Preview `/api/health` returned HTTP 200 `{"status":"ok"}` and `/api/readyz` returned HTTP 200 `{"status":"ready"}`. This confirms the deployed FastAPI runtime can reach Neon using the pooled runtime URL.
- The current `main` Production deployment returned HTTP 200 from `/api/health`. Production database readiness has not been enabled or claimed.

### Not verified / blocked

- The Neon schema was applied using Neon's staged database-migration workflow after validating the generated DDL on a disposable branch. The resulting 19-table schema and Alembic revision were verified in Neon. The Alembic CLI itself has not yet been executed against Neon.
- Docker is unavailable in this development environment, so the production API Dockerfile has not been built locally.
- The Vercel project remains on the Hobby plan; confirm plan limits, deployment protection, and preview workflow requirements before inviting external testers.

### Findings requiring follow-up

- Branch protection, GitHub Environments, required reviewers, and code scanning settings have not yet been verified. GitHub Dependency Graph, secret scanning, and push protection are enabled.
- Dependabot alerts and security updates are disabled. They are not required for Dependency Review in this public repository, but should be enabled to receive future repository vulnerability alerts and automated security-update pull requests.
- The API now validates `DATABASE_URL` and explicit `CORS_ORIGINS` on production startup; confirm the final host's proxy IP range, pool sizing, and failure/restart policy before production deployment.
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
