# Authentication

## Design

FastAPI exclusively owns NIRMAAN authentication. The browser starts `GET /api/v1/auth/login`; FastAPI creates a short-lived, single-use `auth_login_transactions` row, sets a `HttpOnly`, `SameSite=Lax` transaction cookie, and redirects to Auth0 Universal Login using Authorization Code + PKCE (S256). Registration uses the same route with `signup=true`, which sends Auth0 `screen_hint=signup`.

The transaction cookie holds at most five independent opaque state values, so starting a login in a second tab does not invalidate the first tab. Expired and old consumed rows are removed during subsequent login initiation; the matching state is removed after either a successful or failed callback. Auth0 denial/error callbacks redirect to the local login page with a generic error only.

The callback verifies the cookie/state binding, consumes the transaction, exchanges the code server-side, and verifies the RS256 ID token against discovery/JWKS. It requires issuer, client-ID audience, expiry, nonce, subject, and (where required) authorized-party validation. A verified email is required for first creation; email is never used to find or link another local account. The immutable `(issuer, subject)` pair is stored in `external_identities`.

FastAPI creates an opaque 256-bit local session token and stores only its SHA-256 digest in `auth_sessions`. The ID token and access token are never browser cookies, localStorage values, or database records. Session and transaction cookies are `HttpOnly` (except the deliberate readable CSRF value), `SameSite=Lax`, path-scoped to `/`, and `Secure` whenever the configured application origin uses HTTPS (including Preview and Production). A separate readable CSRF cookie is bound by hash to the local session; every cookie-authenticated mutation validates both that token and the exact configured `Origin`.

## Endpoints

| Method | Path                    | Purpose                                                                      |
| ------ | ----------------------- | ---------------------------------------------------------------------------- |
| GET    | `/api/v1/auth/login`    | Start login; accepts a relative `return_to` and optional `signup=true` only. |
| GET    | `/api/v1/auth/callback` | Consume state and establish a local session.                                 |
| GET    | `/api/v1/auth/session`  | Return safe current-user session data.                                       |
| POST   | `/api/v1/auth/logout`   | Require CSRF/Origin validation and revoke the local session.                 |

Newly authenticated users are not automatically granted organization, project, or administrator access. They receive the invitation-required/onboarding state until an authorized membership flow is implemented.

## Required server environment

Set these only in `apps/api/.env` locally or server-side platform secrets. Never use `NEXT_PUBLIC_` for them.

```dotenv
AUTH0_DOMAIN=your-tenant.us.auth0.com
AUTH0_AUDIENCE=https://api.nirmaan.app
AUTH0_CLIENT_ID=regular-web-application-client-id
AUTH0_CLIENT_SECRET=regular-web-application-client-secret
AUTH0_CALLBACK_URL=http://localhost:8000/api/v1/auth/callback
APP_BASE_URL=http://localhost:3000
AUTH_SESSION_TTL_MINUTES=480
AUTH_TRANSACTION_TTL_MINUTES=10
```

For Preview, set the callback URL to that Preview deployment's exact `/api/v1/auth/callback` URL and set `APP_BASE_URL` to its exact HTTPS origin. Add both to the Auth0 application's allowed callback/logout/web-origin lists. Production values and production database settings are deliberately not changed by this implementation.

## Migration and verification

The new migration is `4a4e2f92dd21`, with parent `cfa6fb115eb0`; it only creates `auth_login_transactions` and its expiry index, and its downgrade drops those same objects. Do not run it against Production automatically. After setting `MIGRATION_DATABASE_URL` to the approved Neon **development branch** direct connection string, an authorized development operator may run `uv run alembic upgrade head` from `apps/api`. First review with `uv run alembic heads` and `uv run alembic upgrade head --sql`; neither URL nor credentials should be pasted into terminals, logs, or chat. Local tests mock all OIDC calls; a real end-to-end login remains required before any production-readiness claim.
