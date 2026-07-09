    # P3 — Clarification Questions to the Client   ★ HALT GATE ★

Grouped by theme. Each question carries a **why-it-matters** tag (`[scope]` / `[estimate]` / `[architecture]` / `[risk]`), a **priority** (`P1` = blocks the estimate/architecture · `P2` · `P3`), and a one-line reason grounded in a specific RFP gap.

**P1 (blockers): 8 · P2: 8 · P3: 2 · total 18.** Each P1 question, if unanswered, becomes an explicit `[assumption]` in `output/00_open_assumptions.md` and the downstream estimate/architecture proceeds on that assumption.

---

## Theme 1 — Scope & MVP

| ID | Question | Why-it-matters | Priority | Grounded in |
|----|----------|:--------------:|:--------:|-------------|
| Q-01 | The RFP states the MVP is **"90% of the full scope of the backlog"**, but the backlog itself is not attached. **Can you share the product backlog / user-story list that defines the MVP?** | [scope] | **P1** | No backlog provided behind the 90% claim [RFP §5.4 p.24] — R-04 |
| Q-02 | What is explicitly **out of MVP scope** and deferred to Continuous Improvement (the remaining 10%)? | [scope] | P2 | "Remaining 10% in Continuous Improvements" is undefined [RFP §5.4 p.24] |
| Q-03 | Is the **"Expected start 2023-04-01"** firm, and is **"Launch Q1 2024"** a public go-live or a feature-complete milestone? | [estimate] | P2 | Start is stated as "Expected"; milestone type unclear [RFP §3.3 p.13 / §5.4 p.24] — R-02 |

## Theme 2 — Integrations & System Landscape

| ID | Question | Why-it-matters | Priority | Grounded in |
|----|----------|:--------------:|:--------:|-------------|
| Q-04 | For each of the **14 named systems** (Connect/ERC, Salesforce, CMO, PPS, Comcard, EDG, E-Code platform, User Referential, Pacasso, Maps, InfoBip, SAXO, Shop, Personio), can you provide **interface specs / API docs, protocol, data model, and non-prod sandbox access**? | [estimate] | **P1** | Integration contracts wholly undefined — the largest cost driver [RFP glossary p.5-7 / §3.1 p.12] — R-01 |
| Q-05 | Which system is the **authoritative system-of-record** for each entity (user, company, card, benefit, transaction), given the rule "one unique system as master of the data" **and** the requirement to "synchronize with Salesforce"? | [architecture] | **P1** | Direct contradiction to resolve before design [RFP §6.3 p.26 / glossary p.6] — R-08 |
| Q-06 | What is the **"My [Global App]" technology stack**, and what is the contract for embedding functionality via **web frames** (auth/session, versioning, release coupling)? | [architecture] | **P1** | Phase-1 depends on it; undefined [RFP §3.1 p.12 / §5.4 p.24] — R-10 |
| Q-07 | What **identity protocol does Connect/ERC use** (OIDC/SAML?), and how are social/HR logins (e.g. Personio) federated (MFA, session, provisioning)? | [architecture] | **P1** | Auth is delegated to an existing IdP with no spec — a Sprint-0 dependency [RFP glossary p.5-6 / §5.2-5.3] — R-11 |

## Theme 3 — Volumes & Non-Functional Targets

| ID | Question | Why-it-matters | Priority | Grounded in |
|----|----------|:--------------:|:--------:|-------------|
| Q-08 | What are the expected **volumes** — peak concurrent users, transactions/day, orders & loads, employee/client counts at launch and 3-year growth — to size the architecture and licences? | [estimate] | **P1** | No volumes/growth targets stated [RFP §2.2 p.10] — R-03 |
| Q-09 | What **availability/uptime target, RTO, RPO, and backup/retention policy** must the platform meet? | [architecture] | **P1** | Absent despite financial data + 24/7 support + "degraded mode" [RFP §2.2 goal 9 p.10 / §6.3 p.26] — R-19 |
| Q-10 | Does the **"< 1 second maximum response"** apply to all requests or specific page loads/API calls, and at what **percentile and load level**? | [architecture] | P2 | Ceiling stated without scope/percentile [RFP §6.3 p.26] — R-12 |

## Theme 4 — Security & Compliance

| ID | Question | Why-it-matters | Priority | Grounded in |
|----|----------|:--------------:|:--------:|-------------|
| Q-11 | Does **All-in-One ever store or process cardholder data (PAN)**, or is that fully delegated to CMO/PPS — i.e. what is **our PCI-DSS scope**? | [risk] | **P1** | Materially changes security architecture & cost; PCI not addressed [RFP glossary p.6 / §5.3 p.22] — R-07 |
| Q-12 | Which **certifications/regimes** must we meet — ISO 27001? GDPR obligations, **data residency (EU Azure region)**, DPA/DPO involvement? | [risk] | P2 | "ISO & data privacy" named without specifics [RFP §4.4.IV.c p.17] — R-09 |

