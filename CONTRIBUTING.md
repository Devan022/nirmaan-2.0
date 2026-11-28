# Contributing to NIRMAAN 2.0

## Branches and pull requests

Create `feature/<short-description>` branches from `develop` for product or infrastructure work and `fix/<short-description>` branches from `develop` for defects. `main` is production-only; do not commit directly to it. Open a pull request into `develop`, use the repository template, obtain review, and wait for required CI checks. Production promotion is a separate reviewed pull request from `develop` to `main`.

Do not force-push shared branches, rewrite history after review without discussion, commit `.env` files, or add unrelated legacy folders. Follow `AGENTS.md`; update architecture documentation and `IMPLEMENTATION_STATUS.md` whenever a change alters an established boundary.

## Local validation

```bash
npm ci
cd apps/api && uv sync --all-groups

npm run format
npm run lint:web
npm run typecheck:web
npm run build:web
cd apps/api && uv run ruff check . && uv run ruff format --check . && uv run pytest
```

Run `npm run test:e2e` after installing the Playwright browser when public-site behavior changes. Use `npm ci` and `uv sync --locked` in CI/reproducible environments; commit the lockfile only with an intentional dependency change.

## Review expectations

Keep pull requests small and state migration, security, tenant-isolation, audit, storage, billing, and rollout effects. Do not rely on frontend authorization. Migrations must be additive/backward-compatible where a rolling deployment needs it and must never edit an applied migration. Test cross-tenant denial for every new tenant-owned resource.
