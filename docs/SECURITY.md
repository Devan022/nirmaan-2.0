# Security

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

## Secrets, operations, and threats

- Store deployment secrets in a secret manager; local values exist only in ignored `.env` files. Use separate credentials per environment, least-privilege database roles, rotation, and secret scanning in CI.
- Record structured security logs with request/correlation IDs; protect logs as sensitive operational data. Add rate limits, request size limits, secure headers/CSP, dependency scanning, SAST, and alerting before production.
- Threat model explicitly for IDOR/cross-tenant access, privilege escalation, workflow manipulation, malicious files, replay/idempotency abuse, session theft/CSRF/XSS, prompt injection/data exfiltration, audit tampering, and false government-approval representation.
- AI output is untrusted display content: sanitize rendered markdown, require citations, label it non-authoritative, block tools/actions, and limit retrieval to authorized source versions. Do not send restricted documents to a provider until contractual/data-processing approval exists.