## Theme 5 — Data & Migration (Phase 2)

| ID | Question | Why-it-matters | Priority | Grounded in |
|----|----------|:--------------:|:--------:|-------------|
| Q-13 | For **Phase-2 migration** of the legacy platforms (FMER/ERONE, UMER, ER1, …), what are the **data volumes, data quality, mapping, and acceptable cutover/downtime window**? | [estimate] | P2 | Migration asserted "seamless" but unquantified [RFP §5.4 p.24 / §2.1 p.9] — R-05 |
| Q-14 | Can you provide access to **legacy-system SMEs and documentation**, given FMER uses "outdated technologies no longer supported" and UMER "may lose support soon"? | [risk] | P2 | Knowledge-loss risk on brittle legacy interfaces [RFP §2.1 p.9] — R-06 |

## Theme 6 — Hosting & Platform

| ID | Question | Why-it-matters | Priority | Grounded in |
|----|----------|:--------------:|:--------:|-------------|
| Q-15 | Are **all new components on Azure PaaS**, or do any run on the **DXC Private Cloud**, and what is the latency budget between them (given the <1s rule)? | [architecture] | P2 | "Azure PaaS" vs DXC "Private Cloud" ambiguity [RFP §6.3 p.26 / glossary p.5] — R-13 |

## Theme 7 — Commercial, Team & Run

| ID | Question | Why-it-matters | Priority | Grounded in |
|----|----------|:--------------:|:--------:|-------------|
| Q-16 | What is the expected **support/run model** post-launch — 24/7 tiers, response SLAs, and the split between **hand-over vs managed run**? | [scope] | P2 | 24/7 support required but staffing/ownership undefined [RFP §2.2 goal 9 p.10 / §4.4.II.b p.17] — R-16 |
| Q-17 | Are the **mandated tool licences** (Contentful, Matomo Premium, Checkmarx, Azure DevOps, Jira, Confluence) **client-provided**, and **who hosts/operates Matomo**? | [estimate] | P3 | Licence/hosting ownership affects cost [RFP §6.7-6.10 p.27-28] — R-17 |
| Q-18 | What **client-side resources / RACI** (Product Owner, SMEs, access provisioning to Azure/Jira, HR data via Personio) will be available, and on what timeline? | [scope] | P3 | Heavy client-side dependency, no RACI [RFP §6.10 p.28 / §5.4 p.24] — R-15 |

---

### The 8 P1 blockers (must be answered to firm up the estimate/architecture)
**Q-01** MVP backlog · **Q-04** integration specs & sandboxes · **Q-05** system-of-record · **Q-06** My-App web-frame contract · **Q-07** IdP/SSO protocol · **Q-08** volumes/growth · **Q-09** availability/DR objectives · **Q-11** PCI/payment scope.

> **Next step:** answer the questions in `input/answers/answers.md` (one answer per `Q-ID`), then run `/resume`. Any unanswered **P1** question will be carried forward as an explicit assumption.

_Self-check: every question is tied to a specific RFP gap and a P2 risk; each P1 plausibly changes the estimate or the design (no generic filler); ≥3 P1 requirement satisfied (8 present)._

## More questionns from Units
Pytania otwarte do ACME
Jakie dokładnie typy klientów są uznane za "least complex" dla fazy 1?
Jaki jest minimalny zakres funkcji MVP dla Users, Clients i Backoffice?
Które systemy są masterem dla danych klienta, użytkownika, produktu, walleta, orderu, płatności i faktury?
Czy All-in-One ma posiadać własną bazę danych domenowych, czy być warstwą orkiestracji nad istniejącymi systemami?
Jakie API i dokumentacje są dostępne dla EDG, ERC, CMO, PPS, Comcard, SAXO, Salesforce, InfoBip, ACME Maps i Personio?
Jakie są wolumeny użytkowników, klientów, zamówień, transakcji i logowań dla MVP oraz fazy docelowej?
Jak należy interpretować wymaganie czasu odpowiedzi poniżej 1 sekundy?
Jakie są wymagania dotyczące RTO/RPO, dostępności i support hours?
Czy customer support / ticketing / knowledge base ma być budowany w All-in-One, czy integrowany z istniejącym narzędziem?
Jakie raporty są wymagane w MVP, a jakie w późniejszych fazach?
Jakie dane i funkcje muszą zostać zmigrowane z każdego istniejącego systemu?
Jak wygląda proces akceptacji prawnej reguł Sachbezug?
Jakie języki, kraje i business units są wymagane w MVP?
Jaki jest docelowy model uprawnień dla klientów, administratorów firm, customer service, sales i marketingu?
Czy Salesforce synchronization jest częścią MVP, czy fazy późniejszej?
 