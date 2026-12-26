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
- **Identity:** Keycloak or authentik behind OIDC in the next slice. The API
  already carries `company_id` on every record for tenancy and permissions.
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

## Next slices

1. Identity, tenancy, roles and permissions.
2. Frappe HR / Horilla adapter for HR and payroll rules.
3. Twenty CRM, Mautic/listmonk, Matomo adapters for sales and marketing.
4. Paperless-ngx and DocuSeal adapters for documents and signing.
5. Accounting journal, period close and accountant export.
6. Deployment, backups, restore drills, monitoring and security checks.
