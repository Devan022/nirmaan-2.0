# Security

## Implemented OIDC and session controls

Auth0 credentials are server-only environment variables. FastAPI uses discovery and JWKS to validate RS256 ID-token signature, issuer, client audience, expiry, subject, nonce, and authorized party when an ID token has multiple audiences. Provider failures return generic failures without token or provider detail. Login state is one-time and bound to a bounded multi-transaction `HttpOnly`, `Secure`-over-HTTPS, `SameSite=Lax` cookie. The local session is a separate opaque 256-bit token; only its SHA-256 digest is persisted. Cookie-authenticated mutations require exact configured-origin and CSRF-token validation. Credentialed CORS remains restricted to configured origins and explicitly allows `X-CSRF-Token`; wildcard origins are never used. Identity mapping uses immutable issuer plus subject, never an email match. Authentication does not authorize tenant/project access.

## Trust boundaries

The browser is untrusted. The Next.js UI may hide unavailable actions but has no authority to grant access. FastAPI is the policy-enforcement point; PostgreSQL and object storage are private network dependencies. The identity provider authenticates users; it does not determine NIRMAAN project authorization. AI, e-mail/push providers, IFC processors, and malware scanners are external processors and receive only the minimum data required after a server-side policy check.

## Authentication and session handling

- Adopt an OIDC provider with authorization-code flow plus PKCE. Validate issuer, audience, signature/JWKS, expiry, nonce, and state. Link users by immutable provider subject, not mutable email.
- Prefer short-lived access tokens and rotating opaque refresh/session tokens in `HttpOnly`, `Secure`, `SameSite=Lax` cookies. Store token hashes and revocation/rotation state server-side; never store authentication tokens in localStorage.
- Use CSRF tokens/origin validation for cookie-authenticated mutations, rate-limit login/session endpoints, rotate sessions on privilege changes, and revoke all sessions on account disablement or suspected compromise.
- MFA, SSO tenant discovery, service accounts, break-glass access, and identity-provider selection are unresolved and must be threat-modelled before launch.

## Authorization

- Authenticate first, then require active organization membership, then active project membership and capability, then evaluate resource predicates. Every query filters tenant/project scope; object ID possession never grants access.
- Permission checks live in FastAPI dependencies and services. Repositories accept a typed scope and do not offer unscoped product reads. Background workers replay a stored actor/context only where necessary and must revalidate policy for user-facing output.
- Prevent self-approval server-side. Decision eligibility is derived from the workflow-run snapshot and current valid membership, with delegation permitted only by an approved policy.
- Recheck access before issuing signed download URLs, rendering notifications, executing AI retrieval, exporting reports, and viewing audit records.
- Enforce tenant scope in the SQLAlchemy query itself: a resource lookup joins or constrains its organization/project scope in the same statement as the opaque ID. Do not expose a reusable unscoped repository method for tenant-owned data.
- Maintain negative authorization contract tests for every resource family. A valid user in Organization B must not discover, read, modify, upload to, download from, receive a notification about, retrieve with AI, export, or manage billing for Organization A. Test membership revocation and project-role changes as well as ordinary cross-tenant requests.

## Upload and content security

- Create short-lived, single-purpose upload grants bound to user, organization, project, version, maximum size, content type, and checksum intent. Upload to private quarantine storage using opaque keys.
- Verify declared and detected media type, byte size, checksum, filename normalization, and malware-scan result before finalizing. Reject executable/archive types unless an approved policy permits them; serve downloads with safe `Content-Disposition` and `X-Content-Type-Options: nosniff`.
- IFC parsing and preview extraction run out of process from the request, under resource limits and a restrictive sandbox. Preserve the original file; derivative data is marked with extractor version and status.
- Define allowed file types/sizes, scanner vendor/fail-closed behavior, retention, legal hold, and quarantine cleanup before implementation.

## Audit integrity and data protection

