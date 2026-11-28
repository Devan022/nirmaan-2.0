# NIRMAAN 2.0

Production-grade construction governance SaaS for owners, architects, authorities, PMCs, contractors, and engineers. This repository is a modular monolith: a Next.js web app, FastAPI API, and PostgreSQL database.

## Repository layout

```text
apps/
  web/                 Next.js App Router client
  api/                 FastAPI application and Alembic migrations
docs/                  Product, architecture, API, security, and design records
tests/e2e/             Cross-application Playwright tests (added with flows)
```

The pre-existing top-level `frontend/` and `backend/` folders are legacy material. New work must use `apps/` until an explicit migration is approved.

## Prerequisites

- Node.js 22.x–26.x and npm 10.x–11.x
- Python 3.12+
- PostgreSQL 16+ (required when database-backed work begins)
- [uv](https://docs.astral.sh/uv/) for locked Python dependency management

## Local setup

```bash
cp apps/web/.env.example apps/web/.env.local
cp apps/api/.env.example apps/api/.env
npm install
cd apps/api && uv sync --all-groups
```

Start each application in a separate terminal:

```bash
npm run dev:web
cd apps/api && uv run uvicorn app.main:app --reload --port 8000
```

Web: `http://localhost:3000`; API docs: `http://localhost:8000/docs`.

## Quality commands

```bash
npm run lint:web
npm run format
cd apps/api && uv run ruff check . && uv run ruff format --check .
cd apps/api && uv run pytest
npm run test:e2e
```

Run `uv lock` after an intentional backend dependency change and commit `apps/api/uv.lock`. Run `npm install` after web dependency changes and commit the root `package-lock.json`.

See `AGENTS.md` for permanent engineering rules and `docs/IMPLEMENTATION_STATUS.md` for the current delivery boundary.

## Architecture records

- `docs/PRODUCT_SPEC.md` — product boundary and commercial scope
- `docs/ARCHITECTURE.md` and `docs/DATABASE_SCHEMA.md` — modular-monolith and data design
- `docs/API_SPEC.md` and `docs/SECURITY.md` — API and security contract
- `docs/BILLING_SPEC.md` and `docs/MONETIZATION_SPEC.md` — proposed billing, entitlements, and public advertising boundary
- `docs/DEPLOYMENT.md` and `docs/GITHUB_WORKFLOW.md` — proposed production topology and delivery controls
