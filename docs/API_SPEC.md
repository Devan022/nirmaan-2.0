# API Specification

## Authentication (implemented, provider configuration required)

`GET /api/v1/auth/login` begins Auth0 Universal Login with a server-stored one-time PKCE transaction. `GET /api/v1/auth/callback` consumes the transaction and establishes the local session. `GET /api/v1/auth/session` returns the safe local profile. `POST /api/v1/auth/logout` requires matching `Origin` and `X-CSRF-Token`, then revokes the local session. See `AUTHENTICATION.md`; these endpoints do not grant organization or project access.

## Contract conventions

- Public product routes are under `/api/v1`; `/health`, `/docs`, and `/openapi.json` are infrastructure/documentation routes.
- Routers are domain-specific FastAPI `APIRouter`s. Pydantic request/response schemas are separate from SQLAlchemy models; write schemas never accept `organization_id`, effective role, actor, or audit fields from the client.
- IDs are UUIDs. Timestamps are ISO-8601 UTC. List endpoints use cursor pagination (`limit`, `cursor`) and return `{data, next_cursor}`.
- Mutating commands require `Idempotency-Key`; the API persists a scoped request hash/result to safely retry network failures. `If-Match`/ETag is used for mutable drafts and settings, not append-only governance records.
- Error responses use `{error: {code, message, request_id, details?}}`. `details` only contains safe, field-level validation or policy information.

## Authentication and request context

`POST /api/v1/auth/session` completes the approved OIDC/browser exchange; `DELETE /api/v1/auth/session` revokes the current session. The API accepts validated bearer tokens or its approved secure session mechanism. Each protected response includes a request ID; no endpoint trusts organization/project IDs from headers without verifying membership.

The active organization is selected from a path parameter or server-managed session context. Project endpoints use `/organizations/{organization_id}/projects/{project_id}` and verify both path values. A capability endpoint, `GET /api/v1/organizations/{organization_id}/projects/{project_id}/me`, returns the current membership, roles, and allowed capability keys for UI rendering only.

## Resource groups

| Group         | Base route                                     | Core operations                                                                                                     |
| ------------- | ---------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| organizations | `/organizations`                               | create/read organization; manage memberships and invitations for organization admins                                |
| projects      | `/organizations/{org_id}/projects`             | project CRUD, stakeholder organizations, project memberships, role assignment                                       |
| documents     | `/.../projects/{project_id}/documents`         | document register, draft version creation, upload grants, finalization, submit, withdraw, version/download metadata |
| IFC           | `/.../document-versions/{version_id}/ifc`      | read scan/extraction status and permitted derivative metadata; no direct unscoped storage access                    |
| workflows     | `/.../workflow-templates`, `/workflow-runs`    | template/version management, run status, eligible step view, append decision                                        |
| DCRs          | `/.../dcrs`                                    | draft, submit, affected-version links, workflow status, implementation/verification events                          |
| milestones    | `/.../milestones`, `/inspections`, `/evidence` | plan, schedule/record inspection, evidence finalization, state transitions                                          |
| delays        | `/.../delay-events`                            | record factual event, evidence links, submit/review/supersede assessment; no penalty endpoint                       |
| audit         | `/.../audit-events`                            | permission-gated, paginated read-only event history and target timeline                                             |
| notifications | `/notifications`, `/notification-preferences`  | current user's in-app records, mark read, channel preferences                                                       |
| intelligence  | `/.../ai/conversations`, `/ai/runs`            | request read-only, cited assistance; inspect own/authorized runs                                                    |
| reporting     | `/.../reports`                                 | scoped dashboards/exports with applied filter metadata                                                              |
| billing       | `/organizations/{org_id}/billing`              | organization-admin plan, entitlement, checkout, invoice, payment, and cancellation views                            |
| payment hooks | `/webhooks/razorpay`                           | raw-body signature-verified provider event ingestion; no browser session or tenant-selected scope                   |

