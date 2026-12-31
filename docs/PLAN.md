# SME Automation — Audit, Research, and Foundation Plan

Date: 2026-12-26
Repo in scope: Punch-k/awesome-sme-automation only
Status: Plan first. No commit made in this pass.

## 1. What you mean, restated

Combine the best open-source projects into one standing application that automates
procedures from candidate selection to payroll, plus digital marketing, audit, and
financial-ready reporting. Basically everything open source a general company would use.

- Phase 1: one standing application, best open-source tool behind each business process,
  connected so data flows once, end to end.
- Phase 2: use open-source code and code from existing solutions where the licence
  actually allows the intended use. Visible code is not the same as reusable code.
- Phase 3: rebuild modules better, more efficient and more automated, as boutique
  solutions, replacing Phase 1/2 components one at a time without breaking data or workflows.

Working loop, per your instruction: audit, research, plan, build, audit, research,
update plan, build, continue. Foundations first. This is a long build.

TreadFleet note: you have an application started there, standalone tracking only,
nothing automated yet. Under your only-SME-repo rule I have not touched that repo.
The SME repo already uses TreadFleet, a commercial tire service in Canada, as its
worked example, with a Supabase stack implied.

## 2. Audit of the SME repo today

Verified by reading the repo on 2026-12-26.

### What exists

- A curated catalog, not an application. No app code, no database schema, no deployment.
- `catalog.json`: 42 tools, 10 categories, 2 workflow-template libraries, 4 starter stacks.
  Categories: workflow automation (5), AI assistants (4), finance/invoicing/accounting (3),
  all-in-one ERP (3), documents/PDF/e-signature (5), CRM/sales/marketing (7),
  customer support (3), inventory/warehouse/supply chain (3), HR/time/projects (4),
  data/dashboards/internal tools (5).
- `data/notes.json`: use case, pros, cons per tool. `data/github.json`: cached live data.
- `scripts/build.py`: regenerates `README.md` from catalog + notes + live GitHub data.
  A tool stays listed only if not archived and committed within 180 days.
  Keep-last-good cache on API failure. This is good, simple, and worth keeping.
- `.github/workflows/refresh.yml`: weekly refresh automation.
- `docs/USE-CASES-FIELD-SERVICE.md`: the strongest asset in the repo. Tool-by-tool
  licence verdicts for TreadFleet, read from LICENSE files, with a clear rule:
  run internally, run as a separate API service, or build into a product you sell
  are three different licence questions. Build core, integrate commodity, run ops on the rest.
- `LICENSE`: CC0 1.0 for the catalog itself.
- Starter stacks: Back office in a box, Sales and support team,
  Operations and inventory, Private AI for the whole company.

### Gaps against your vision

1. No candidate selection / ATS module. HR category has Frappe HR, OrangeHRM, Kimai, Plane.
   Recruitment is a plugin or module there, not a dedicated pipeline.
2. No payroll decision. Frappe HR includes payroll and taxation, OrangeHRM Community
   does not include payroll runs. No country tax rules are chosen. The field-service doc
   says payroll stays with a Canadian payroll provider. That conflicts with
   candidate-to-payroll automation unless payroll means prepare, calculate, approve,
   and export to a provider first, file/pay later.
3. No audit module. Documents and e-signature exist, but no immutable audit log,
   approval trail, retention, or financial audit pack is defined.
4. No identity, tenancy, or permissions foundation. Nothing decides single company
   vs multi-company, roles, or who can see candidate, payroll, and finance data.
5. No canonical data model. Each catalog tool has its own database. Without our own
   entities and IDs, combining them creates 42 silos with sync scripts between them.
6. Licence data is not structured. Catalog entries carry repo, name, category, runs,
   replaces, ai. Licence comes live from GitHub SPDX, with "check terms" for
   source-available tools. The real verdicts live only in the field-service doc,
   for one example business. Phase 2 needs a licence register per tool and per use.
7. No integration contracts. No APIs, webhooks, events, idempotency, retries,
   or failure handling are defined between tools.
8. No deployment, backup, security, or observability foundation. Every added service
   is another thing to host, patch, back up, and secure. The field-service doc says this plainly.
9. No tests. build.py is untested. That is fine for a catalog, not for payroll or finance.
10. README is generated. Any hand edit to README will be overwritten by build.py.
    Plan and architecture docs must live in docs/, not README, until build.py is updated.

### What to keep

