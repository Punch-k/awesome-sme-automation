# Build loop log

Process, per owner instruction: audit, research, plan, build, audit, research,
update plan, build and repeat. Foundations first. One tested slice per run.
Commit only to this repo. Report one short line per run.

## 2026-12-26 — Catalog by business function

- Audit: 42 tools in 10 flat categories. Missing recruiting, payroll, learning,
  website, analytics, POS, maintenance, fleet, knowledge, identity, IT assets,
  monitoring.
- Research: verified candidate projects on GitHub, active Dec 2026, licence read.
- Build: 59 tools, 9 business functions, 23 special categories, business map
  with missing aspects tracked, foundation plan.
- Audit: build script regenerated README, 59 listed, stale library excluded.

## 2026-12-26 — Unified application shell and platform foundation

- Audit: static HTML alone is not an application. No backend, database, login
  or integrations.
- Research: Attio model is flexible objects, attributes, relationships,
  workflows and AI over records, for CRM. Ours is the whole company.
- Build: Attio-style workspace UI, FastAPI backend, PostgreSQL schema with
  tenancy and audit, Docker Compose, candidate-to-payroll and deal-to-invoice
  workflows.
- Audit: API tested end to end. Fixed object naming and audit route conflicts.

## 2026-12-26 — Identity research, seed, guard, tests

- Audit: UI not yet connected to API, no seed data, no write guard, Docker
  static path wrong, no tests in repo.
- Research: Keycloak wins for B2B multi-tenancy, organizations, protocol depth
  and Apache-2.0. authentik wins for forward-auth in front of self-hosted apps
  without native SSO. Decision: Keycloak for customer identity, authentik
  pattern only if internal tools need a proxy.
- Plan: next slices are UI-to-API wiring, Keycloak OIDC, roles and permissions,
  then module adapters by business function.
- Build: seed endpoint, optional API-key guard on writes, Docker static path
  fix, API tests in platform/tests.

## 2026-12-27 — UI wired to API, idempotent workflows

- Audit: UI used localStorage only; hire/win could duplicate employee/invoice
  on repeat calls; any object_type string was accepted by the API.
- Research: same-origin serving (FastAPI serves UI + /api) avoids CORS and
  keeps one deployable; static hosting keeps local-demo fallback.
- Build: UI loads records/audit from API when online (seed on first run),
  create/advance/hire/win/pay/done/approve-payroll write through API and
  reload; API-key prompt on 401 (sessionStorage only). Backend: object-type
  allowlist, PATCH status, payroll approve endpoint, idempotent hire/win.
- Audit: no new dependencies or reused code (own code only, licence clean);
  writes still API-key guarded when SME_API_KEY set; audit event per change.
  Tests: 3 passed incl. idempotency; live uvicorn smoke (health, UI, seed,
  candidates) OK. Next: Keycloak OIDC, roles/permissions, tenancy enforcement.

## 2026-12-28 — Identity add-on: Keycloak OIDC, roles, tenancy

- Audit: Dec 27 slice confirmed on remote (e67ca61). API had one shared
  API key, open reads, company_id stored but never enforced.
- Research: Keycloak access tokens are RS256 JWTs; verify signature via
  realm JWKS ({issuer}/protocol/openid-connect/certs), iss, exp, aud.
  Roles in realm_access.roles and resource_access.<client>.roles.
- Build: backend/auth.py (OIDC JWKS mode, dev HS256 mode, API-key
  admin/viewer, demo), role permissions per object (hr/finance/sales/
  marketing/ops/viewer), company_id claim required in token modes and
  enforced on every query, audit actor from token, GET /api/me, UI sends
  bearer token and shows actor/roles/company, Keycloak compose profile.
- Audit: Keycloak Apache-2.0 run as separate service, no code reused;
  PyJWT MIT. Viewer cannot read people/payroll/audit. Tests: 6 new auth
  tests passed (roles, tenant claim, bad/no token, client roles, modes).
  Next: first module adapter (Frappe HR/Horilla) or browser OIDC login flow.
