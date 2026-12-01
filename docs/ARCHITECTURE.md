# Architecture

## System shape

NIRMAAN 2.0 is a modular monolith: `apps/web` is a Next.js App Router client, `apps/api` is one FastAPI REST deployment, PostgreSQL is the transactional source of truth, and private object storage holds uploaded bytes. PostgreSQL also holds the transactional outbox used to reliably request notification delivery and background processing; it is not a message-broker dependency.

```text
Browser → Next.js web → /api/v1 FastAPI → PostgreSQL
                                      ├→ private object storage
                                      ├→ transactional outbox → worker process
                                      └→ AI provider (read-only, policy-gated)
```

The worker is the same deployable codebase run with a worker command. It handles virus scan callbacks, metadata extraction, notifications, and AI jobs. An outbox row is inserted in the same database transaction as the business event; a worker may retry delivery idempotently. No product action depends on a worker completing synchronously.

Billing is an internal module, not a separate service. Its provider port isolates checkout creation, payment verification, subscription synchronization, refunds, and invoice retrieval from the rest of the product. Razorpay is the initial proposed adapter; its webhook reaches a narrowly scoped API endpoint, is signature-verified against the raw request body, and is processed idempotently. The authoritative local subscription and entitlement records are updated transactionally before an outbox event is emitted. Details are in `BILLING_SPEC.md`.

Public advertising, if approved, is a small public-site configuration concern rather than a product-domain module. It can render only a reviewed placement on allowlisted public content routes. The authenticated web shell never requests or renders ad configuration. See `MONETIZATION_SPEC.md`.

## Tenant, organization, and project model

`organization` is the tenant boundary. Every tenant-owned row carries `organization_id`; every project-scoped row also carries `project_id`. API repositories require a `RequestContext` containing authenticated user, active organization, and—where applicable—project membership. The context is derived server-side, never from a body field or frontend claim.

A user can belong to many organizations and can have many concurrent `project_membership` rows. Authorization evaluates the target project membership at request time, so a user may be an owner representative in Project A and a contractor reviewer in Project B. Organization administration manages membership eligibility but does not grant project access automatically. Cross-organization project participants receive an explicit project membership associated with their home organization.

## Backend modules

Modules live under `apps/api/app/modules/<domain>/` and expose routers, Pydantic schemas, services, and repositories. Shared code is limited to `core` (configuration, errors, logging), `auth`, `db`, `authorization`, `audit`, `storage`, and `outbox`.

| Module        | Owns                                                    | Service boundary                                     |
| ------------- | ------------------------------------------------------- | ---------------------------------------------------- |
| identities    | users, organization membership, invitations             | identity lookup and organization administration      |
| projects      | projects, stakeholder organizations, project membership | project context and membership lifecycle             |
| access        | roles, permissions, policy checks                       | `require_permission()` and row-level scope checks    |
| documents     | registers, versions, files, IFC metadata                | draft/upload/submit/supersede/download authorization |
| workflows     | reusable templates, instantiated runs, decisions        | workflow validation and decision recording           |
| dcrs          | DCRs, affected versions, workflow linkage               | DCR lifecycle and approved-change effects            |
| milestones    | P1/P2/P3 plans, inspections, evidence                   | milestone readiness and field evidence capture       |
| delays        | delay events and responsibility assessments             | evidence-based calculation and human assessment      |
| notifications | preferences, in-app records, delivery intents           | recipient resolution and outbox intents              |
| intelligence  | retrieval jobs, citations, AI outputs                   | policy-filtered, read-only assistance                |
| reporting     | saved/reporting projections                             | scoped, read-only reporting queries                  |
| billing       | plans, subscriptions, payments, invoices, entitlements  | organization billing and provider adapter boundary   |
| public_site   | reviewed public-page placement configuration            | allowlisted, non-personalized advertising only       |

Repositories only query/persist their module's aggregate tables and always receive an organization/project scope. Services enforce lifecycle transitions, authorization, and transaction boundaries. Routers remain thin. Direct repository use across modules is prohibited except for explicit read-only interfaces; cross-domain writes are coordinated by the initiating service.

The billing module may read organization identity and write entitlement state, but product modules consume a narrow `EntitlementService` interface rather than calling a payment provider. The public-site module is deliberately unable to access tenant data, session identity, project data, or advertising placements from authenticated routes.

## Identity, authentication, and authorization

The implemented Phase 2 authentication path uses Auth0 through FastAPI, not through a Next.js session layer. FastAPI performs Authorization Code + PKCE, stores a short-lived login transaction in PostgreSQL, validates ID tokens via discovery/JWKS, then issues an opaque local browser session. Next.js makes same-origin `/api/v1/auth/*` requests only and cannot read the `HttpOnly` session cookie. The separate readable CSRF cookie is verified alongside the server-side session metadata on mutations. See `AUTHENTICATION.md`.

