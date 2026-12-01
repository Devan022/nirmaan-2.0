# NIRMAAN — Architectural Decisions

This document records important architectural and design decisions made during development.

> **NIRMAAN 2.0 note (2026-11-27):** Decisions 1–10 describe the legacy prototype. For NIRMAAN 2.0, `AGENTS.md` and `docs/ARCHITECTURE.md`, `DATABASE_SCHEMA.md`, `API_SPEC.md`, and `SECURITY.md` are authoritative. In particular, PostgreSQL replaces SQLite, FastAPI replaces Flask, and localStorage JWT handling is not adopted.

## Decision 11: NIRMAAN 2.0 governed modular monolith
**Date:** 2026-11-27
**Decision:** Use one FastAPI deployment, one Next.js application, one PostgreSQL database, and private object storage. Modules communicate in-process through service interfaces and a transactional outbox table; no microservices are introduced.
**Consequence:** Tenant-scoped transactions and audit events are consistent without distributed coordination. Scaling boundaries can be revisited only after measured need.

## Decision 12: Immutable governance records
**Date:** 2026-11-27
**Decision:** Document versions, approval decisions, audit events, submitted evidence, and delay assessments are append-only. Corrections use a superseding record linked to the original.
**Consequence:** The system preserves evidence lineage and prevents silent historical rewrites. Privacy/legal erasure requests require a documented redaction strategy rather than deletion of audit history.

## Decision 13: Organization-owned, provider-independent billing
**Date:** 2026-11-29
**Decision:** Subscription, payment, invoice, usage, and entitlement records belong to an organization. A billing module exposes a provider-neutral interface; Razorpay is the initial intended adapter. Provider webhooks are verified server-side and idempotently normalized before local entitlements change.
**Consequence:** Payment-provider specifics do not leak into construction governance modules. No browser-reported payment status can grant access, and an adapter can be replaced without rewriting product authorization.

## Decision 14: Public-only optional advertising
**Date:** 2026-11-29
**Decision:** Advertising, if approved later, is optional and limited to reviewed allowlisted unauthenticated public content pages. It is prohibited from all authenticated workspaces and governance, billing, authentication, registration, and contact flows.
**Consequence:** Advertising cannot influence project operation or introduce third-party tracking into tenant workspaces. The feature remains disabled until commercial, privacy, and security controls are approved.

## Decision 15: Containerized API with provider-neutral infrastructure boundaries
**Date:** 2026-11-29
**Decision:** The FastAPI application is prepared as one non-root container using locked `uv` dependencies, managed PostgreSQL, and private S3-compatible storage. Its worker remains a process of the same modular-monolith codebase and consumes the transactional outbox; Redis/message-broker infrastructure is not introduced.
**Consequence:** API and worker runtime roles can scale independently without splitting domain ownership. Production providers, job scheduling, recovery targets, and alerting remain explicit deployment decisions rather than embedded application dependencies.

## Decision 16: Security-supported web and browser-test toolchain
**Date:** 2026-11-29
**Decision:** Upgrade the web workspace to Next.js 16.4.6 with its compatible React 19.3.1 and ESLint configuration, and upgrade Playwright to 1.65.1. Run browser tests on Ubuntu 24.04, a Playwright-supported GitHub Actions image.
**Consequence:** The upgrade removes the known production dependency vulnerabilities addressed by the available compatible releases and restores browser-install support in CI. Next.js 16 requires Node.js 20.9 or later and generated its current TypeScript route type settings; its build and type checks are required gates for future upgrades.

## Decision 17: Vercel Services for shared-domain web and API ingress
**Date:** 2026-11-29
**Decision:** Deploy the Next.js web application and request-serving FastAPI API as `web` and `api` services in one Vercel Services project. Public traffic routes to `web` at `/` and to `api` only at `/api/*`; no service binding exists until a server-side service call is introduced.
**Consequence:** The API uses Vercel's function runtime, while the existing Dockerfile remains available for an approved outbox worker/daemon or alternate host. Vercel Services is Beta, so Vercel project configuration and production suitability require explicit verification before launch.

## Decision 18: Auth0 confidential web client for development OIDC
**Date:** 2026-12-01
**Decision:** Use the Auth0 Regular Web Application `NIRMAAN Development Web` as the confidential development OIDC client. It permits only authorization-code grant and exact localhost/verified Preview callback and logout URLs. The `NIRMAAN API` resource server remains separate and supplies the RS256 audience.
**Consequence:** Client credentials remain API-server secrets and do not enter browser variables. This configuration does not itself implement login, sessions, or authorization.

