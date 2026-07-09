# P6 — Team Allocation (All-In-One Platform)

Consistent with the WBS effort rollup (`output/03_wbs.xlsx`) and the P4 architecture. **Effort basis (one convention):** MVP + cross-cutting ≈ **965 MD midpoint** (728 low / 1202 high, incl. the W30 contingency line); Phase 2 ≈ **170 MD midpoint** (125 low / 215 high). The Rollup sheet's **TOTAL 1417 MD is the sum of high-end estimates**, not the midpoint. `[architect-rec]` FTEs are the **MVP peak** shape over the ~9-month (to a Q1-2024 go-live; ~11-12 months to a Mar-2024 go-live) Apr-2023 start window `[RFP §3.3 p.13 / §5.4 p.24]`; average staffing is lower (build is front-loaded after Sprint 0). Every architecture component maps to an owning role (§ Component ownership below). **Pricing note:** staffed cost must be derived from **FTE × duration**, not the WBS-MD total — oversight/front-loaded roles (Solution Architect, DM, BA, UX, Security) are funded by calendar and make WBS-MD an ~10-25% undercount of staffed cost. `[architect-rec]`

## Team table

| Role | Seniority | FTE (MVP peak) | Phase(s) | Rationale (WBS + components) | Provenance |
|------|-----------|:--------------:|----------|------------------------------|------------|
| **Solution Architect** | Lead | 1.0 | All | Owns W01 discovery/Sprint 0 and end-to-end design of all 19 components; guards the <1s rule, ERONE-as-master and design-for-failure decisions. | [RFP §6 p.25-28] AD-1..AD-15 |
| **Delivery Manager** | Senior | 0.7 | All | W25 governance + W26 hypercare/handover; agile ceremonies, release management, client-dependency (RACI) management. | [RFP §4.4.II/III p.17] R-15/R-16 |
| **Business Analyst / PO liaison** | Senior | 0.75 | MVP | W27: refine the MVP backlog behind "90%", detail user stories & acceptance criteria, run UAT. | [RFP §4.4.II p.17] R-04; Q-01 |
| **UX/UI Designer** | Senior | 1.0 (front-loaded) | MVP (Sprint 0-mid) | W02 **design-system build** from zero (Figma not available) + WCAG 2.1 AA foundations for **User Web App**, **Client Web App**, **CS/Sales Backoffice**. | [insight] AD-15; NFR-6 |
| **Frontend Engineers** | 1 Senior + 1-2 Mid | 2.5 | MVP | W03 **User Web App**, W04 **Client Web App**, W05 **My App Web Frames**, W06 **CS/Sales Backoffice** (React). | [RFP §5.2-5.3 p.19-23] AD-1/AD-2 |
| **Native Mobile Engineer** | Mid/Senior | 0.5 | MVP | W31 **Native Mobile Settlement** in the Global App (client requires native settlements), coordinated with the Global App team. | [insight] AD-3; R-10 |
| **Backend Engineers** | 1 Senior + 1 Mid | 2.0 | MVP | W07 **Orchestration Backend**, W08 **Async Worker**, W09 **SAML SSO**, W10 **Contentful CMS**, W11 **Portal Data Store**, W12 **Redis Cache**, W14 **Blob Storage**. | [RFP §3.1 p.12] AD-4..AD-11 |
| **Integration Engineer** | Senior | 1.0 (→2.0 Phase 2) | MVP + Phase 2 | W15 **Integration Adapters**–ERONE, W16 Personio/Maps, W13 **Notification Service** (InfoBip), W19 ERONE migration; Phase 2 adds Salesforce + remaining adapters + full migration. | [insight]/[RFP glossary p.5-7] AD-6/AD-7; R-01 |
| **DevOps / Platform Engineer** | Senior | 1.0 | All | W23 provisions **CDN**, **API Gateway**, **Redis Cache**, **Blob Storage**, **Key Vault** on Azure PaaS + Azure↔DXC connectivity + CI/CD; W24 **Matomo Analytics** tags + **Audit & Logging**; W29 HA/DR. | [RFP §6.6-6.8 p.27-28] AD-12/AD-15; NFR-12 |
| **Security Lead** | Senior | 0.4 | All (part-time) | W21: GDPR/EU-region, **Key Vault**, no-PAN delegation, ISO 27001-aligned controls, Checkmarx; reviews **SAML SSO** + **Portal Data Store** encryption. | [RFP §4.4.IV.c p.17] AD-13; R-07/R-09 |
| **QA Engineer** | Mid/Senior | 1.5 | MVP | W22: unit/system/NR/bench tests across all components, **accessibility/WCAG** testing, <1s performance validation across cross-cloud calls, UAT. | [RFP §6.4 p.27] NFR-9/NFR-1; R-12 |

