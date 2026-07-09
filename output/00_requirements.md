# P1 — Requirements (All-In-One Platform RFP)

**RFP:** `RFP_All-in-One_anonymized.pdf` (32 pp., issued 2023-01-16, "ACME" = anonymized client — a German B2B employee-benefits/voucher provider, part of a larger Group).
**Provenance rule:** every row carries exactly one tag. `[RFP §x p.n]` = stated in the RFP; `[assumption]` = not stated, assumed to proceed (logged in ledger); `[architect-rec]` = our judgement. **Type**: **Hard** = "must/shall/required"; **Soft** = "should/prefer/nice-to-have". Section numbers are the RFP's own; pages are the PDF pages.

---

## A. Functional Requirements

| ID | Requirement | Type | Provenance |
|----|-------------|------|------------|
| FR-1 | Deliver a **single unified "All-In-One" platform** replacing the 4 current platforms (Mein-*, *, ONE, Firmenkunden) for two target groups — **Users** (employees) and **Clients** (employers). | Hard | [RFP §2.2/§3 p.10-11] |
| FR-2 | Build **2 responsive headless websites** — one for Users, one for Clients — in **Angular or ReactJS**. | Hard | [RFP §3.1 p.11-12] |
| FR-3 | **Integrate core User functionality (benefit management) into the existing "My [Global App]" mobile app via web frames.** | Hard | [RFP §3.1 p.12] |
| FR-4 | Implement a **backend / business-logic layer** for Customer Service / Sales / Marketing, incl. interconnection to existing systems to process **card orders/loads** and **client invoicing**. | Hard | [RFP §3.1 p.12] |
| FR-5 | **Single backend** for customer service and sales (one system, one login) to cut the current multi-system, multi-credential workload. | Hard | [RFP §2.1/§2.2 p.9-10] |
| FR-6 | **User onboarding**: start via QR code or download link, enter registration code (if QR damaged), verify e-mail, be informed of available benefits, choose first benefit (POS or Online), select/preview redemption region (POS) or partner (Online). | Hard | [RFP §5.2 p.19-20] |
| FR-7 | **User login & account**: email + password login, password reset, sign-up link; edit personal data; logout — **authentication provided by the existing "Connect/ERC" Identity Provider** (offers login functionality + standalone login page), not built from scratch. | Hard | [RFP §5.2 p.20-21 / glossary p.5-6] |
| FR-8 | **User benefit dashboard**: overview of benefits, next loads, transaction history, balance, settings. | Hard | [RFP §5.2 p.20] |
| FR-9 | **User benefit configuration**: switch redemption method **POS ↔ Online**, select redemption area, preview before confirming, visual confirmation of processed changes. | Hard | [RFP §5.2 p.20-21] |
| FR-10 | **Physical/digital card management (POS)**: order a physical card, add/remove digital card to/from wallet, reveal PIN, block card. | Hard | [RFP §5.2 p.20] |
| FR-11 | **Store finder (POS)**: integrate the **existing store locator via iFrame** ("Maps" system). | Hard | [RFP §5.2 p.21 / glossary p.6] |
| FR-12 | **Online shop (Online redemption)**: view per-partner wallet balances and available online partners; redeem full/part balance; preview purchase; view & copy purchased e-code/PDF vouchers. | Hard | [RFP §5.2 p.21] |
| FR-13 | **User notifications**: manage in-app notifications. | Hard | [RFP §5.2 p.21] |
| FR-14 | **Client registration/profile**: onboard via email or **social/HR logins such as Personio**; clear indication of required vs optional data; authenticate via the **Connect/ERC Identity Provider**. | Hard | [RFP §5.3 p.21 / glossary p.5-6] |
| FR-15 | **Client benefit configuration & first order**: overview of order steps; compare benefit types; configure **multiple products in one purchase**; set **amount & frequency of load per employee**; preview costs. | Hard | [RFP §5.3 p.21-22] |
| FR-16 | **Client employee-data upload**: via **direct HR-system connection — Personio is explicitly in scope for the MVP** — via **Excel import** (with cost summary), or **per-employee manual edit** of benefits/frequencies/dates. | Hard | [RFP §5.3 p.22 / §7.2 p.31 / glossary p.5] |
| FR-17 | **Client company data & payment**: enter company data (name, logo, contact); choose payment method; enter rebate code; review & finalize order; accept T&Cs; receive order confirmation + next steps. | Hard | [RFP §5.3 p.22] |
| FR-18 | **Client dashboard**: overview of orders, employees, order history, data; view/edit employee benefits; onboard/delete employees. | Hard | [RFP §5.3 p.22] |
| FR-19 | **Client reporting**: request and download **custom reports** to analyse the benefit program. | Hard | [RFP §5.3 p.22] |
| FR-20 | **Client → employee communication**: send notifications/messages to individuals or groups; create & manage promotional campaigns. | Hard | [RFP §5.3 p.22-23] |
| FR-21 | **Client financials**: transparent view of all financial transactions (costs & payments); download invoices & financial reports; set up and manage benefit budgets. | Hard | [RFP §5.3 p.23] |
| FR-22 | **Client self-service support**: dedicated support team, self-service knowledge base, submit & track support tickets. | Hard | [RFP §5.3 p.23] |
| FR-23 | **24/7 customer service & support through the platform** (stated as a business goal only — not in the MVP core-feature list). | Soft | [RFP §2.2 goal 9 p.10] |
| FR-24 | **Advanced analytics & reporting** so clients can track and measure the effectiveness of their benefit offering (goal-level; the concrete MVP piece is FR-19 custom reports). | Soft | [RFP §2.2 goal 5 p.10] |
| FR-25 | **Delegation & access control**: allow clients to delegate benefit-management tasks to designated employees; manage access controls & permissions. | Hard | [RFP §2.2 goal 2 p.10 / §5.3 p.23] |
| FR-26 | **Multi-benefit / wallet model**: support City Card (POS), E-Codes and PDFs (Online); accumulate balance over time; integrate between benefit wallets; enable cross-selling between products. | Hard | [RFP §3/§5.1 p.11/19] |
| FR-27 | **Interconnect / synchronize with the existing system landscape**: **Connect/ERC** (Identity Provider – login), **Salesforce** (CS & Sales data – future system must sync), **CMO + PPS** banking (card issue/load), **Comcard** (physical-card production), **EDG/Digital Gateway** (user/cardholder data), **E-Code Distribution Platform**, **User Referential**, **Pacasso** (bank debit), **Maps** (store locator), **InfoBip** (email/SMS notifications), **SAXO** (accounting – matches payments↔orders), **Shop** (e-commerce for client orders), **Personio** (HR – MVP). | Hard | [RFP glossary p.5-7 / §3.1 p.12] |
| FR-28 | **Multi-language / multi-country / multi-business-unit** capability by design. | Hard | [RFP §6.3 p.26] |
| FR-29 | **Headless CMS-driven content** for the responsive sites. | Hard | [RFP §3.1/§6.9 p.11/28] |

