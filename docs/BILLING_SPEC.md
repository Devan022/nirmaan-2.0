# Billing Specification

## Status and scope

This is proposed architecture, not a live payment integration. Billing is organization-owned and provider-independent. Razorpay is the initial intended provider adapter, subject to commercial, tax, security, and legal approval. NIRMAAN does not collect or store payment instruments.

## Catalogue and ownership

The initial plan families are Free, Professional, and Enterprise. Each has published monthly and annual prices where applicable, plus a versioned entitlement set. Exact prices, supported currencies, taxes, trials, grace periods, limits, and Enterprise contract overrides are unresolved commercial decisions. An organization can have one current subscription; users receive no personal subscription. `billing.read` and `billing.manage` are organization-scoped capabilities, normally granted to organization administrators.

## Provider boundary

`BillingProvider` is an internal interface with operations to create a hosted checkout, fetch/verify a payment or subscription, request a refund/cancellation when approved, retrieve invoice references, and verify/normalize webhook events. The Razorpay adapter owns Razorpay-specific identifiers and signatures. Domain services use normalized records and entitlement outcomes only; document, workflow, and project modules never call a provider SDK directly.

## Lifecycle

1. An authorized organization administrator selects a server-published plan and cadence.
2. The API validates the organization, entitlement transition, price, currency, and idempotency key; it creates a pending local checkout reference and a hosted provider session.
3. The browser redirects to the provider-hosted checkout. A return URL is informational only.
4. The provider webhook is signature-verified using the raw body. A unique event receipt makes retries safe.
5. One transaction records the normalized payment/invoice/subscription change, recalculates local entitlements, appends audit and outbox events, and commits.
6. The organization sees provider-verified status and invoice history. Notifications are delivered after commit.

States are `trialing`, `active`, `past_due`, `grace`, `paused`, `cancelled`, `expired`, and `suspended`. Cancellation normally preserves access through the paid period; failed payments move through an explicit configured grace policy before feature suspension. Refunds create an append-only refund record and may change future entitlement only through an approved policy. Payment status never rewrites approval, evidence, document, or audit history.

## Entitlements and usage

Feature flags and numeric limits are stored in versioned plan-entitlement records and materialized per organization. Services call `EntitlementService` at the command boundary; the frontend may display the returned entitlement summary but cannot enforce it. A limit-consuming action increments its usage counter atomically with the action, so concurrent requests cannot exceed a cap. Read access, export, data portability, and legally required retention rules must remain available even if an organization is suspended, subject to approved policy.

## Payment controls

- Verify provider signatures before parsing a webhook payload and derive tenant scope from a local provider reference.
- Use a unique `(provider, provider_event_id)` receipt and idempotent transaction; never trust client-reported success.
- Reconcile provider records against local subscriptions/payments/invoices and alert on mismatches.
- Keep webhook secrets in the environment-specific secret manager; do not include them in code, logs, `.env.example`, or browser bundles.
- Restrict refunds and manual subscription corrections to approved support authority with a reason and audit event.

## Tests before implementation

Contract-test duplicate, out-of-order, invalid-signature, wrong-currency, wrong-organization, and retrying webhooks. Test concurrent checkout and usage-limit commands, cancellation/grace transitions, organization-admin authorization, cross-tenant billing denial, invoice history isolation, and provider outage/reconciliation behavior. Use provider sandbox credentials only in an isolated non-production environment.
