# Deliverable 1 — Clarification Questions to the Client

Grouped by theme. Each question is tagged with **why it matters**
(`[scope]`/`[estimate]`/`[architecture]`/`[risk]`) and a **priority** (P1 blocks
the estimate or architecture; P2 shapes it; P3 is refinement). Grounded in
specific RFP gaps.

> **The run is HALTED here.** Please answer in `input/answers/answers.md`
> (one answer per `Q-ID`), then run `/resume`. Unanswered **P1** questions
> become explicit `[assumption]`s surfaced in `output/00_open_assumptions.md`.

## Integrations

- **Q-01 · P1 · [architecture]** — What is the actual integration interface of the
  RetailOne POS (REST? proprietary SDK? message bus?), and can it call an external
  personalization service **synchronously within checkout**? *Why: the RFP says REST
  is only assumed `[RFP §5.1 p.2]`; this determines whether the ≤200 ms offer is even
  feasible and drives R-1/R-2.*
- **Q-09 · P2 · [scope]** — For SAP Commerce Cloud, Salesforce Marketing Cloud, and
  SAP S/4HANA, who owns each integration on the client side and are test environments
  available? *Why: integration availability drives timeline `[RFP §5 p.2]`.*

## Performance & Availability

- **Q-02 · P1 · [estimate]** — Behind "8,000 loyalty transactions/min at peak", what is
  the read/write split and the POS-vs-app/web mix? *Why: sizing and the ≤200 ms p95 path
  depend on it `[RFP §4 p.2]`; drives R-2.*
- **Q-03 · P1 · [architecture]** — What are the target **RTO and RPO**? *Why: undefined in
  the RFP `[RFP §4 p.2]` but 99.9% + regional-outage recovery is expected; HA/DR design and
  cost swing on this; drives R-3.*

## Timeline & Scope

- **Q-07 · P1 · [scope]** — What is the **minimum pilot scope** for the mid-Nov 2026
  Poland launch — which stores, which channels (app/web/POS), and is real-time
  personalization required in the pilot or can it follow? *Why: fixed deadline vs broad
  scope is the top delivery risk `[RFP §6.1 p.2]`; drives R-5.*
- **Q-10 · P2 · [scope]** — Is the loyalty **rules model** fixed, or must the engine be fully
  configurable by NordMart staff from launch? *Why: configurability depth changes engine
  effort `[RFP §3 FR-2/FR-3 p.2]`.*

## Data Migration

- **Q-05 · P1 · [risk]** — What is the source system and data format for the ~4.2M member
  records, and has data quality been assessed? *Why: migration is a go-live gate; dirty data
  derails the pilot `[RFP §2.7 p.1]`; drives R-4.*

## Commercial

- **Q-06 · P2 · [estimate]** — Is there an indicative budget range or a target TCO envelope?
  *Why: lets us right-size the scope/cost trade-off the RFP asks us to present transparently
  `[RFP §6.3 p.3]`.*
- **Q-08 · P2 · [risk]** — Any specific compliance obligations beyond GDPR (e.g. PCI-DSS if
  card data is touched, local PL/SE rules), and is Azure in the EU mandated or a preference?
  *Why: compliance + residency shape hosting and security cost `[RFP §4,§6.4 p.2-3]`; drives R-7.*
- **Q-04 · P3 · [estimate]** — Expected support hours and SLA severity targets for the ≥12-month
  operations period? *Why: sizes the managed-ops workstream `[RFP §6.2, §7.3 p.3]`.*

**P1 questions: Q-01, Q-02, Q-03, Q-05, Q-07 (5).**

_Self-check: ≥3 P1 questions; each themed, prioritized, and grounded in a specific
RFP gap; topics span integrations, throughput, SLA/RTO/RPO, scope, migration,
budget, compliance/residency._