Use an OIDC-compliant identity provider selected before implementation. The API validates issuer, audience, signature, expiry, nonce/state (for browser login), and subject; it maps the immutable provider subject to `users.external_subject`. NIRMAAN stores no passwords.

The preferred browser pattern is authorization-code flow with PKCE and a same-site, `HttpOnly`, `Secure` session cookie held by the Next.js backend-for-frontend layer or API session endpoint. Session records store only a hash of opaque refresh/session tokens, device metadata, expiry, revocation time, and rotation lineage. Bearer access tokens are short-lived and never persisted in localStorage. CSRF protection applies to cookie-authenticated mutations.

Permissions are named capabilities (`document.version.submit`, `workflow.decision.record`, `milestone.inspect`, `report.read`) assigned to project roles. Evaluation order is: authenticated user → active organization membership → active project membership → role permissions → resource predicates. Resource predicates include project match, document classification, submission/decision separation, workflow step eligibility, and evidence ownership. A role's permissions are additive; explicit membership overrides are only permitted as auditable allow/deny grants approved by policy. The API returns a capability summary for UI affordances, but the UI is never an authorization boundary.

Tenant isolation is fail-closed: no repository exposes an unscoped finder for tenant-owned aggregates, and every direct resource lookup constrains `organization_id` (and `project_id` where applicable) in the same query as the identifier. Membership revocation is checked at command/read time rather than cached as a client claim. Contract tests must attempt cross-tenant reads, writes, downloads, signed upload grants, report exports, notification rendering, AI retrieval, and billing access using valid identities from another tenant; each must return an indistinguishable not-found/forbidden response and create an appropriate security audit event.

## Workflow and governance behavior

Workflow templates are versioned definitions with ordered stages and role/participant selectors. Submission snapshots the selected template version into an immutable `workflow_run`; later template edits do not alter in-flight or historical runs. A step can require one eligible decision, all eligible decisions, or an approved configured quorum. Decisions are append-only; correction creates a replacement decision and records the reason. The service blocks self-approval and evaluates delegation only if the approved workflow policy allows it.

DCRs are separate from documents. A DCR links affected documents/versions, describes scope and impact, and can create a workflow run. A DCR becomes implemented only after approved change governance and an explicitly recorded implementation/verification action; it does not automatically mutate document status or construction progress.

P1/P2/P3 are configurable milestone classes, not hard-coded regulatory meanings. Milestone plans capture baseline dates and responsible memberships. Inspections and evidence establish observed state. A delay record compares planned and observed dates, then a responsible-party assessment cites evidence and reviewer rationale. NIRMAAN never calculates a legal fault or penalty automatically.

## Document, IFC, and evidence handling

Files are uploaded to a quarantine object-storage prefix through short-lived, scoped upload grants. A completion call verifies object key, size, checksum, and scan status before it can become a document file. Storage uses opaque UUID keys; original filenames are metadata only. Download authorization resolves the current user and target document/version before issuing a short-lived signed URL or proxy stream.

A document is a stable register entry. A document version is immutable after upload finalization; a later upload creates a new version linked by `supersedes_version_id`. Approval is attached to a version or a workflow run, never used to overwrite an old version's state. IFC files receive format/version/checksum metadata and may receive asynchronously extracted model metadata. Native IFC parsing, viewer choice, supported schema versions, and size limits remain unresolved; the original IFC stays immutable regardless of extraction results.

Evidence references immutable file objects and captures collector, time observed, location/metadata when supplied, and chain-of-custody fields. Replacing an image or inspection attachment creates a new evidence item rather than modifying the old one.

## Audit, notification, AI, and reporting

Every successful or denied security-relevant mutation creates an append-only audit event in the same transaction. Events include actor, effective membership, action, target type/id, organization/project scope, request/correlation ID, event time, and a redacted before/after or payload digest. Application roles have no `UPDATE`/`DELETE` grant on audit tables; corrections are new events. A daily hash chain/anchor job detects unauthorized database-level alteration, but does not substitute for database backups and access control.

Notifications are durable in-app records plus delivery intents. A recipient's permissions are rechecked when a notification is rendered; email/push payloads contain minimal context and a link, not protected content. Preferences can mute channels, never bypass a required governance record.

AI retrieval first authorizes the requester, then retrieves only documents, versions, DCRs, evidence metadata, and audit summaries the requester can read. Each response stores prompt policy version, retrieval IDs/version IDs, citations, model/provider metadata, and a non-authoritative output. Outputs are labeled as assistance, may not execute actions, and never state that government approval is official without cited external evidence.

Reporting reads scoped transactional tables or later-approved read models. Reports show data freshness, applied filters, and whether an authority status is a NIRMAAN-recorded assertion versus externally verified evidence.