- The catalog and weekly freshness check. It becomes the research register for Phase 1/2.
- The licence-first verdict method in the field-service doc. Extend it to every module.
- The build vs integrate vs ops distinction. It prevents rebuilding commodity software
  before the core exists.

## 3. Research findings for the gaps

Checked 2026-12-26. Licence and activity must be re-read from each repo before adoption.

### Candidate selection / ATS

- OpenCATS: dedicated ATS, PHP/MariaDB, MPL 2.0 plus older CATS licence for 2007 code.
  Alive again in 2026, but old code and recent security advisories. Reference or
  internal use first, not a product foundation without a security audit.
- Frappe HR / ERPNext HRMS: job openings and applicants inside HR, GPL-3.0.
  Best if ERPNext/Frappe is the backbone, because candidate becomes employee in one system.
- OrangeHRM Community: recruitment plugin in an HR suite, GPL-3.0, no payroll runs.
- Odoo Recruitment Community: LGPL-3, only sensible if Odoo is the backbone.
- Newer MIT ATS options exist, for example FreeATS. Smaller, need maturity checks.
- Recommendation: do not adopt a standalone ATS first. Build our candidate pipeline
  data model, evaluate Frappe HR recruitment against it, and only add a dedicated ATS
  if screening volume demands it. AI screening needs human review, bias checks,
  candidate privacy, and deletion rules from day one.

### HR and payroll

- Frappe HR: GPL-3.0, employee lifecycle, leave, attendance, payroll, taxation,
  salary structures, tax slabs, salary slips. Runs on ERPNext, so payroll can post
  to accounting. Ready-made tax rules are deepest for India and UAE in some sources;
  other countries need configured rules. It calculates pay, it does not pay staff
  or file payroll taxes by itself.
- TimeTrex Community: AGPL-3.0, workforce management plus payroll, with US and
  Canadian tax tables, direct deposit files, W-2/T4 in community sources.
  Strongest Canada/US payroll candidate to research properly, heavier to run.
- Horilla: LGPL-2.1, Django HR with recruitment and payroll in the free edition.
  Worth a spike if a Django/Python core is chosen.
- Odoo Community and OrangeHRM Community: payroll is not in the free/community core.
- Recommendation: Phase 1 payroll = time, salary structure, calculation, approval,
  payslip, accounting journal, and export/file for a payroll provider or bank.
  Direct tax filing and money movement are a later, regulated step, country by country.
  Canada first if TreadFleet is the first real user, US second.

### Identity and tenancy

- Keycloak: Apache-2.0, OIDC/OAuth2/SAML, realms and organizations, mature, no paid edition.
- authentik: MIT core, OIDC/SAML/LDAP/RADIUS/SCIM and proxy outpost, friendly for
  putting SSO in front of self-hosted tools, enterprise features paid.
- ZITADEL: AGPL-3.0 core, organizations and multi-tenancy built in for B2B SaaS.
- Recommendation: decide tenancy before choosing. Single company per install
  favours authentik or Keycloak. Selling to many companies favours Keycloak or ZITADEL.
  Our own app must still own roles and permissions per module; SSO alone is not authorization.

### Workflow and automation

- n8n: excellent internal automation, fair-code licence restricts embedding/reselling.
  Ops use, as the field-service doc already decides.
- Activepieces: MIT core, embeddable customer automations later.
- Windmill / Node-RED: code-first jobs and device/telematics events respectively.
- Recommendation: our core owns business workflows and state. Workflow engines
  connect external apps and notify people. Never let a workflow tool become the
  system of record for candidate, employee, payroll, or invoice state.

### Finance, reporting, audit

- ERPNext accounting, Bigcapital double-entry, Akaunting, Invoice Ninja quote-to-cash.
  Licence verdicts already in the repo: several are reference or internal only
  if this becomes a product for customers. Export to QuickBooks/Xero remains a
  real customer requirement.
- Metabase internal analytics, Superset Apache-2.0 alternative. Customer-facing
  dashboards should be built in-app if embedding is paid or restricted.
- Audit is ours to build: append-only event log, who did what, before/after,
  approval chain, document hash, retention, export pack for accountant/auditor.
  No catalog tool gives this across all modules.

## 4. Foundation decisions, before building features

These must be settled first, in this order. Each gets a short decision record in docs/.

1. First user: TreadFleet as design partner, or a general SME with no named user?
   Recommendation: TreadFleet first for real workflows, general data model underneath.
