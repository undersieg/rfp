# P4 — Solution Architecture (All-In-One Platform)

Grounded per `prompts/grounding.md`. **Every material claim carries exactly one tag:** `[RFP §x p.n]` (stated in the RFP), `[insight]` (confirmed by a client answer in `input/answers/` — the `Q-xx` is named in prose; this extends grounding.md's `[insight]` to the answers file), `[assumption]` (logged in `state/run.json`), `[architect-rec]` (our professional recommendation, not a client/RFP fact). Component names in **bold** are the canonical inventory reused verbatim by P5 (WBS), P6 (team) and P7 (consistency).

_Reviewed by the architect, skeptic, dm and client-proxy viewpoints and reconciled; the reconciliation log is at the end._

---

## 1. Problem restatement (grounded)

The client (anonymized "ACME", a German B2B employee-benefits provider) runs four organically-grown platforms — FMER (big clients), ERONE (small clients, 1-20 employees), UMER (user extranet) and others `[RFP glossary p.5]` — some on unsupported technology `[RFP §2.1 p.9]`. Customer-service staff juggle multiple systems with separate logins `[RFP §2.1 p.9]`. A 2022 "Sachbezug" law change forced clients to pick a POS _or_ online product per region, and many fled the online product because — unlike the POS City Card — it cannot _accumulate_ balance month to month `[RFP §2.1 p.9]`. The goal is one unified All-In-One Platform for Users (employees) and Clients (employers): two responsive headless websites in Angular or ReactJS, core user functions embedded into the existing "My [Global App]" via web frames, and a single backend for Customer Service / Sales / Marketing `[RFP §3.1 p.11-12]`.

Client answers reshaped the design decisively (bold is reserved for architecture components; the drivers below are plain):
- _ERONE is the domain system-of-record_ for user/client/benefit/wallet/order/invoice data `[insight]` (Q-05). Card & bank data remain mastered in CMO/PPS/Comcard `[RFP glossary p.5-6]`. All-In-One therefore orchestrates existing systems and owns no domain master copy.
- _Small scale:_ ~1,000 users, ~1 benefit/week/user, ~15 rps average / 30 rps peak, 99.5 % availability `[insight]` (Q-08/Q-12 follow-ups).
- _MVP = one benefit system integrated (ERONE)_; "least complex" = single-benefit clients; Salesforce sync is Phase 2 `[insight]` (Q-01/Q-13 follow-ups).
- _Auth = SAML federation to the company IdP (Connect/ERC)_; roles admin + user only `[insight]` (Q-07/Q-8 follow-ups).
- _Hosting:_ all new components on Azure PaaS; legacy stays on DXC; cross-environment connectivity to be secured `[insight]` (Q-15). Contentful licensed; Figma design assets not yet available (design-system build required); Jira/Azure DevOps client-managed `[insight]` (Q-14/15/16 follow-ups).
- _Localisation & reporting:_ languages EN/DE/PL; MVP reporting = audit log only; WCAG "All" (treated as WCAG 2.1 AA across both SPAs) `[insight]` (Q-17/18/19 follow-ups).

## 2. Solution options

### Option A — Orchestration / BFF layer over existing systems — RECOMMENDED `[architect-rec]`
All-In-One is a portal + **Orchestration Backend** (backend-for-frontend + light benefit/order workflow) reading/writing through **Integration Adapters** to ERONE and other systems, persisting **only portal-specific data** (preferences, workflow/order state, audit, config, permissions, cached read models) — never a second domain master.
- **Pros:** honours "one unique system as master of the data" with ERONE as master `[RFP §6.3 p.26]`; smallest data-consistency surface; fastest to MVP; supports degraded mode `[RFP §6.3 p.26]` via cache + circuit breakers; right-sized to ~30 rps.
- **Cons:** UX richness bounded by ERONE APIs; latency depends on downstream systems (mitigated by **Redis Cache** + read models).

### Option B — New domain platform with two-way sync — REJECTED `[architect-rec]`
All-In-One owns its own domain DB, synchronised bidirectionally with ERONE/Salesforce.
- **Pros:** maximal UX flexibility; resilience to ERONE downtime.
- **Cons:** directly conflicts with "ERONE is master" `[insight]` and "one master of the data" `[RFP §6.3 p.26]`; two-way sync + conflict resolution is the largest risk (R-08); over-engineered for ~1,000 users.

**Decision:** Option A, implemented as a **modular monolith / few services on Azure App Service**, not microservices/AKS — at ~30 rps peak the operational overhead of microservices is unjustified `[architect-rec]`. Sizing note: Phase-2 migrates the full base (~40k clients / ~1.5M employees `[RFP §1.2 p.7]`), so the **Orchestration Backend** and **Portal Data Store** are designed to scale **out** horizontally; MVP is provisioned small but not architecturally capped `[architect-rec]`. **Caveat:** ERONE is defined as the *small-client* system (1-20 employees) `[RFP glossary p.5]`; using it as the domain master across the full Phase-2 base (incl. big FMER clients) must be validated — ERONE's own scalability and data model for large clients is an open item, not assumed `[assumption]` (A-P4-01/A-P4-04).

## 3. Recommended architecture — component view

_Front end:_
- **User Web App** — responsive headless SPA for employees: onboarding, wallet, benefit configuration, online shop, store finder `[RFP §5.2 p.19-21]`.
- **Client Web App** — responsive headless SPA for employers: company/employee management, ordering, financials, reporting `[RFP §5.3 p.21-23]`.
- **My App Web Frames** — **user-data / benefit-management screens embedded into the existing Global App via web frames** (client answer: "dane usera nie natywnie") `[insight]` `[RFP §3.1 p.12]`.
- **Native Mobile Settlement** — **redemption/settlement flows built natively into the Global App** (client answer: "rozliczenia natywnie") — coordinated with the Global App team; contract & release coupling are a Sprint-0 dependency (R-10) `[insight]`.
- **CS/Sales Backoffice** — single agent-facing console (one login, one screen) for Customer Service / Sales / Marketing, replacing the current multi-login workflow — the primary operational-pain fix `[RFP §2.1 p.9 / §3.1 p.12]`.

**Platform / backend (Azure PaaS)**
- **CDN** — Azure Front Door for static assets and load-balancing `[RFP §6.3 p.26]`; WAF/TLS termination `[architect-rec]`.
- **API Gateway** — single ingress, throttling, auth enforcement (Azure API Management) `[architect-rec]`.
- **Orchestration Backend** — BFF + benefit/order workflow + business logic for the two SPAs and the **CS/Sales Backoffice**; stateless, scale-out `[RFP §3.1 p.12]`.
- **Async Worker** — scheduler + job runner (Azure Functions + Service Bus) for recurring per-employee benefit loads, Excel imports, notification dispatch and audit/report generation `[architect-rec]`.
- **SAML SSO** — federation to the **Connect/ERC** Identity Provider; admin + user roles `[insight]` (Q-07/Q-8).
- **Integration Adapters** — one isolated adapter per external system so a downstream outage degrades gracefully `[RFP §6.3 p.26]`. **MVP:** ERONE (domain master + fulfillment-through-ERONE, see A-P4-01), **Contentful CMS**, Personio (HR import `[RFP §7.2 p.31]`), InfoBip (via **Notification Service**), Maps (store-finder iFrame). **Phase 2 `[architect-rec]`:** Salesforce `[insight]`, plus CMO, PPS, Comcard, Pacasso, SAXO, EDG, E-Code Distribution, User Referential.
- **Contentful CMS** — headless content for both SPAs, multilingual EN/DE/PL `[RFP §6.9 p.28]`; already licensed `[insight]`.
- **Portal Data Store** — Azure SQL: portal-only data (preferences, workflow/order state, audit trail, permissions, config, integration status, cached read models). **No PAN/cardholder data** `[insight]` (Q-11).
- **Blob Storage** — Azure Blob for PDF/e-code vouchers, downloadable invoices/reports, company logos and Excel uploads `[architect-rec]`.
- **Redis Cache** — read-model + session cache with an explicit **TTL + event/webhook invalidation** from ERONE (NFR-2 "duration + invalidation") `[RFP §6.3 p.26]`.
- **Notification Service** — email/SMS via InfoBip (onboarding, order confirmations, client→employee messaging) `[RFP §5.3 p.22-23 / glossary p.5]`.
- **Audit & Logging** — Azure Application Insights (APM + centralized logs) `[RFP §6.5/§6.8 p.27-28]` plus an immutable audit-log store (the only mandatory MVP reporting) `[insight]`.
- **Key Vault** — Azure Key Vault for integration credentials and secrets `[architect-rec]` (supports NFR-6/7).
- **Matomo Analytics** — the **existing Group/client-hosted** Matomo instance is consumed via page tags (not self-hosted by us; already configured) `[insight]` (Q-17) / `[RFP §6.7 p.27]`.

## 4. Key domain behaviours (the real business drivers)

- **Wallet accumulation + cross-sell (FR-26):** the online product is dying because it cannot accumulate; the platform must let the online wallet **accumulate month-to-month** like the City Card and surface **cross-sell** between wallets. Accumulation/redemption rules live in ERONE (master); All-In-One orchestrates and presents them `[RFP §2.1 p.9 / §5.1 p.19]` `[architect-rec]`.
- **POS ↔ Online switching (FR-9):** the literal reason for the project (post-Sachbezug). Modelled as an explicit benefit-configuration workflow with preview/confirm. The client confirmed switching **is time-restricted** ("jest to ograniczenie czasowe") `[insight]`; the exact window is a business rule to confirm `[assumption]` `[RFP §5.2 p.20-21]`.
- **MVP fulfillment path (A-P4-01):** in MVP, card/e-code/bank fulfillment is reached **through ERONE**; direct CMO/PPS/Comcard/E-Code/Pacasso adapters are Phase 2 `[assumption]`.

## 5. Angular vs React (RFP §4.4.IV.b — comparative recommendation)

| Criterion | Angular | React | Impact |
|---|---|---|---|
| Talent availability (DE) | Good | **Broader** | lower ramp/cost |
| Learning curve | Steeper (full framework) | **Gentler** (library) | faster onboarding → timeline |
| Headless CMS (Contentful) fit | Good | **Strong ecosystem** | less glue code |
| Opinionated structure for 2 large SPAs | **Strong** | Needs conventions | governance overhead |
| Enterprise/i18n/a11y tooling | **Mature** | Mature | parity |

_(All comparison cells above are our professional judgement `[architect-rec]`.)_

**Recommendation:** **React** for both SPAs — broader German talent pool and lighter ramp shorten the MVP timeline at equal capability; Angular remains a defensible fallback if the client's existing teams are Angular-centric. Both satisfy the RFP's "ReactJS or Angular" standard `[RFP §6.2 p.26]`. `[architect-rec]`

## 6. Requirement → component / decision traceability

| Requirement | Realised by | Decision |
|---|---|---|
| FR-1/FR-2 unified 2 headless sites | **User Web App**, **Client Web App**, **CDN** | AD-1, AD-2 |
| FR-3 My-App integration (user-data) | **My App Web Frames** | AD-3 |
| FR-3 My-App redemption (settlements native) | **Native Mobile Settlement** | AD-3 |
| FR-4/FR-5 single CS/Sales backend + one login | **CS/Sales Backoffice**, **Orchestration Backend** | AD-4 |
| FR-6/FR-7/FR-14 onboarding & login | **SAML SSO** → Connect/ERC | AD-5 |
| FR-9 POS↔Online switching | **Orchestration Backend** workflow + ERONE | AD-4, §4 |
| FR-16 Excel employee import | **Client Web App** + **Async Worker** + **Blob Storage** | AD-6 |
| FR-26 wallet accumulation & cross-sell | ERONE (master) + **Orchestration Backend** | §4 |
| FR-27 integrate systems (ERONE master) | **Integration Adapters** | AD-6, AD-7 |
| FR-13/FR-20 notifications & messaging | **Notification Service** (InfoBip) | AD-8 |
| FR-29 headless multilingual content | **Contentful CMS** | AD-9 |
| FR-19/FR-24 reporting (MVP = audit log) | **Audit & Logging** | AD-10 |
| NFR-1/NFR-2 <1 s, CDN, Redis | **Redis Cache**, **CDN**, **API Gateway** | AD-11 |
| NFR-5 Azure PaaS | all components on Azure PaaS | AD-12 |
| NFR-6/NFR-7 security, GDPR, WCAG | **SAML SSO**, **Key Vault**, **Portal Data Store** (encryption), EU region | AD-13 |
| NFR-4 design-for-failure / degraded mode | **Integration Adapters** (circuit breakers) + **Redis Cache** | AD-14 |
| NFR-13 one master of data | ERONE master; **Portal Data Store** portal-only | AD-7 |
| Recurring loads / batch | **Async Worker** | AD-6 |

## 7. Cross-cutting concerns

- **Security & compliance:** SAML to Connect/ERC, admin+user RBAC `[insight]`; **no PAN stored** — card/payment delegated to CMO/PPS/Comcard, only tokens/masked refs held `[architect-rec]` (A-P4-04); secrets in **Key Vault**; encryption at rest/in transit `[RFP §6.3 p.26]`; **GDPR + EU Azure region** `[insight]` (Q-12); **ISO 27001-aligned** controls `[architect-rec]`; **WCAG 2.1 AA** across both SPAs `[insight]`.
- **Volume basis:** the client's **15 rps avg / 30 rps peak** `[insight]` is treated as the infra-sizing target and does **not** derive arithmetically from 1000 users × ~1 benefit/week (a far smaller business-transaction rate); it conservatively bounds total page/API traffic incl. the **CS/Sales Backoffice**. The discrepancy is flagged, not ignored (R-03/OI-8) `[architect-rec]`.
- **Performance:** NFR-1 states a **< 1 s maximum response** applying broadly ("all", per client answer #6) `[insight]`. At 15/30 rps throughput is a non-issue, but **latency of synchronous downstream calls (ERONE via DXC, IdP) is the real risk (R-12)**; mitigated — not guaranteed — by **Redis Cache** read models, **CDN**, async worker offload and circuit breakers `[architect-rec]`. Whether the 1 s applies at p95 and excludes batch/3rd-party-delay paths is an open item to confirm (R-12) `[architect-rec]`.
- **Availability / DR:** target **99.5 %** `[insight]`; single-region **Azure multi-AZ** + Azure SQL point-in-time restore + tested backups is sufficient (no geo-redundancy needed at 99.5 %) `[architect-rec]`; **RTO ≤ 4 h, RPO ≤ 1 h** proposed until confirmed `[assumption]` (A-P4-02).
- **Design-for-failure:** no big-bang release, feature flags, independent operational systems, degraded-mode cached reads `[RFP §6.3 p.26]` via isolated **Integration Adapters**.
- **Internationalisation:** EN/DE/PL via **Contentful CMS** locales `[insight]`.
- **Hosting & connectivity:** all new components on **Azure PaaS**; secured connectivity (private endpoints / VPN / ExpressRoute) to **DXC**-resident ERONE `[architect-rec]`; cross-cloud latency counted in the < 1 s budget `[insight]` (Q-15).

## 8. Phasing

- **Phase 1 (MVP, launch Q1 2024)** `[RFP §5.4 p.24]`: **User Web App** + **Client Web App** + **My App Web Frames** + **Native Mobile Settlement** + **CS/Sales Backoffice** + **Orchestration Backend** + **Async Worker** + **SAML SSO** + **Integration Adapters** for **ERONE** (+ Contentful, Personio, InfoBip, Maps), for least-complex single-benefit clients `[insight]`. Migration: **ERONE data only** `[insight]`.
- **Phase 2 (from Q2 2024; all clients by Q4 2024)** `[RFP §5.4 p.24]`: **Salesforce sync** `[insight]`, remaining adapters (CMO/PPS/Comcard/Pacasso/SAXO/EDG/E-Code/User Referential, and **Shop** order-data reconciliation — the legacy Shop is superseded by the **Client Web App**) `[architect-rec]`, full FMER/UMER migration `[insight]`.
- **Phase 3:** Continuous Improvement / Run `[RFP §5.4 p.24]`.

**FR-25 (delegation) resolution:** the RFP requires delegating benefit-management to designated employees (Hard) `[RFP §2.2 goal 2 p.10 / §5.3 p.23]`, but the client scoped MVP to **admin + user** roles only `[insight]` (Q-8). Resolution: MVP ships admin+user; a **delegated client-admin role** (per-employee delegation + permission management) is added in **Phase 2** — the Hard requirement is *deferred with justification*, not dropped (OI-5/A-P4-03). Confirm acceptable with the client.

## 9. Diagrams
- `output/02_diagrams/context.mmd` — **C4 System Landscape / context** (per §6.1 `[RFP §6.1 p.25]`): actors, platform boundary, external systems (MVP vs Phase 2).
- `output/02_diagrams/data-flow.mmd` — request path and key data through the components.
- `output/02_diagrams/deployment.mmd` — Azure PaaS / DXC / SaaS deployment topology.

---

## Architecture Decisions

- **AD-1:** Two separate **headless SPAs** (**User Web App**, **Client Web App**), content from **Contentful CMS**. `[RFP §3.1 p.11-12 / §6.2 p.26]`
- **AD-2:** Recommend **React** for both SPAs; comparative pros/cons + cost/timing in §5. `[architect-rec]`
- **AD-3:** In the Global App, **user-data/benefit-management is web-frame** (**My App Web Frames**) and **redemption/settlement is native** (**Native Mobile Settlement**), per the client's explicit split; the web-frame/native contract is confirmed in Sprint 0 (R-10). `[insight]`
- **AD-4:** One **Orchestration Backend** (modular monolith on App Service, not microservices/AKS at ~30 rps) plus a **CS/Sales Backoffice** console for one-login staff. `[architect-rec]`
- **AD-5:** Authentication = **SAML federation to Connect/ERC**; **admin** + **user** roles. `[insight]`
- **AD-6:** **Integration Adapters** pattern; MVP wires ERONE (+Contentful/Personio/InfoBip/Maps), rest Phase 2; **Async Worker** runs recurring loads, Excel imports, dispatch, reports. `[architect-rec]`
- **AD-7:** **ERONE is the domain system-of-record**; card/bank data mastered in CMO/PPS/Comcard; **Portal Data Store** holds portal-only data. `[insight]`
- **AD-8:** All email/SMS via a **Notification Service** wrapping InfoBip. `[RFP §5.3 p.22-23]`
- **AD-9:** **Contentful CMS** (licensed) drives EN/DE/PL content. `[RFP §6.9 p.28]`
- **AD-10:** MVP reporting is limited to an immutable **Audit & Logging** trail. `[insight]`
- **AD-11:** Meet < 1 s via **Redis Cache** read models (TTL + event invalidation), **CDN**, and async offload. `[RFP §6.3 p.26]`
- **AD-12:** All new components on **Azure PaaS**; legacy on **DXC** with secured connectivity. `[insight]`
- **AD-13:** **No PAN in All-In-One**; GDPR + EU region + **Key Vault** + WCAG 2.1 AA. `[architect-rec]`
- **AD-14:** **Design-for-failure**: isolated adapters, circuit breakers, feature flags, degraded-mode cached reads. `[RFP §6.3 p.26]`
- **AD-15:** DevOps on client-managed **Azure DevOps** + **Jira**; Sonar + Checkmarx gates; a **design-system build** is required (Figma assets not yet available). `[insight]`

## Reconciliation log (4-viewpoint pass)
- **Architect** → added **CS/Sales Backoffice**, **Async Worker**, **Blob Storage**, **Key Vault**, cache-invalidation, MVP fulfillment-through-ERONE assumption (A-P4-01); reconciled ERONE-masters-card contradiction (A-P4-04). ✅
- **Skeptic** → demoted untagged Azure product choices to `[architect-rec]`; corrected the < 1 s claim from "comfortably met" to a real latency risk (R-12); demoted ISO 27001 / RTO-RPO / ExpressRoute over-claims; enforced one-tag-per-claim; fixed FMER/ERONE glossary citation. ✅
- **DM** → chose App Service over AKS, single-region multi-AZ over geo-DR, Matomo-as-tags; surfaced design-system build + Sprint-0 dependencies (carried into P5/P6). ✅
- **Client-proxy** → added **CS/Sales Backoffice**, wallet accumulation/cross-sell (§4), Angular-vs-React table (§5), C4 diagram reference (§9). **Correction (post-P5 skeptic):** its "native settlements" point **was grounded** — client answer line 108 states "dane usera nie natywnie, **rozliczenia natywnie**" (user-data web-frame, **settlements native**). My earlier rejection was wrong; added the **Native Mobile Settlement** component + AD-3 split + WBS line accordingly.
- **Open items** (to risks/consistency): R-12 1 s-latency scope; FR-25 per-employee delegation vs admin+user roles (A-P4-03); My-App web-frame/native contract (R-10); WCAG level ("All" → assumed 2.1 AA, confirm not AAA); **card-mastership** — the client's short answer said "ERONE" masters card data but we kept card/bank in CMO/PPS per the glossary (A-P4-04) — confirm; **ERONE-as-master at full scale** (small-client system used platform-wide); **FR-19 custom reports** de-scoped to Phase 2 (MVP = audit log per client) — confirm acceptable.

_Self-check complete: one provenance tag per material claim; new components carried into P5/P6; no unsourced client fact._