**MVP build/test peak ≈ 11.3 FTE** `[architect-rec]` (the table's FTE column sums to 12.35, but the UX Designer's 1.0 is front-loaded into Sprint 0→mid and has largely ramped off by the build/test peak: 12.35 − 1.0 ≈ 11.3); blended average over the window ≈ **5-6 FTE**, consistent with the ~965 MD MVP+cross-cutting midpoint. Phase 2 shifts weight to Integration/Migration (Integration Engineer → 2.0) and reduces frontend.

## Component ownership (every architecture component → a role)

| Component | Owning role | Component | Owning role |
|-----------|-------------|-----------|-------------|
| User Web App | Frontend | Contentful CMS | Backend |
| Client Web App | Frontend | Portal Data Store | Backend (+ Security) |
| My App Web Frames | Frontend | Blob Storage | Backend |
| Native Mobile Settlement | Native Mobile Engineer | Redis Cache | Backend |
| CS/Sales Backoffice | Frontend | Notification Service | Integration |
| CDN | DevOps/Platform | Integration Adapters | Integration |
| API Gateway | DevOps/Platform | Audit & Logging | DevOps/Platform |
| Orchestration Backend | Backend | Key Vault | DevOps/Platform (+ Security) |
| Async Worker | Backend | Matomo Analytics | DevOps/Platform |
| SAML SSO | Backend (+ Security) | | |

## FTE-vs-effort consistency check
- Frontend 2.5 FTE ↔ W03-W06 ≈ 207 MD midpoint over the build window (2 SPAs + backoffice) — coherent.
- Backend 2.0 FTE ↔ W07-W14 ≈ 164 MD.
- Integration 1.0 FTE ↔ W13/W15/W16/W19 ≈ 102 MD MVP (rises in Phase 2 for W17/W18/W20/W28).
- DevOps 1.0 FTE ↔ W23/W24/W29 ≈ 61 MD but spans the full window (provisioning + run readiness).
- QA 1.5 FTE ↔ W22 ≈ 55 MD concentrated in the test window.
- No component is unstaffed; no role is funded without a WBS workstream.

## Ownership, knowledge transfer & client-side expectations
- **Handover/exit:** the RFP requires exit-period notice, handover, and support/handover approaches — covered by the **Delivery Manager** (W26 hypercare + runbooks + KT) and a defined L1/L2/L3 run model `[RFP §6.11 p.29 / §4.4.II.b p.17]` (R-16).
- **Client-provided:** Product Owner, business & integration SMEs, security/legal contacts, and access provisioning to Azure/Jira/Azure DevOps (client-managed) and HR data via Personio — a Sprint-0 dependency `[insight]` (Q-18/Q-16 follow-ups); tracked by the **Delivery Manager** (R-15).
- **Governance:** agile on client-managed Jira + Azure DevOps, Sonar/Checkmarx gates, staged approvals `[RFP §6.6/§6.10 p.27-28]`.

## Open staffing items
- **Native Mobile Engineer** scope depends on the Global App team's contract (R-10) — could rise if the Global App requires more than settlement flows.
- **Integration Engineer** ramps to ~2.0 in Phase 2; if the fulfillment-through-ERONE assumption (A-P4-01) is false, MVP integration load (and this role) rises earlier.
- **Security Lead** at 0.4 FTE assumes ISO 27001-*aligned* (not full certification); a certification mandate would increase it (R-09).

_Self-check: FTEs trace to WBS effort; every component has an owning role; RFP handover/ownership expectations captured with provenance; no unsourced staffing claim._
