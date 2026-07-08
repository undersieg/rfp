# Deliverable 0 — Requirements (grounded)

**RFP:** NordMart Retail Group — Customer Loyalty & Engagement Platform (NMRG-2026-014)
**Provenance:** every row tagged per `prompts/grounding.md`. `[RFP §…]` = stated in RFP; `[assumption]` = our stated assumption; `[architect-rec]` = our recommendation.

## Functional Requirements

| ID | Requirement | Hard/Soft | Provenance |
|----|-------------|-----------|------------|
| FR-1 | Enrol, view points balance, redeem rewards across mobile, web, in-store POS | Hard | `[RFP §3 p.2]` |
| FR-2 | Points engine: configurable earn/burn rules, tiers (Standard/Silver/Gold), time-limited bonus campaigns | Hard | `[RFP §3 p.2]` |
| FR-3 | Marketing staff self-serve campaign creation & scheduling (no vendor involvement) | Hard | `[RFP §3 p.2]` |
| FR-4 | Personalization service returns an offer decision to POS inside the checkout flow | Hard | `[RFP §3 p.2, §2.4 p.1]` |
| FR-5 | Multi-language (PL/SV/EN) and multi-currency | Hard | `[RFP §3 p.2]` |
| FR-6 | Reporting dashboards (enrolment, redemption, campaign perf), CSV export | Hard | `[RFP §3 p.2]` |
| FR-7 | Back-office console for campaigns, segments, rewards, dashboards | Hard | `[RFP §2.6 p.1]` |
| FR-8 | Migrate ~4.2M member records + historical points balances from legacy system | Hard | `[RFP §2.7 p.1]` |
| FR-9 | Single shared customer identity across all channels | Hard | `[RFP §5.5 p.2]` |

## Non-Functional Requirements

| ID | Requirement | Hard/Soft | Provenance |
|----|-------------|-----------|------------|
| NFR-1 | ≥ 8,000 loyalty transactions/min at peak; scale to ~16,000/min within 2 years | Hard | `[RFP §4 p.2]` |
| NFR-2 | Personalization→POS decision ≤ 200 ms at p95 | Hard | `[RFP §4 p.2]` |
| NFR-3 | 99.9% availability for customer-facing services | Hard | `[RFP §4 p.2]` |
| NFR-4 | GDPR-compliant handling of customer personal data (EU) | Hard | `[RFP §4 p.2]` |
| NFR-5 | Cloud-based; Azure preferred, alternatives allowed with justification | Soft (preference) | `[RFP §4 p.2]` |
| NFR-6 | Recover from a regional outage (DR) — **RTO/RPO not yet defined** | Hard intent, undefined target | `[RFP §4 p.2]` |
| NFR-7 | Multi-country operation (PL pilot → SE/other 2027) | Hard | `[RFP §4 p.2, §6.1 p.2]` |

## Constraints

| ID | Constraint | Provenance |
|----|-----------|------------|
| C-1 | Poland pilot must launch **before the 2026 holiday season** (~mid-Nov 2026) | `[RFP §6.1 p.2]` |
| C-2 | Full multi-country rollout expected in 2027 | `[RFP §6.1 p.2]` |
| C-3 | Vendor owns operations ≥12 months + knowledge transfer (client IT is small) | `[RFP §6.2 p.3]` |
| C-4 | Budget figure **not disclosed**; present effort/cost transparently | `[RFP §6.3 p.3]` |
| C-5 | EU customer data must remain within the EU (data residency) | `[RFP §6.4 p.3, §4 p.2]` |
| C-6 | Integrate with existing POS (RetailOne), SAP Commerce Cloud, Salesforce Marketing Cloud, SAP S/4HANA | `[RFP §5 p.2]` |
| C-7 | Deliverables must include WBS + effort, team + timeline, warranty/SLA, quality/testing/security approach | `[RFP §7 p.3]` |

## Gaps / Not specified in RFP (feed P2 risks & P3 questions)

- **G-1** POS (RetailOne) integration method — "assumed REST, not confirmed" `[RFP §5.1 p.2]`.
- **G-2** RTO/RPO targets undefined `[RFP §4 p.2]` — drives DR cost/architecture.
- **G-3** Budget undisclosed `[RFP §6.3 p.3]` — cannot size scope-vs-cost trade-off.
- **G-4** Peak-timing & transaction mix behind "8,000 tx/min" (read vs write, POS vs app) `[RFP §4 p.2]`.
- **G-5** Data migration source system format / data quality of 4.2M records `[RFP §2.7 p.1]`.
- **G-6** Preferred hosting region(s) for EU residency; is Azure mandated or preference `[RFP §4,§6.4]`.
- **G-7** Definition of "pilot" scope (which stores / which channels in Nov 2026) `[RFP §6.1 p.2]`.
- **G-8** SLA/warranty depth and support hours expected `[RFP §7.3 p.3]`.

_Self-check: every row above cites an RFP section or is explicitly tagged. No requirement invented; gaps stated, not guessed._