2. Product or internal system: run one company, or sell/host for many companies?
   This decides tenancy, licences, support, and pricing. Recommendation: build
   single-company clean, multi-company ready, do not sell hosting until payroll,
   security, and backups are proven.
3. Country order: Canada first, US second, based on TreadFleet and your base.
   Payroll, tax, e-signature, privacy, and candidate rules follow country.
4. Backbone: build our modular core on Postgres, integrate ERP/HR/CRM tools around it,
   or adopt ERPNext/Frappe as the backbone and build on it?
   Recommendation: our core owns identity mapping, canonical entities, workflow state,
   audit, and integrations. ERPNext/Frappe HR is the leading Phase 1 module behind
   an adapter, not the owner of our data model. This keeps Phase 3 replacement possible.
5. Stack: continue Supabase/Postgres implied by TreadFleet, or plain Postgres plus
   our own API? Recommendation: Postgres as system of record either way.
   Avoid depending on a hosted service for payroll/finance data without an exit plan.
6. Licence policy: internal use, separate service, embed, fork, or rebuild, per tool.
   No code is copied until its licence register entry is approved for that exact use.
7. Data and privacy: candidate, employee, payroll, and finance data classification,
   retention, deletion, export, backup, and who can access what.

## 5. Target architecture

One standing application to the user. Modular underneath.

- Shell: one login, one navigation, company settings, users, roles, module home pages.
- Core: canonical entities and IDs for company, person, candidate, employee, customer,
  vendor, product/service, job/work order, invoice, payment, document, approval, event.
- Modules: recruiting, onboarding, HR, time, payroll prep, CRM, marketing, sales,
  invoicing, inventory/operations, support, documents/signing, accounting export,
  reporting, audit, AI assistant.
- Adapters: one adapter per external tool, for example Frappe HR, Twenty, Mautic,
  listmonk, Paperless-ngx, DocuSeal, Chatwoot, Cal, InvenTree, Metabase.
  Adapters translate to core entities. Modules never talk directly to each other
  through another tool's database.
- Events: append-only domain events with outbox, idempotency keys, retries,
  and dead-letter handling. Example: candidate.hired creates employee, onboarding
  tasks, document requests, and payroll setup, each step tracked and reversible.
- Workflow: approvals and state machines in core. n8n/Activepieces for external
  notifications and customer automations.
- Documents: Paperless-ngx as separate service, core stores metadata, hash,
  retention, and links to person/company/job/invoice.
- Reporting: read models from core events and module data. Financial-ready means
  reconciled totals, period close, export pack, and audit trail, not just charts.
- AI: assistant over documents and data with citations, human approval for
  candidate, payroll, finance, and customer-facing actions. Evaluation harness
  before any extraction or screening automation goes live.
- Deployment: Docker Compose first, one small server, automated backups,
  restore drills, health checks, logs, metrics, update runbook per service.
  Kubernetes only when a real customer load demands it.

## 6. Module map: Phase 1, 2, 3

| Process | Phase 1 integrate | Phase 2 use/fork if licence allows | Phase 3 boutique rebuild |
|---|---|---|---|
| Candidate selection | Frappe HR recruitment or our pipeline over core data | MIT ATS components, OpenCATS as reference | Screening, scheduling, scorecards, candidate portal |
| Onboarding | Core tasks + DocuSeal + Paperless-ngx | Form/signature components | Role-based onboarding packs by country |
| HR records | Frappe HR or OrangeHRM behind adapter | HR data models | Employee record, org chart, policies |
| Time and attendance | Kimai reference, Frappe HR attendance | Timesheet components | Shift, overtime, job costing |
| Payroll | Calculate, approve, payslip, journal, provider/bank export. Research TimeTrex for Canada/US | Payroll rule engines where licence allows | Country payroll packs, filing integrations |
| CRM and sales | Twenty internal, EspoCRM/Krayin alternatives | MIT CRM components | Pipeline tied to jobs, invoices, support |
| Digital marketing | Mautic journeys, listmonk newsletters | Campaign components | Consent, segmentation, attribution to revenue |
| Invoicing and payments | Invoice Ninja reference/internal, core invoice model | Quote-to-cash components | Recurring, reminders, portal, tax by country |
| Accounting | ERPNext/Bigcapital behind adapter, QuickBooks/Xero export | Double-entry components | Ledger, period close, accountant pack |
| Inventory and ops | InvenTree, frePPLe later, TreadFleet tracking as ops module later | Inventory models | Stock, serial/DOT, demand planning |
| Support | Chatwoot shared inbox | Messaging components | Job-linked customer communication |
| Documents and signing | Paperless-ngx + Paperless-AI, DocuSeal | OCR/tagging components | Audit-ready document vault |
| Reporting | Metabase internal, in-app customer dashboards | Charting components | Financial, HR, ops reporting packs |
| Audit | Build in core from day one | None, this is core | Auditor portal, evidence packs |
| AI assistant | AnythingLLM/Open WebUI internal, Dify only with licence care | MIT RAG/agent components | Guarded assistants per module |

