# Implementation Status

## Completed foundation

- Modular-monolith repository conventions and engineering rules
- Next.js App Router web workspace configuration
- FastAPI, SQLAlchemy, Alembic, Pydantic, and pytest API workspace configuration
- Linting, formatting, test, environment, and documentation conventions
- Implementation-ready architecture, database, API, security, and frontend specifications
- Shared Tailwind/shadcn-aligned token layer and reusable UI primitives
- Responsive public NIRMAAN website, route-level metadata, and frontend-only accessible forms

## Not started

- Authentication and authorization
- Domain data model and migrations
- Product API endpoints and UI screens
- Document storage, evidence, audit history, approvals, notifications, and AI features
- CI/CD, containerization, deployment, observability, and security hardening

## Audit — 2026-11-28

### Verified

- Prettier, web ESLint, TypeScript type checking, and the production Next.js build pass.
- The production server returns HTTP 200 for `/`, `/about`, `/features`, `/solutions`, `/how-it-works`, `/contact`, `/login`, and `/register`.
- API Ruff lint/format checks and the health test pass; Uvicorn starts and `GET /health` returns `200 {"status":"ok"}`.
- Root `package-lock.json` and API `uv.lock` exist. Alembic now reads `DATABASE_URL` only from application settings rather than an INI connection string.

### Not verified / blocked

- The 10 Playwright public-site tests are discovered but cannot run because the local Chromium executable for Playwright is not installed. This is an environment dependency, not a test assertion failure.
- PostgreSQL connectivity, Alembic upgrade against a database, and database-backed API behavior are not verified: no `apps/api/.env` or local PostgreSQL service is configured, and the domain schema/migrations are intentionally not implemented.

### Findings requiring follow-up

- This workspace is not a Git repository, so secret-ignore behavior and change history cannot be verified through Git.
- `npm audit --omit=dev` reports five transitive vulnerabilities (four high, one moderate) through Playwright, Next/PostCSS, and Sharp. Remediation includes a Next.js major upgrade; review and upgrade deliberately rather than forcing it.
- `apps/api/app/main.py` does not load `Settings`, so the health-only API can start without `DATABASE_URL` even though importing `app.config` correctly fails without it. Decide whether all environments must fail fast on missing database configuration before adding API modules.
- `class-variance-authority` is declared but not imported by the current web source. Remove it or adopt it when a component needs variant composition.

## Explicitly unresolved

- Identity provider and enterprise SSO requirements
- Jurisdiction-specific government approval integration and evidence standard
- Object storage provider, malware-scanning provider, and retention/legal-hold policy
- Approval template authoring scope, workflow delegation/escalation policy, and required quorum rules
- Contractual P1/P2/P3 definitions, delay taxonomy, and responsibility adjudication policy
- AI model/provider, data-processing agreement, citation UX, and retention policy
