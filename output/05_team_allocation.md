# Deliverable 6 — Team Allocation

Consistent with the WBS effort rollup (`output/03_wbs.xlsx`, ~465 person-days
upper-bound) and the architecture components (`output/06_architecture.md`). Every
architecture component has an owning role. FTE is rough and pilot-phase oriented.

| Role | Seniority | FTE | Phase(s) | Owns / Rationale | Provenance |
|------|-----------|-----|----------|------------------|------------|
| Solution Architect | Senior | 1.0 | Discovery→Run | Owns the architecture, the **API Gateway** and **Customer Identity Service** design, POS spike, AD-1..AD-8 | `[architect-rec]` `[RFP §5.1 p.2]` |
| Delivery Manager | Senior | 1.0 | All | Plan, client governance, pilot MoSCoW descope; timeline realism | `[RFP §7.2 p.3]` R-5 |
| Business Analyst | Mid | 0.5 | Discovery→Build | Requirements, integration-contract workshops | `[RFP §5 p.2]` Q-09 |
| Backend Engineer | Senior + Mid (2) | 2.0 | Build | **Loyalty Points Engine**, identity, queue-buffered write path (NFR-1) | `[RFP §2.3 FR-2 p.1-2]` AD-5 AD-6 |
| ML/Backend Engineer | Senior | 1.0 | Build | **Personalization Service** and **Edge Offer Cache** (pilot: segment offers) | `[RFP §2.4 p.1]` AD-1 Q-01 |
| Full-stack Engineer | Mid | 1.0 | Build | **Campaign and Rules Console** (marketing self-service, FR-3) | `[RFP §2.6 FR-3 p.1-2]` Q-10 |
| Mobile Engineer | Senior + Mid (2) | 2.0 | Build | **Mobile App** iOS/Android (FR-1, i18n) | `[RFP §2.1 FR-1/FR-5 p.1-2]` |
| Frontend Engineer | Mid | 1.0 | Build | **Web Portal** (parity, i18n) | `[RFP §2.2 p.1]` |
| Integration Engineer | Senior + Mid (2) | 2.0 | Build | **Integration Layer** — POS (RetailOne), SAP Commerce Cloud, Salesforce Marketing Cloud, SAP S/4HANA | `[RFP §5 p.2]` R-1 R-8 |
| Data Engineer | Senior | 1.0 | Discovery→Build | **Data Migration** (4.2M records) + **Reporting and Analytics** | `[RFP §2.7 FR-6 p.1-2]` R-4 |
| DevOps/SRE Engineer | Senior | 1.0 (→0.5 run) | Foundation→Run | **Azure Platform (EU)**, multi-AZ HA/DR (RTO4h/RPO15m), 24x7 ops yr1 | `[RFP §4 §6.2 p.2-3]` AD-2 AD-3 Q-03 |
| Security Lead | Senior | 0.5 | Cross-cutting | GDPR/DPIA, EU residency, encryption (NFR-4, C-5) | `[RFP §4 §6.4 p.2-3]` R-7 Q-08 |
| QA Engineer | Mid (2) | 1.5 | Build→UAT | Functional/integration/**load test to NFR-1/NFR-2**, locale matrix | `[RFP §7.4 p.3]` R-2 |

**Peak pilot team ≈ 15.5 FTE**, tapering to a lean managed-operations team
(DevOps/SRE + partial Backend + DM) for the first-year 24x7 run per C-3 / Q-04.

## Coverage check (every component has an owner)

- **Mobile App** → Mobile Engineer · **Web Portal** → Frontend Engineer
- **API Gateway** / **Customer Identity Service** → Solution Architect + Backend
- **Loyalty Points Engine** → Backend Engineer · **Campaign and Rules Console** → Full-stack
- **Personalization Service** / **Edge Offer Cache** → ML/Backend Engineer
- **Integration Layer** → Integration Engineer · **Data Migration** / **Reporting and Analytics** → Data Engineer
- **Azure Platform (EU)** / HA/DR / ops → DevOps/SRE Engineer · Security → Security Lead

_Self-check: FTE consistent with WBS workstreams; every component owned; the HA/DR
and ops the architecture promised (AD-3) are staffed (DevOps/SRE), avoiding the
"Kubernetes but no DevOps" inconsistency._