---

## B. Non-Functional Requirements

| ID | Requirement | Type | Provenance |
|----|-------------|------|------------|
| NFR-1 | **Performance: maximum response duration < 1 second.** | Hard | [RFP §6.3 p.26 / §4.4.IV.f p.17] |
| NFR-2 | **Load-balanced sites**, **CDN for assets**, **performant cache strategy (Redis: duration + invalidation)**, front + server cache. | Hard | [RFP §6.3 p.26] |
| NFR-3 | **Scalable, modern technology stack** on industry standards for faster time-to-market and lower maintenance (also named as an MVP core feature). | Hard | [RFP §2.2 goal 3 p.10 / §2.3 MVP p.10-11] |
| NFR-4 | **Design for Failure**: no big-bang release; feature-flipping; no inter-dependency between operational systems; every system works independently incl. **"degraded mode"**. | Hard | [RFP §6.3 p.26] |
| NFR-5 | **PaaS-by-design on Microsoft Azure** (think PaaS when designing; infrastructure on Azure). | Hard | [RFP §3.1/§6.3 p.12/26] |
| NFR-6 | **Security & data protection are permanent design concerns**; encrypted data & transactions; access controls/permissions; security-incident notification. | Hard | [RFP §6.3 p.26 / §5.3 p.23] |
| NFR-7 | **Cybersecurity, ISO & data-privacy** approach required; German/EU benefit data ⇒ GDPR. | Hard | [RFP §4.4.IV.c p.17]; GDPR applicability `[assumption]` |
| NFR-8 | **Security scanning: Checkmarx**; **code-quality scanning: Sonar** (no blocker/critical issues allowed). | Hard | [RFP §6.3/§6.6 p.26-27] |
| NFR-9 | **Testing quality bar**: unit tests up-to-date covering all new code; system tests; test plan; NR (non-regression) tests; stakeholder feature validation; bench testing. | Hard | [RFP §6.4 p.27] |
| NFR-10 | **Centralized logging (AppInsights)**; each feature ships with support + functional logs; alerting & dashboards configured. | Hard | [RFP §6.5 p.27] |
| NFR-11 | **Monitoring / APM: Azure Application Insights**. | Hard | [RFP §6.8 p.28] |
| NFR-12 | **Release governance**: develop & master branches protected by PR (code review, Sonar, Checkmarx, code coverage); YAML pipelines (build + infra-as-code); staged approvals (testers after UAT, prod/test manager after staging, PO + lead dev before production). | Hard | [RFP §6.6 p.27] |
| NFR-13 | **"One unique system as master of the data"**; align processes across stakeholders; **no custom/dedicated process per customer**. | Hard | [RFP §6.3 p.26] |
| NFR-14 | **Responsive across web and mobile** (one experience on Web & Mobile). | Hard | [RFP §3.1/§5.1 p.11/19] |
| NFR-15 | **Usability**: easy-to-use, customer-centric UX prioritising client & employee needs. | Soft | [RFP §2.2 goal 6 p.10] |

