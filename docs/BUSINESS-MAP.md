# Business map: what is covered, what is missing

The catalog is organised by business function, with special categories inside each
function. This map shows every aspect of a general company, whether the catalog
covers it today, and what still needs research before a tool is added.

Rule: a missing aspect stays listed here until a tool passes the same bar as the
main list. Complete product, self-hostable, maintained within 180 days, licence
shown, honest disadvantage. No weak tool is added just to fill a box.

## Covered today

| Business function | Special categories in the catalog |
|---|---|
| Cross-function | All-in-one ERP |
| People and HR | Recruiting and candidate selection; HR records, onboarding and time; Payroll and benefits; Learning and training |
| Marketing | Marketing automation and email; Website, content and publishing; Web and product analytics |
| Sales and customer | CRM and sales pipeline; Booking, commerce and point of sale; Customer support |
| Finance | Invoicing, accounting and financial reporting |
| Operations | Inventory, warehouse and supply chain; Maintenance, assets and fleet; Projects and work management |
| Admin and office | Documents, PDFs and e-signature; Knowledge, files and collaboration |
| Technology and security | Identity, access and passwords; IT helpdesk and asset register; Monitoring and observability |
| Data, AI and automation | Workflow automation engines; AI assistants and agent builders; Data, dashboards and internal tools |

## Partially covered, needs depth

- **Payroll tax and filing.** Tools calculate pay and produce payslips. Country tax
  tables, filing, remittance and paying staff are separate, regulated steps.
  Canada and US rules need verified research, for example TimeTrex, before any claim.
- **Recruiting depth.** OpenCATS covers the pipeline. Screening, scheduling,
  scorecards, candidate privacy and AI screening fairness need their own design.
- **Procurement and sourcing.** ERP tools include purchasing. Supplier selection,
  RFQ, contracts, spend analysis and vendor performance are not covered as a category.
- **Manufacturing.** ERPNext includes manufacturing. MES, production scheduling,
  quality checks and shop-floor capture are not covered.
- **Finance depth.** Invoicing and accounting are covered. Expense management,
  travel, treasury, banking reconciliation depth, budgeting and forecasting are partial.
- **Marketing depth.** Email, website and analytics are covered. Social scheduling,
  advertising, SEO, reviews and customer data platforms are not.
- **Customer depth.** CRM and support are covered. Customer success, onboarding
  checklists, renewals and churn tracking are partial.
- **Internal communication.** Chatwoot is customer-facing. Team chat, announcements
  and internal comms, for example Mattermost, Rocket.Chat or Zulip, are not listed yet.

## Not built in yet

These aspects of a general company have no catalog category yet. Research next,
in this order, because they block the candidate-to-payroll and audit vision first.

1. **Audit, risk and compliance.** Immutable audit log, approvals, evidence packs,
   GRC, policy management. Likely build in core, integrate document vault.
2. **Legal and contracts.** Contract lifecycle, clause library, obligations,
   renewals, legal intake. Signing alone is not contract management.
3. **Procurement, sourcing and vendor management.** RFQ, supplier onboarding,
   spend cube, scorecards, contract and performance management.
4. **Quality, health and safety.** QMS, inspections, incidents, corrective actions,
   safety training records, compliance checklists.
5. **Manufacturing and production.** MES, work orders, routing, quality capture,
   traceability, planning depth beyond inventory.
6. **Field service and dispatch.** Scheduling crews, route planning, job costing,
   customer approvals, offline mobile capture.
7. **Facilities and real estate.** Leases, space, visitor management, room and
   equipment booking beyond calendar links.
8. **Expense, travel and cards.** Receipt capture, approvals, mileage, travel booking,
   corporate card reconciliation.
9. **Tax, treasury and banking.** Sales tax, payroll tax, bank feeds, cash forecasting,
   payments and collections depth.
10. **Product and engineering.** Product management, roadmaps, PLM, CAD/document
    control, release management.
11. **Sustainability and ESG.** Emissions, energy, waste, supplier and reporting data.
12. **Insurance and claims.** Policies, certificates, incidents and claims tracking.
13. **Pricing and revenue management.** Price lists, discounts, approvals, margin
    guardrails, subscription billing depth.
14. **Data governance and privacy.** Consent, retention, deletion, data catalogue,
    access reviews, backup and disaster recovery as a business process.

## How a missing aspect enters the catalog

1. Audit what the business actually does in that aspect, end to end.
2. Research open-source candidates. Read licence from the repository, not a badge.
3. Check activity, self-hosting, security posture and honest disadvantages.
4. Add category under the right business function, add tool and notes, run
   `python scripts/build.py`, and update this map.
5. For the standing application, decide integrate, use code where licence allows,
   or rebuild boutique later. See [PLAN.md](PLAN.md).
