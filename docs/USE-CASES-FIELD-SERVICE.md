# Worked example: which of these tools a new field-service SME can actually use

**Example business:** commercial tire service in Canada (TreadFleet). Crews of 1-15 technicians serve trucking fleets through road calls and yard checks. The business has **two sides**:
- the **shop/technician side:** dispatch, work orders, torque records, inventory, invoicing
- the **fleet side:** assets, tire lifecycle, inspections, approvals, cost per km, compliance

Assessed 2026-11-30. Licences were read from each repository's LICENSE file, not from GitHub's label.

## The rule that decides everything: licence vs. how you use the tool

| You... | Licences that allow it |
|---|---|
| **Run the tool for your own business** (internal use) | Almost all of them, including source-available ones (n8n Sustainable Use, Elastic 2.0, BSL) |
| **Run it as a separate service your product talks to over an API** (unmodified) | Open-source licences incl. GPL/AGPL. AGPL only obliges you to share *your changes to that tool*. |
| **Build it into your product or offer it to your customers** | Only permissive ones (MIT, Apache-2.0, LGPL as a library), or a paid commercial/embed licence |

So "open source" does not mean "free to embed in a product you sell". n8n, Invoice Ninja, Dify, Akaunting and NocoDB all restrict that.

## Tool-by-tool verdict for the example business

**Legend**
- **PRODUCT:** integrate into the product customers use
- **OPS:** use internally to run the business
- **REF:** study its data model or features, don't adopt
- **SKIP:** not useful here

