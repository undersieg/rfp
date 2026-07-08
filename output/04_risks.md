# Deliverable 5 — Risk Register (grounded)

Sorted by severity (Likelihood × Impact, H/M/L). Each risk traces to an RFP gap
or an explicit assumption. Cross-refs to clarification questions (`Q-n`, see
`output/01_questions.md`).

| ID | Risk | Likelihood | Impact | Severity | Mitigation | Owner | Provenance / Q |
|----|------|-----------|--------|----------|------------|-------|----------------|
| R-1 | POS integration method (RetailOne) unconfirmed — could be proprietary, not REST; blocks the ≤200 ms in-checkout personalization | High | High | **Critical** | Early integration spike with RetailOne in discovery; design an anti-corruption adapter; fallback to async offer pre-computation if sync API unavailable | Solution Architect | `[RFP §5.1 p.2]` · Q-01 |
| R-2 | Peak throughput 8,000→16,000 tx/min + ≤200 ms p95 at POS may be unachievable if personalization is synchronous over WAN to cloud | High | High | **Critical** | Edge/store-level caching of pre-computed offers; load test against NFR-1/NFR-2 early; degrade gracefully to segment offers | Solution Architect | `[RFP §4 p.2]` · Q-02, Q-04 |
| R-3 | RTO/RPO undefined but 99.9% + regional-outage recovery expected — HA/DR cost could swing the estimate materially | High | High | **Critical** | Treat as `[assumption]` (RTO 4h / RPO 15min) until answered; price HA/DR as an explicit option; multi-AZ baseline | Delivery Manager | `[RFP §4 p.2]` · Q-03 |
| R-4 | 4.2M-record migration with unknown source format/quality — dirty data derails go-live | Medium | High | **High** | Data profiling spike in discovery; reconciliation + dual-run; migration rehearsal before pilot | Data Lead | `[RFP §2.7 p.1]` · Q-05 |
| R-5 | Fixed pilot deadline (~mid-Nov 2026) vs broad scope (app+web+engine+personalization+4 integrations+migration) | High | High | **Critical** | Descope pilot to core loyalty + POS earn/burn in PL; phase personalization; explicit MoSCoW with client | Delivery Manager | `[RFP §6.1 p.2]` · Q-07 |
| R-6 | Budget undisclosed — proposal may misjudge the scope/cost trade-off the client expects | Medium | High | **High** | Present tiered options (pilot-only / full-PL / multi-country) with transparent effort; seek indicative range | Delivery Manager | `[RFP §6.3 p.3]` · Q-06 |
| R-7 | GDPR + EU data residency — non-compliant hosting/region choice creates legal exposure | Medium | High | **High** | EU-region deployment only; DPIA; data-minimization; encryption at rest/in transit `[architect-rec]` | Security Lead | `[RFP §4,§6.4 p.2-3]` · Q-08 |
| R-8 | Four enterprise integrations (SAP Commerce, Salesforce MC, SAP S/4HANA, POS) — coordination + client-side availability risk | Medium | Medium | **Medium** | Integration contracts confirmed in discovery; mock services; client integration owners named | Integration Lead | `[RFP §5 p.2]` · Q-01 |
| R-9 | Vendor owns ops ≥12 months with small client IT — under-scoped run/support erodes margin | Medium | Medium | **Medium** | Price a managed-operations workstream + KT plan explicitly; SRE staffing in team plan | Delivery Manager | `[RFP §6.2 p.3]` |
| R-10 | Multi-language/currency (PL/SV/EN) underestimated if left to the end | Low | Medium | **Low** | i18n/l10n as a cross-cutting task from day 1; locale test matrix | Tech Lead | `[RFP §3 p.2]` |

**Note on certainty:** R-2/R-3 estimates are ranges pending Q-02/Q-03 answers —
no throughput or DR cost is presented as certain while the data is missing
`[assumption]`.

_Self-check: every risk grounded in an RFP clause or tagged `[assumption]`/`[architect-rec]`; each has likelihood, impact, mitigation, owner._