Route naming is illustrative; OpenAPI is the executable source once endpoints exist. Every write route has an explicit permission and resource predicate. Examples: `POST .../document-versions/{id}/submit` requires `document.version.submit`, membership in the project, a clean finalized file, and a non-self-review workflow; `POST .../workflow-steps/{id}/decisions` requires the caller be eligible for the locked current step.

## Lifecycle command endpoints

Use explicit commands rather than generic status updates:

```text
POST /documents/{document_id}/versions                 create draft
POST /document-versions/{version_id}/upload-grants      create scoped upload grant
POST /document-versions/{version_id}/finalize-upload    verify and attach file
POST /document-versions/{version_id}/submit             instantiate workflow
POST /workflow-steps/{step_id}/decisions                append human decision
POST /dcrs/{dcr_id}/submit | /implementation-events     advance governed DCR
POST /milestones/{id}/ready-for-inspection | /inspections
POST /delay-events/{id}/assessments                      append evidence-linked assessment
```

No `PATCH` can approve, reject, close, or otherwise bypass a lifecycle command. Corrections create a new decision, assessment, evidence item, or version with a `supersedes` reference. Destructive `DELETE` is restricted to never-submitted drafts where retention policy permits it; submitted/governance objects are withdrawn or archived.

## Billing and public-site routes

Billing routes require an active organization membership plus `billing.manage` for mutations or `billing.read` for history. Illustrative commands are `POST /organizations/{org_id}/billing/checkout-sessions`, `POST /organizations/{org_id}/billing/subscription/cancel`, `POST /organizations/{org_id}/billing/refunds`, and `GET /organizations/{org_id}/billing/{subscription|invoices|payments|entitlements|usage}`. The client supplies only a selected published price/cadence and an idempotency key; the service resolves organization, customer, amount, currency, tax, and permitted transitions server-side. A client redirect or claimed payment success is never proof of payment.

`POST /api/v1/webhooks/razorpay` is a provider-only endpoint. It validates timestamp/signature over the exact raw body before JSON parsing, identifies the provider event, persists an idempotency receipt, and returns a retry-safe response. It derives organization scope from a locally created provider reference, not a request field. Provider callbacks cannot approve product workflows or mutate governance records. The normalized webhook contract is documented in `BILLING_SPEC.md`; no live provider endpoint is implemented.

Public marketing routes remain in Next.js. If advertising is approved, only a server-side allowlist may obtain a reviewed placement for a public content page. There is no advertising API in the authenticated workspace, login, registration, contact capture, or billing flow.

## FastAPI implementation pattern

Each router injects `RequestContext`, SQLAlchemy `AsyncSession`, and domain service through FastAPI dependencies. `get_request_context` validates authentication; `require_organization_access` and `require_project_permission(permission)` load current server-side scope; services call repositories and commit only at the command boundary. Exception handlers map domain errors (`not_found`, `forbidden`, `conflict`, `invalid_transition`, `idempotency_conflict`) to the shared error envelope.

Schemas are named `*Create`, `*UpdateDraft`, `*Command`, `*Response`, and `*ListResponse`. Repositories return domain entities or projections, never Pydantic models. Services publish outbox records inside the active SQLAlchemy transaction. OpenAPI tags mirror backend modules, and contract tests assert role/tenant isolation, lifecycle rejections, idempotency, and audit creation.

## Versioning and compatibility

`v1` permits additive fields and endpoints. Breaking changes require a new `/api/v2` router and a documented migration/deprecation window. A document/workflow schema version is stored with persisted JSON structures; API version alone does not reinterpret historical workflow definitions. Web clients generate or validate types from checked-in OpenAPI snapshots when API implementation begins.

## Explicit exclusions

The API does not claim official government approval, calculate legal liability, expose raw object-storage keys, accept AI action commands, or offer bulk destructive governance operations. Government-system integration, export formats, public API partner access, payment tax/invoice jurisdiction, and exact rate-limit tiers remain unresolved.