## 7. Build slices, in order

Each slice follows the loop: audit, research, plan, build, audit, research,
update plan, build. No slice is done without tests, licence entry, backup/restore
check where data is involved, and an updated plan.

### Slice 0: Foundations, no features yet

- Decision records for section 4.
- Licence register format, added to catalog data.
- Canonical entity and event model, ID strategy, tenancy, roles/permissions.
- Repo structure for app code separate from catalog, CI, tests, lint, secrets handling.
- Deployment skeleton, backups, restore drill, observability.
- Audit log and approval primitives.

### Slice 1: People pipeline, candidate to employee

- Job opening, candidate, application, interview, scorecard, offer, hire.
- Hire event creates employee, onboarding tasks, document requests.
- Candidate privacy, retention, deletion, human review for any AI screening.

### Slice 2: Employee to payroll-ready

- Employee record, contract, time, leave, salary structure, payroll run,
  approval, payslip, accounting journal, provider/bank export.
- Canada rules first if TreadFleet is first user. No tax filing claim until proven.

### Slice 3: Customer to cash

- Lead, customer, quote, job/work order, invoice, payment, reminder, support thread.
- Marketing consent, campaign, attribution to won work.

### Slice 4: Money and audit

- Accounting adapter or ledger, period close, reconciliation, financial reports,
  audit pack export, document vault links.

### Slice 5: Operations

- Inventory, purchasing, suppliers, job costing. TreadFleet tracking integration
  only if you lift the repo restriction or bring its requirements here.

### Slice 6: Boutique replacements

- Replace one Phase 1/2 module at a time behind the same adapter contract.
  Measure efficiency and automation gain before and after. Keep rollback.

## 8. Risks and honest limits

- Payroll and tax are regulated and country-specific. Calculation is not filing,
  and filing is not paying people. Each country needs verified rules and an accountant review.
- Candidate and employee data are sensitive. Privacy, retention, access control,
  and AI screening fairness are foundation work, not later polish.
- Licences decide product shape. AGPL, GPL, fair-code, BSL, and Elastic tools can be
  run internally or as separate services in many cases, but embedding or reselling
  is different. Phase 2 code reuse needs a per-tool, per-use legal check.
- Integration count is the real cost. Every service adds hosting, patching,
  backup, monitoring, and upgrade work. Add modules only when a workflow needs them.
- ERP backbone lock-in. If ERPNext/Odoo owns the data model, Phase 3 becomes a rewrite
  of everything. Adapters and canonical entities prevent that.
- General company scope is huge. A named first user and one end-to-end pipeline
  beat building every module shallowly.

## 9. Decisions I need from you

1. First user: TreadFleet, or general SME first?
2. Internal system first, or product to sell/host for other companies from the start?
3. Canada payroll first, US first, or both?
4. Backbone: our core plus adapters, recommended, or build inside ERPNext/Frappe?
5. TreadFleet: keep repo untouched and bring requirements here, or lift the restriction later?

## 10. Immediate next step, on your approval

Commit only to Punch-k/awesome-sme-automation:

- docs/PLAN.md, this plan, cleaned for the repo
- docs/DECISIONS.md, foundation decision records to fill in
- docs/LICENCE-REGISTER.md, format plus current catalog verdicts
- No app code yet, until Slice 0 decisions are answered

## 11. Slice status update (2026-12-28)

Done: workspace UI wired to FastAPI same-origin with local-demo fallback;
candidate->employee->payroll-approve and deal->invoice->paid flows persist
in the database with audit events; hire/win idempotent; object allowlist.
Identity add-on: Keycloak OIDC token verification (JWKS), role permissions
per object, company_id tenancy enforced on every query, /api/me, Keycloak
compose profile. Browser OIDC login added 2026-12-29 (Authorization Code + PKCE S256,
refresh, logout). Realm provisioning as code added 2026-12-30
(platform/identity/sme-realm.json, imported on Keycloak first start).
Next slice: first module adapter (Frappe HR/Horilla HR+payroll rules).