---

## C. Constraints (Technology, Process, Commercial, Timeline)

| ID | Constraint | Type | Provenance |
|----|------------|------|------------|
| C-1 | **Front-end framework limited to ReactJS or Angular** (the two Group standards); vendor must evaluate the two and recommend one incl. cost/timing impact. | Hard | [RFP §6.2 p.26 / §4.4.IV.b p.17] |
| C-2 | **Cloud = Microsoft Azure (PaaS)**; repos on **Azure DevOps**; **git**. | Hard | [RFP §3.1/§6.3/§6.10 p.12/26/28] |
| C-3 | **Mandated / preferred tooling**: Contentful (headless CMS — Group standard / "preferred"), Matomo Premium (analytics/A-B/tag mgmt, self-hosted), Application Insights (monitoring), Sonar, Checkmarx, Jira (product backlog), Azure DevOps (dev backlog/sprint/release), Confluence (knowledge), Figma (design), Teams (collaboration). | Hard | [RFP §6.7-6.10 p.27-28 / §3.1 p.12 / glossary p.5] |
| C-4 | **Agile methodology + DevOps** ways of working; sprint Zero; release management & approval flows. | Hard | [RFP §3.1 p.12 / §4.4.II p.17] |
| C-5 | **Phased delivery (3 phases).** Phase 1 = MVP Clients & Users for least-complex clients, **launch Q1 2024** (= **90% of full backlog scope**; remaining 10% in Continuous Improvement). Phase 2 = migrate existing clients/users, Web Clients live, migrate all existing solutions **by Q4 2024** (from Q2 2024). Phase 3 = Continuous Improvement / Run. | Hard | [RFP §5.4 p.24] |
| C-6 | **Phase-1 go-live constraints**: Client Extranet/Shop launches independently, replacing the current SME solution; Web Users launch independently (old home page redirects); "My App" users receive functionality via web frames. | Hard | [RFP §5.4 p.24] |
| C-7 | **Integration into a fixed existing landscape** (no green-field): the 14 systems in FR-27 (Connect/ERC IdP, Salesforce, CMO, PPS, Comcard, EDG, E-Code platform, User Referential, Pacasso, Maps, InfoBip, SAXO, Shop, Personio) — the platform must connect to these, not replace them. Legacy platforms being unified: FMER (Firmenkunden/big clients), ERONE (One/small clients 1-20 employees), UMER (User Extranet). | Hard | [RFP glossary p.5-7 / §6.1 p.25] |
| C-8 | **Architecture documented as a C4 System Landscape diagram**. | Soft | [RFP §6.1 p.25] |
| C-9 | **Commercial**: proposal valid **180 days**; cost broken down by phase, by extranet (client/user), by activity (design/dev/test/support/handover/PM), MVP cost by sprint, and **daily rates by role**; NDA required; describe backup/liability/exit/handover terms. | Hard | [RFP §3.14/§4.4.V/§6.11 p.15/17-18/29] |
| C-10 | **RFP (bid) timeline**: Intent to Respond 2023-01-23; Q&A sessions 2023-01-25→27 & 02-01→03; **proposal due 2023-02-08**; final presentations 02-15→17; supplier selected ~2023-03-10; **project start 2023-04-01**. | Hard | [RFP §3.3 p.13] |
| C-11 | **All bid communication in English, in writing, by email**; RFP is confidential (no third-party forwarding, no marketing references). | Hard | [RFP §3.2/§3.15/§3.16 p.12-16] |

