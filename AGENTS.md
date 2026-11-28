# NIRMAAN 2.0 Engineering Rules

## Scope and architecture

- NIRMAAN 2.0 is a modular monolith: one Next.js web application, one FastAPI API, and one PostgreSQL database. Do not introduce microservices without an approved architecture decision record.
- Product code belongs in `apps/web` or `apps/api`. The pre-existing `frontend` and `backend` directories are legacy material and are out of scope unless explicitly migrated.
- Keep domain modules cohesive. Shared cross-cutting concerns belong in clearly named common modules, not circular imports.

## Security and data handling

- Never commit credentials, tokens, production data, private keys, or `.env` files. Use documented environment variables only.
- Authenticate every non-public API endpoint and authorize against organization and project scope. Enforce tenant isolation in queries, not only in the UI.
- Treat audit records and document versions as append-only. Do not silently mutate historical governance data.
- Validate all external input with Pydantic; use parameterized SQLAlchemy queries and safe file handling.

## API and database

- REST endpoints are versioned under `/api/v1`; update OpenAPI-facing schemas and `docs/API_SPEC.md` when contracts change.
- Use SQLAlchemy 2.x typed mappings and Alembic migrations. Never alter production schema manually or revise an applied migration.
- Store timestamps as timezone-aware UTC values. Use UUID primary keys unless a documented exception is approved.

## Quality gates

- TypeScript must remain strict. Keep React Server Components as the default; use client components only when browser state is necessary.
- Python code is formatted and linted with Ruff; web code uses ESLint and Prettier.
- Add or update focused tests for behavior changes. Run the relevant lint, typecheck, and test commands before handoff.
- Keep documentation and `IMPLEMENTATION_STATUS.md` aligned with delivered work; do not mark planned work as implemented.

## Change discipline

- Prefer small, reviewable changes. Do not overwrite or delete existing user work without inspecting it and confirming scope.
- Do not add business features, mock production workflows, or speculative dependencies without a tracked requirement.
- Record consequential technical decisions in `DECISIONS.md` or an ADR when introduced.