## Decision 19: FastAPI-owned OIDC sessions
**Date:** 2026-12-01
**Decision:** FastAPI owns Auth0 authorization-code/PKCE exchanges and NIRMAAN browser sessions. It stores short-lived OIDC transactions server-side and only SHA-256 digests of opaque 256-bit session tokens in PostgreSQL; Next.js stores no identity token or session token.
**Consequence:** OIDC credentials remain server-only, local session revocation is immediate, and authorization can continue to use server-derived user context. Auth0 Universal Login remains the sole registration experience.

## Decision 1: SQLite for Prototype Database
**Date:** 2026-08-20
**Context:** The requirements specify PostgreSQL, but for a zero-dependency SIH prototype demo, requiring PostgreSQL installation adds friction.
**Decision:** Use SQLite by default with SQLAlchemy ORM. Schema is PostgreSQL-compatible — switching requires only changing DATABASE_URL in .env.
**Consequence:** No native UUID type, no PostgreSQL-specific features (ENUM types, partial unique indexes). UUIDs stored as VARCHAR(36). Status values stored as strings instead of ENUMs.

## Decision 2: JWT for Authentication
**Date:** 2026-08-20
**Context:** Session-based vs token-based auth.
**Decision:** Use JWT (Flask-JWT-Extended) with tokens stored in localStorage.
**Consequence:** Stateless auth, simpler API design. Token expiry set to 24 hours for demo convenience. Production should use shorter expiry + refresh tokens.

## Decision 3: Local File Storage
**Date:** 2026-08-20
**Context:** File storage could use cloud storage (S3, GCS) or local filesystem.
**Decision:** Use local filesystem with configurable UPLOAD_FOLDER. Files stored with UUID-generated names.
**Consequence:** Simple for prototype. Production deployment should use cloud storage. File serving goes through the Flask API to enforce authorization.

## Decision 4: Deterministic Delay Calculation (No AI)
**Date:** 2026-08-20
**Context:** Delay calculation could use AI or simple arithmetic.
**Decision:** Use deterministic calculation: `delay_days = actual_submission_date - due_date`. AI is only used for generating plain-language summaries of verified data.
**Consequence:** Reliable, predictable delay tracking. No AI dependency for critical governance data.

## Decision 5: No Automatic Penalties
**Date:** 2026-08-20
**Context:** The system identifies responsible parties for delays but must not automatically impose legal/contractual penalties.
**Decision:** Penalty records are manually created by authorized users (Owner/PMC only). The system only identifies accountability and provides a framework for recording penalty decisions.
**Consequence:** Legal safety. All penalty decisions require human authorization.

## Decision 6: AI Summary Scope
**Date:** 2026-08-20
**Context:** AI features must add genuine value without making engineering decisions.
**Decision:** AI is used ONLY for: (1) Owner-friendly audit summaries, (2) Plain-language project status explanations. AI is clearly labeled, never invents facts, and the system works without it.
**Consequence:** AI is optional. If GEMINI_API_KEY is not set, the summary feature returns a structured text fallback.

## Decision 7: Self-Approval Prevention
**Date:** 2026-08-20
**Context:** No user should approve their own submissions.
**Decision:** Backend enforces `submitted_by != current_user_id` on all approval endpoints. This is checked server-side regardless of frontend role gating.
**Consequence:** Even direct API calls cannot bypass self-approval restriction.

## Decision 8: Configurable Approval Workflows
**Date:** 2026-08-20
**Context:** Different projects may have different approval chains (e.g., with or without PMC/Authority Engineer).
**Decision:** Approval workflows are stored as JSON configurations per project/discipline. When a revision is submitted, the workflow steps are instantiated as approval_steps records.
**Consequence:** Flexible workflow that doesn't hard-code organizational hierarchy.

## Decision 9: "Responsible Party" Terminology
**Date:** 2026-08-20
**Context:** The requirements specify not using the word "culprit" in official UI.
**Decision:** Use "Responsible Party" and "Accountability" in all UI and data models. Avoid legal-sounding language.
**Consequence:** Professional, neutral terminology appropriate for government/enterprise context.

## Decision 10: Upload ≠ Submission
**Date:** 2026-08-20
**Context:** A user may upload a file without entering the approval workflow.
**Decision:** Upload creates a DRAFT revision. A separate "Submit for Review" action changes status to SUBMITTED and triggers the approval workflow.
**Consequence:** Two distinct actions as required. Drafts can be worked on without triggering reviews.
