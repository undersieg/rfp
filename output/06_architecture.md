# Deliverable 2/6 — Solution Architecture

Grounded per `prompts/grounding.md`. Reflects the client answers folded in at the
gate (`input/answers/answers.md`) and the open assumption for data migration
(`output/00_open_assumptions.md`). Cross-checked by the architect / skeptic / dm /
client-proxy viewpoints and reconciled.

## 1. Problem (grounded)

NordMart must replace a legacy on-prem loyalty system with an omnichannel platform
across app, web, and 210 stores' POS, delivering personalized offers and a
configurable points engine, GDPR-compliant, with a Poland pilot before the 2026
holiday season `[RFP §1 p.1, §2 p.1, §6.1 p.2]`.

## 2. Key decisions from client answers

- In-checkout personalization cannot rely on a synchronous cloud call (≈150 ms POS
  budget, variable store WAN) — offers are **pre-computed and cached at the store
  edge**; POS reads a local cache and reports redemption asynchronously
  `[RFP §5.1 p.2]` + answer Q-01.
- RTO 4h / RPO 15min for customer-facing services `[assumption→confirmed]` Q-03.
- Pilot = 30 PL stores, app + POS earn/burn + web + basic rewards; real-time
  personalization deferred to 2027; segment offers acceptable for pilot Q-07.
- Azure EU region, data stays in EU; no card data / no PCI-DSS for pilot Q-08, `[RFP §4,§6.4]`.
- Points engine fully staff-configurable from launch Q-10 `[RFP §3 FR-2/FR-3 p.2]`.

## 3. Component architecture

Core components (names are stable and reused by the WBS, team plan, and consistency check):

- **Mobile App** — iOS/Android; digital card, balance, offers, rewards `[RFP §2.1 p.1]`.
- **Web Portal** — parity web experience `[RFP §2.2 p.1]`.
- **API Gateway** — single secured entry for app/web/back-office `[architect-rec]`.
- **Customer Identity Service** — one identity across channels `[RFP §5.5 p.2]`.
- **Loyalty Points Engine** — configurable earn/burn, tiers, campaigns; the system
  of record for balances `[RFP §2.3, §3 FR-2 p.1-2]`.
- **Edge Offer Cache** — store-local pre-computed offers read synchronously by POS,
  meeting NFR-2 without a cloud round-trip `[architect-rec]` + Q-01.
- **Personalization Service** — batch/near-real-time offer computation per customer;
  pilot uses segment offers, real-time in 2027 `[RFP §2.4 p.1]` + Q-07.
- **Campaign & Rules Console** — marketing self-service for rules, segments, rewards
  `[RFP §2.6, §3 FR-3 p.1-2]`.
- **Reporting & Analytics** — dashboards + CSV export `[RFP §3 FR-6 p.2]`.
- **Integration Layer** — adapters for POS (RetailOne), SAP Commerce Cloud,
  Salesforce Marketing Cloud, SAP S/4HANA `[RFP §5 p.2]`.
- **Data Migration** — one-off pipeline for ~4.2M members + points history; scope and
  data quality assumed pending Q-05 `[assumption]` `[RFP §2.7 p.1]`.
- **Azure Platform (EU)** — multi-AZ hosting, HA/DR to meet NFR-3 + RTO/RPO
  `[RFP §4 p.2]` + Q-03, Q-08.

## 4. Solution options & trade-offs

| Option | Summary | Pros | Cons | Verdict |
|--------|---------|------|------|---------|
| A. Cloud-only synchronous personalization | POS calls cloud personalization per checkout | Simplest topology | Fails ≤200 ms p95 over variable WAN (NFR-2) | Rejected — violates Q-01/NFR-2 |
| B. **Edge offer cache + cloud engine** | Offers pre-computed in Azure, cached per store; POS reads locally, async redemption | Meets NFR-2; resilient to WAN; scales to NFR-1 | Cache freshness/consistency to manage | **Recommended `[architect-rec]`** |
| C. Full on-prem | Everything in stores/DC | Lowest latency | Contradicts NFR-5 cloud + 99.9%/DR cost + ops burden | Rejected |

**Recommended: Option B.** Azure-managed services (AKS or App Service + managed
Postgres/Redis + Service Bus) in an EU region; store edge cache for the POS path.

## 5. Requirement → decision traceability (sample)

| Requirement | Architectural decision |
|-------------|------------------------|
| NFR-2 ≤200 ms POS `[RFP §4 p.2]` | **Edge Offer Cache** read locally; async redemption |
| NFR-1 8k→16k tx/min `[RFP §4 p.2]` | Horizontally-scaled **Loyalty Points Engine** + queue-buffered writes |
| NFR-3 99.9% + Q-03 RTO/RPO | **Azure Platform (EU)** multi-AZ, geo-redundant backups |
| FR-9 single identity `[RFP §5.5 p.2]` | **Customer Identity Service** |
| FR-3 marketing self-serve `[RFP §3 p.2]` | **Campaign & Rules Console** + configurable engine |
| §5 integrations `[RFP §5 p.2]` | **Integration Layer** adapters, anti-corruption per system |

## 6. Diagrams

Full sources in `output/02_diagrams/` (`context.mmd`, `data-flow.mmd`,
`deployment.mmd`). Context view embedded below:

```mermaid
graph TB
    C1[Mobile App] --> GW[API Gateway]
    C2[Web Portal] --> GW
    C3[Store POS] --> EDGE[Edge Offer Cache]
    GW --> ID[Customer Identity Service]
    GW --> ENG[Loyalty Points Engine]
    ENG --> PERS[Personalization Service]
    PERS --> EDGE
    EDGE -. async redemption .-> ENG
    ENG --> INT[Integration Layer]
    INT --> POS[RetailOne POS]
    INT --> SAPC[SAP Commerce]
    INT --> SFMC[Salesforce MC]
    INT --> S4[SAP S/4HANA]
```

- **Data flow** (checkout, <200 ms edge path + async write): `02_diagrams/data-flow.mmd`
- **Deployment** (Azure EU multi-AZ, HA/DR): `02_diagrams/deployment.mmd`

## Architecture Decisions

- **AD-1** Edge-cached, pre-computed offers for the POS path (not synchronous cloud). `[architect-rec]` (Q-01, NFR-2)
- **AD-2** Azure managed services in an EU region; data residency enforced. (NFR-5, Q-08, C-5)
- **AD-3** Multi-AZ HA + geo-redundant backups targeting RTO 4h / RPO 15min. (NFR-3, Q-03)
- **AD-4** Pilot descoped to 30 PL stores, app+POS+web+basic rewards; real-time personalization deferred to 2027. (Q-07, C-1)
- **AD-5** Fully configurable points engine + marketing console from launch. (Q-10, FR-2/FR-3)
- **AD-6** Async, queue-buffered write path (Service Bus) to absorb peak load. (NFR-1)
- **AD-7** Integration Layer with per-system anti-corruption adapters; POS interface confirmed in discovery. (R-1, §5)
- **AD-8** Data migration treated as a gated workstream with profiling + rehearsal, on stated assumptions pending Q-05. (R-4, `[assumption]`)

_Self-check: options grounded and trade-offs stated; every component traces to a requirement or a tagged recommendation; decisions AD-1..AD-8 are reused verbatim by P5/P6/P7._