- Write audit event, domain mutation, and outbox record in one database transaction. Audit data records actor/effective membership, scope, target, action, request ID, time, and redacted payload digest; it never logs credentials, raw access tokens, or unnecessary personal data.
- Separate immutable history from mutable state. The runtime DB role has no `UPDATE`/`DELETE` privilege on audit events, decisions, finalized document versions, evidence, or finalized delay assessments. Corrections append a superseding record.
- Hash-chain events per organization and persist periodic anchors outside the primary transaction database. This detects unauthorized alteration but is not a replacement for backups, least privilege, or monitored database access.
- Encrypt data in transit and at rest; use managed key rotation, encrypted backups, tested restore procedures, and environment-specific data isolation. Retention/redaction and data-residency requirements are unresolved.

## Billing, webhooks, and monetization

- Keep payment collection on the approved provider-hosted flow. NIRMAAN never accepts, logs, or stores card, UPI, bank-account, or payment-secret data. The API creates a provider session from a server-calculated published price and treats provider-signed server callbacks—not browser redirects—as payment evidence.
- Verify the webhook signature and replay window against the exact raw request body before parsing it. Resolve the organization solely from an internally created checkout/subscription reference, persist a unique provider event receipt, and process the event in an idempotent transaction. Reject unknown event types, mismatched amounts/currency, stale/replayed signatures, and tenant references from the payload.
- Give webhook credentials an isolated secret, narrow network/rate-limit policy, structured redacted logs, alerting for verification or repeated delivery failures, and a reconciliation job. Refund/cancellation/support actions require an auditable organization-support authority and cannot alter governance records.
- Optional advertisements are allowed only on allowlisted public content routes. Do not load ad scripts or pixels in authenticated routes, login/registration, contact forms, billing, documents, evidence, approvals, audits, or AI pages. Default to contextual/non-personalized delivery; obtain consent before any non-essential tracking and honor deletion/opt-out requirements.

## Secrets, operations, and threats

- Store deployment secrets in a secret manager; local values exist only in ignored `.env` files. Use separate credentials per environment, least-privilege database roles, rotation, and secret scanning in CI.
- Record structured security logs with request/correlation IDs; protect logs as sensitive operational data. Add rate limits, request size limits, secure headers/CSP, dependency scanning, SAST, and alerting before production.
- Threat model explicitly for IDOR/cross-tenant access, privilege escalation, workflow manipulation, malicious files, replay/idempotency abuse, session theft/CSRF/XSS, prompt injection/data exfiltration, audit tampering, and false government-approval representation.
- Operate explicit development, staging, and production environments with separate projects/accounts, databases, buckets, provider keys, domains, and least-privilege roles. Production access is time-bounded and audited. Set backup recovery-point/recovery-time objectives, perform encrypted restore exercises, and document incident, breach, and payment-dispute response playbooks before launch.
- Define data classification, retention schedules, legal hold, export/deletion process, privacy notice, consent record, processor register, and regional residency requirements before collecting production personal data. Immutable audit evidence is redacted or cryptographically detached only through an approved, auditable legal/privacy process; it is never silently deleted.
- AI output is untrusted display content: sanitize rendered markdown, require citations, label it non-authoritative, block tools/actions, and limit retrieval to authorized source versions. Do not send restricted documents to a provider until contractual/data-processing approval exists.

## Deployment and operational controls

- Treat only a configured reverse-proxy network as trusted for forwarded headers. Set `TRUSTED_PROXY_IPS` explicitly; reject the common deployment shortcut of trusting every `X-Forwarded-*` header. Use TLS at the edge and redirect HTTP before traffic reaches the API.
- Configure exact CORS origins per environment. Do not use wildcard origins with credentialed sessions. Health endpoints disclose only liveness/readiness state and return no database host, exception, version, tenant, or secret information.
- Use bounded SQLAlchemy connection pools with `pool_pre_ping`, finite checkout timeout, recycle, and database-side connection limits. Monitor pool saturation and fail readiness safely; do not retry database writes blindly.
- Emit structured logs with request correlation IDs and redact secrets, headers, project content, and sensitive metadata. Sentry or a comparable error monitor may be added only after a data-processing/security review, explicit server-side DSN handling, scrubbers, sample limits, and alert routing are approved.
- CI must run with least-privilege tokens and no deployment/application secrets on pull requests. Enable platform secret scanning, dependency review, code scanning, branch protection, and protected deployment environments in GitHub settings where available.
