# SME Automation platform

This is the real application foundation. The static page in `../app/` is only a
front-end prototype to check the product shape. It is not the application.

## Architecture

- **Web app:** the unified workspace UI, served by the API in this first slice,
  later split into its own frontend.
- **API:** FastAPI service in `backend/`. Owns business rules, workflow state,
  approvals and audit events.
- **Database:** PostgreSQL. Canonical entities for company, person, candidate,
  employee, customer company, deal, campaign, invoice, inventory item, work
  order, document, approval and audit event. See `db/schema.sql`.
- **Identity:** Keycloak (Apache-2.0, separate service) behind OIDC. The API
  verifies RS256 access tokens against the realm JWKS, reads roles from
  `realm_access.roles` / `resource_access.*.roles`, and enforces both role
  permissions per object and `company_id` tenancy on every query. See
  `backend/auth.py`. Roles: owner/admin (all), hr (candidates/employees),
  finance (invoices/payroll/audit), sales, marketing, ops, viewer (read-only,
  no people/payroll/audit).
- **Modules:** open-source projects sit behind adapters, never as separate
  user-facing silos. Recruiting, HR, payroll, marketing, CRM, finance,
  operations, documents and reporting all read and write core records.
- **Workflows:** state changes emit audit events. Candidate hired creates
  employee, onboarding work and payroll setup. Deal won creates invoice.
  Invoice overdue creates reminder work.

## Run locally

```bash
cd platform
docker compose up --build
```

Then open http://localhost:8000 and http://localhost:8000/docs for the API.

Without Docker, for API development only:

```bash
cd platform/backend
pip install -r requirements.txt
uvicorn main:app --reload
```

SQLite is used by default for local development. Set `DATABASE_URL` to a
PostgreSQL URL in production, for example
`postgresql+psycopg://sme:sme@localhost:5432/sme`.

## First vertical slice

Candidate selection to payroll, plus deal to invoice:

1. Create candidate, advance stages, hire.
2. Hire creates employee, onboarding work and audit events.
3. Payroll run calculates gross, estimated deductions and net from employees.
4. Approve payroll, with audit event.
5. Create deal, mark won, invoice is created.
6. Mark invoice paid, finance summary updates.

## Identity setup (Keycloak)

```bash
cd platform
docker compose --profile identity up   # Keycloak on :8080, admin/admin dev only
```

The realm is provisioned as code: `identity/sme-realm.json` is mounted to
Keycloak's import directory and imported on first start (`--import-realm`;
skipped if the realm already exists). It creates realm `sme`, the roles
above (new users default to viewer), the public `sme-web` PKCE client, and
the `company_id` user-attribute mapper. An admin still creates each user,
sets their integer `company_id` attribute (enable unmanaged attributes or
add `company_id` to the user profile if the field is hidden), and assigns
roles beyond viewer. For production, edit the client's redirect/web origins
to your HTTPS origin before first start. Then run the API with
`SME_OIDC_ISSUER=http://localhost:8080/realms/sme` (public HTTPS hostname in
production; the token `iss` must match exactly) and optionally
`SME_OIDC_AUDIENCE`. Without OIDC env, `SME_API_KEY` gives admin/viewer
modes and no env is local demo admin — never deploy demo mode.
`GET /api/me` shows the resolved actor, roles and company.

Browser sign-in is built in (Authorization Code + PKCE S256, public client,
no secret in the browser). Create a Keycloak client `sme-web` (override with
`SME_OIDC_CLIENT_ID`): client authentication OFF, standard flow ON, implicit
and direct-access grants OFF, PKCE method S256 required, valid redirect URI
and post-logout redirect URI set to the app origin (e.g.
`http://localhost:8000/`), web origin the same. The UI then shows Sign in /
Sign out, refreshes expired access tokens, and `GET /api/auth/config` serves
the public endpoints it uses.

## Next slices

1. Frappe HR / Horilla adapter for HR and payroll rules.
2. Twenty CRM, Mautic/listmonk, Matomo adapters for sales and marketing.
3. Paperless-ngx and DocuSeal adapters for documents and signing.
4. Accounting journal, period close and accountant export.
5. Deployment, backups, restore drills, monitoring and security checks.