| Tool | Licence (from LICENSE file) | Verdict | Concrete use in the example business |
|---|---|---|---|
| n8n | Sustainable Use License (source-available) | **OPS** | Internal automations: pilot-form lead → CRM → welcome email; weekly KPI email; overdue-invoice reminders. **Not** embeddable for customers without an n8n Embed licence. |
| Activepieces | MIT core (EE folder separate) | **PRODUCT (later)** | Embeddable "integrations" page so a shop can wire *its own* flows, e.g. invoice approved → QuickBooks Online, or job done → SMS to the fleet manager. MIT core makes embedding legal. |
| Windmill | AGPL / Apache-2.0 / proprietary EE | SKIP | Overlaps with Supabase scheduled functions already in the stack. |
| Huginn | MIT | SKIP | Superseded by n8n and Activepieces for this use. |
| Node-RED | Apache-2.0 | **PRODUCT (later)** | Ingest **TPMS / telematics** feeds (tire pressure and temperature sensors on fleet trucks) and turn alerts into service requests. This is the fleet side's "tire health" data. |
| Open WebUI | Custom BSD-3 + branding clause | OPS | Private ChatGPT-style assistant for the office (drafting quotes, emails). |
| AnythingLLM | MIT | **OPS** | Internal Q&A over service manuals and SOPs (not for safety-critical numbers; those come from a structured spec table). |
| Dify | Modified Apache-2.0 (multi-tenant restricted) | SKIP for product | Its licence forbids running it as a multi-tenant SaaS without a commercial licence. |
| Langflow | MIT | REF | Prototype extraction flows visually; production stays in code with an evaluation harness. |
| Invoice Ninja | Elastic License 2.0 | **REF** | Can't be offered to customers as a managed service. Use as the **feature checklist** for invoicing: recurring invoices, payment links, client portal, reminders, multi-currency. |
| Akaunting | Business Source License | SKIP | Restricted; customers already use QuickBooks/Xero, so **export to those** instead. |
| Bigcapital | AGPL-3.0 | SKIP | Same reason: integrate with the customer's existing accounting. |
| ERPNext | GPL-3.0 | REF | Data model for parts, serials, warehouses and maintenance visits. |
| Odoo Community | LGPL-3.0 | **REF** | Its **Fleet** module (vehicles, contracts, odometer, services, costs) is a good reference for the fleet side. Field Service is Enterprise-only. |
| Dolibarr | GPL-3.0 | SKIP | Generic ERP; no field-service depth. |
| Paperless-ngx | GPL-3.0 | **PRODUCT (as separate service)** | Archive and OCR fleet POs, delivery slips and vendor invoices, searchable per customer. Run unmodified beside the app and talk to its API. |
| Paperless-AI | MIT | PRODUCT (with Paperless) | Auto-tags documents: which fleet, which unit, PO number. |
| DocuSeal | AGPL-3.0 | **OPS + PRODUCT (separate service)** | OPS: pilot contracts and service agreements. PRODUCT: fleet-manager sign-off on work orders and estimates via its API, unmodified. (A simple in-app signature pad is the lighter alternative.) |
| Documenso | AGPL-3.0 | Alternative to DocuSeal | Pick one. DocuSeal has the simpler embed. |
| Stirling-PDF | MIT core | OPS | Merge and compress PDF packets for audits. The product generates its own PDFs. |
| Twenty | AGPL-3.0 (+ commercial files) | **OPS** | The business's own sales pipeline: pilot crews, fleets prospected, follow-ups. |
| EspoCRM / Krayin | AGPL-3.0 / MIT | Alternatives to Twenty | Pick one CRM. |
| Mautic | GPL-3.0 | SKIP for now | Too heavy at this stage. |
| listmonk | AGPL-3.0 | **OPS** | Product-update and pilot newsletters to fleets and crews. |
| Cal (cal.diy) | MIT | **PRODUCT** | Fleet side: **book yard checks and scheduled services** from the portal; tech availability feeds dispatch. Embeddable, permissive licence. (Road calls stay in dispatch; they're urgent, not booked.) |
| Medusa | MIT (EE separate) | SKIP | Commerce engine; not this business. |
| Chatwoot | MIT core | **PRODUCT** | One shared inbox for fleet managers' **SMS, WhatsApp, email and portal chat**, linked to jobs and units. Fleets already text the shop; this captures it. |
| Zammad / Frappe Helpdesk | AGPL-3.0 | SKIP | Chatwoot covers support at this size. |
| InvenTree | MIT | **REF → possible PRODUCT** | Serial and **DOT-number tracking**, stock locations, parts per job. A model for tire and casing inventory; could back inventory for larger dealers via its API. |
| frePPLe | MIT (community) / commercial | LATER | Seasonal tire demand planning once there are 12+ months of job data. |
| OpenBoxes | EPL-1.0 | SKIP | Humanitarian/warehouse focus. |
| Frappe HR / OrangeHRM | GPL-3.0 | SKIP | Payroll stays with a Canadian payroll provider. |
| Kimai | AGPL-3.0 | REF | The product captures labour time per job itself; Kimai is the reference for timesheet reports. |
| Plane | AGPL-3.0 | OPS (optional) | Internal roadmap and pilot feedback tracking. |
| Metabase | AGPL / commercial (EE) | **OPS**, product only via paid embedding | Internal analytics on the Postgres data. Fleet-facing dashboards (cost per km, tire spend per unit) are built in-app, because Metabase's interactive embedding is a paid feature. |
| Apache Superset | Apache-2.0 | Alternative to Metabase | Permissive; heavier to run. |
| NocoDB | Custom (updated Jan 2026; portions restricted) | Check before use | Spreadsheet view over Postgres. Read the licence first. |
| Appsmith | Apache-2.0 | **OPS** | Back-office admin panels over the Supabase database: pilot onboarding, support tools. |
| ToolJet | AGPL-3.0 | Alternative to Appsmith | Pick one. |

## What the example business should build vs. integrate

- **Build (the core, where it competes):**
  - voice note → work order extraction, with an evaluation harness
  - tire positions, torque records and re-torque reminders
  - per-unit fleet invoicing with Canadian taxes and POs
  - the fleet portal: assets, tire lifecycle, approvals, cost per km
- **Integrate (commodity functions):**
  - **Product:** Cal.com (booking), Chatwoot (messaging), Paperless-ngx + Paperless-AI (documents), DocuSeal (sign-off), Activepieces (customer automations), Node-RED (TPMS/telematics)
  - **Exports:** QuickBooks Online / Xero
- **Run the business on (OPS):** n8n, Twenty, listmonk, AnythingLLM, Appsmith, Metabase, DocuSeal (contracts)

## Honest limits

- Every PRODUCT integration is another service to host and secure. Add them only when pilot customers ask: messaging and booking first, telematics last.
- AGPL services must stay unmodified and separate. If one is ever modified, those changes must be published.