---

## D. Gaps / Not Specified in RFP  → seeds for P2 (risks) and P3 (questions)

1. **No user/transaction volumes or growth targets for the platform.** The German entity's own scale — **~40,000 customers, their ~1.5M employees, 61,000 partners, ~160 staff** `[RFP §1.2 p.7]` (Group scale is far larger: 50M users, 900k clients, 45 countries `[RFP §1.1 p.7]`) — indicates the addressable base but is not a stated concurrency/throughput/growth target to size the architecture against. → sizing, cost, architecture risk.
2. **No explicit SLA/RTO/RPO or availability %** — only a 1-sec response ceiling `[RFP §6.3 p.26]`; no uptime, disaster-recovery, or backup targets.
3. **Integration contracts undefined** — API style, protocols, data formats, rate limits, environments and ownership for Salesforce/CMO/PPS/Comcard/EDG/Pacasso/Maps are unspecified. → largest estimation risk.
4. **"My App" web-frame integration undefined** — app tech, framework, and how web frames are embedded/authenticated are not stated `[RFP §3.1 p.12]`.
5. **Payment/PSP scope unclear** — client payment method and Pacasso bank-debit flow are named but PSP, PCI scope, and settlement responsibilities are undefined.
6. **Data-migration scope for Phase 2 undefined** — volume, quality, mapping, downtime window for migrating 4 legacy platforms is not quantified `[RFP §5.4 p.24]`.
7. **"90% of backlog = MVP" but no backlog provided** — MVP boundary is asserted without the underlying backlog, so scope is unbounded for estimation `[RFP §5.4 p.24]`.
8. **Compliance specifics absent** — GDPR implied, ISO variant unspecified (27001?), tax/"Sachbezug" regulatory rules referenced only as business context `[RFP §2.1 p.9]`.
9. **Team model / rate structure not fixed** — squad size, mix, on/near/offshore location expectations left to the vendor `[RFP §4.4.III p.17]`.
10. **Content model & localisation depth** — which languages/countries at launch vs later is unspecified despite "multi by design" `[RFP §6.3 p.26]`.
11. **Support/run responsibilities post-launch** — 24/7 support is required `[RFP §2.2 p.10]` but staffing, tooling, and L1/L2/L3 ownership are undefined.
12. **Non-functional test targets ("NR Test", "Bench Testing")** are named but not quantified `[RFP §6.4 p.27]`.
13. **Hosting ambiguity** — the new platform is "PaaS on Azure" `[RFP §6.3 p.26]`, yet the glossary names **DXC as the Private Cloud "used for operating their systems"** `[RFP glossary p.5]`. Whether any component runs on DXC vs Azure (and network/latency between them for the <1s SLA) is unclear. → architecture/hosting risk.

---

_Grounding self-check performed: every FR/NFR/C row cites a specific RFP section+page or is tagged `[assumption]`/`[architect-rec]`; hard vs soft split follows RFP modal verbs; gaps are carried forward to P2/P3. No client-specific fact is asserted without a citation._
