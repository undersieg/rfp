# Requirements: RFP Analyzer

**Defined:** 2026-07-08
**Core Value:** A pre-sales team member can point the tool at one RFP PDF and get grounded, non-hallucinated, client-ready early deliverables — every claim marked RFP-sourced or assumption — with no setup or code changes.

## v1 Requirements

Requirements for the initial release. Each maps to a roadmap phase.

### Core & Orchestration

- [ ] **CORE-01**: User runs the whole workflow from a single slash command (`/analyze-rfp`) pointed at an RFP PDF
- [ ] **CORE-02**: Tool runs with almost no setup — dependencies are limited to `openpyxl` (Excel) and graphify (`graphifyy`, which self-installs on first run); no API keys, no external services
- [ ] **CORE-03**: After producing each deliverable, the tool pauses and lets the user approve, request a revision, or redo it before continuing
- [ ] **CORE-04**: Each approved deliverable is written to a per-run output folder immediately (disk is the source of truth, so the run survives context loss and supports revise/redo)
- [ ] **CORE-05**: The tool is reusable for the next RFP with no code rewrite (per-run folder + fixed input-discovery conventions)
- [ ] **CORE-06**: No shipped code ever calls an LLM; code is thin plumbing only (Excel writing, file I/O). All reasoning is Claude Code in-session

### Knowledge Graph (graphify) — mandatory first step

- [ ] **GRAPH-01**: As the mandatory first step (before any deliverable), the tool runs graphify on the RFP (plus any provided client notes) to build a persistent local knowledge graph (`graphify-out/graph.json`, `GRAPH_REPORT.md`)
- [ ] **GRAPH-02**: graphify is a hard dependency — if it is unavailable, fails, or produces an empty graph, the run stops with a clear error (no silent fallback)
- [ ] **GRAPH-03**: graphify runs keyless — semantic extraction goes through Claude Code in-session subagents (no `GEMINI_API_KEY`/`GOOGLE_API_KEY` reliance), preserving the no-external-LLM constraint
- [ ] **GRAPH-04**: All deliverables reason over the knowledge graph (via `graphify query`/`path`/`explain` and `graph.json`), using its `source_location` citations and EXTRACTED/INFERRED/AMBIGUOUS audit trail to support the RFP-sourced/assumption tagging (GRND-01)

### Input Handling

- [ ] **IN-01**: Tool reads the RFP PDF using Claude Code's native Read tool (no PDF-parsing dependency), complementing the graph with full text for accurate quoting
- [ ] **IN-02**: For long RFPs, the tool detects page count and reads in page ranges, tracking coverage and reporting "Pages read: X of Y"; it warns if the PDF appears scanned/image-only
- [ ] **IN-03**: If a client-notes file is present, the tool picks it up and factors it into reasoning
- [ ] **IN-04**: If a sample WBS spreadsheet is present, the tool matches its column layout; otherwise it uses a sensible default layout
- [ ] **IN-05**: If an evaluation rubric file is present, the tool reads it for the self-check (see GRND-05)

### Grounding & Self-Check (applies to every deliverable)

- [ ] **GRND-01**: Every statement in every deliverable is tagged as RFP-sourced (with page/section citation, backed where possible by a graph `source_location`) or as an assumption; the tool never invents requirements or client facts
- [ ] **GRND-02**: The tool maintains a running Assumptions Ledger so assumptions can't silently become "facts" in later deliverables; resolved assumptions (after the answers pause) are retired and affected deliverables flagged
- [ ] **GRND-03**: Before showing each deliverable, the tool runs a skeptical self-check — flags/fixes any unsourced claim and any contradiction with an earlier step
- [ ] **GRND-04**: The tool runs a cross-deliverable consistency pass so the deliverables don't contradict each other (e.g., architecture choices propagate into WBS tasks and team roles — propose Kubernetes ⇒ include DevOps)
- [ ] **GRND-05**: When a rubric file is present, the self-check grades the deliverable against it and fixes/flags gaps; when absent, it falls back to grounding + consistency checks only
- [ ] **GRND-06**: Where information is missing, the tool states so explicitly rather than guessing silently

### Deliverable 1 — Understanding Summary

- [ ] **D1-01**: Produces a plain-language summary of what the client wants
- [ ] **D1-02**: Separates functional requirements, non-functional requirements, and constraints, each tagged (GRND-01)
- [ ] **D1-03**: Includes an explicit "Gaps / unknowns" section for missing information

### Deliverable 2 — Clarification Questions

- [ ] **D2-01**: Produces prioritized clarification questions, each with a short reason it matters
- [ ] **D2-02**: Questions are grounded in specific RFP ambiguities/gaps and cover the key areas (scope, integrations, NFRs, data, compliance, timeline, budget) where relevant
- [ ] **D2-03**: After the questions, the tool pauses and lets the user paste in answers, which are saved and feed all later deliverables (the main input loop)

### Deliverable 3 — Diagrams

- [ ] **D3-01**: Produces Mermaid diagrams of the proposed solution: context, data flow, and deployment
- [ ] **D3-02**: Diagrams use consistent component naming; the tool syntax-checks them before display
- [ ] **D3-03**: A short "Architecture Decisions" list is captured from this step and reused verbatim by later deliverables (consistency anchor)

### Deliverable 4 — Work-Breakdown Structure (Excel)

- [ ] **D4-01**: Produces an Excel (.xlsx) WBS with tasks, effort estimates, and confidence
- [ ] **D4-02**: Matches a provided sample WBS's column layout (headers read only — never re-saving the sample file), else uses the default layout; the file is built fresh and written atomically
- [ ] **D4-03**: Effort/estimates are expressed as ranges with rationale (no false-precision numbers); tasks trace to the understanding summary and architecture

### Deliverable 5 — Risk Register

- [ ] **D5-01**: Produces a risk register of the top risks with likelihood, impact, and mitigation
- [ ] **D5-02**: Risks are grounded, sorted by severity, and cross-referenced to clarification questions where relevant

### Deliverable 6 — Team Allocation

- [ ] **D6-01**: Produces a team-allocation plan with roles, seniority, and rough FTE
- [ ] **D6-02**: The plan is consistent with the WBS and the proposed architecture (every proposed technology/component has an owning role), with role rationales

## v2 Requirements

Deferred to a future release. Tracked but not in the current roadmap.

### Polish & Auditability

- **POL-01**: A `run-log.md` capturing checkpoint history (timestamps, revision rationale)
- **POL-02**: WBS contingency buffer and staffing ramp curves
- **POL-03**: Full C4 four-level diagram set and RACI matrix

## Out of Scope

Explicitly excluded. Documented to prevent scope creep.

| Feature | Reason |
|---------|--------|
| External LLM API / API keys | All reasoning is Claude Code in-session; shipped code must never call an LLM. graphify runs keyless (in-session extraction) |
| External graph DB (Neo4j, FalkorDB), vector search, embeddings, separate database | Not used; graphify's local `graph.json` is the only graph store, and one RFP per run needs nothing more |
| PDF-parsing library (pypdf/pdfplumber/PyMuPDF) | Native Read tool is used instead; avoids a dependency |
| Pricing / cost models / full proposal document / contracts | This covers the *early* SA deliverables only |
| Multi-RFP batch processing / cross-run persistence | One RFP per run |
| Heavy frameworks (LangChain, agent orchestration libs) | Violates simplicity + no-LLM-in-code constraints |

## Traceability

Which phases cover which requirements. Populated during roadmap creation.

| Requirement | Phase | Status |
|-------------|-------|--------|
| CORE-01 | Phase 1 | Pending |
| CORE-02 | Phase 1 | Pending |
| CORE-03 | Phase 1 | Pending |
| CORE-04 | Phase 1 | Pending |
| CORE-05 | Phase 1 | Pending |
| CORE-06 | Phase 2 | Pending |
| GRAPH-01 | Phase 1 | Pending |
| GRAPH-02 | Phase 1 | Pending |
| GRAPH-03 | Phase 1 | Pending |
| GRAPH-04 | Phase 1 | Pending |
| IN-01 | Phase 1 | Pending |
| IN-02 | Phase 1 | Pending |
| IN-03 | Phase 1 | Pending |
| IN-04 | Phase 4 | Pending |
| IN-05 | Phase 2 | Pending |
| GRND-01 | Phase 2 | Pending |
| GRND-02 | Phase 2 | Pending |
| GRND-03 | Phase 2 | Pending |
| GRND-04 | Phase 2 | Pending |
| GRND-05 | Phase 2 | Pending |
| GRND-06 | Phase 2 | Pending |
| D1-01 | Phase 1 | Pending |
| D1-02 | Phase 1 | Pending |
| D1-03 | Phase 1 | Pending |
| D2-01 | Phase 3 | Pending |
| D2-02 | Phase 3 | Pending |
| D2-03 | Phase 3 | Pending |
| D3-01 | Phase 3 | Pending |
| D3-02 | Phase 3 | Pending |
| D3-03 | Phase 3 | Pending |
| D4-01 | Phase 4 | Pending |
| D4-02 | Phase 4 | Pending |
| D4-03 | Phase 4 | Pending |
| D5-01 | Phase 4 | Pending |
| D5-02 | Phase 4 | Pending |
| D6-01 | Phase 4 | Pending |
| D6-02 | Phase 4 | Pending |

**Coverage:**
- v1 requirements: 37 total (the previous "34" header count was stale; the enumerated list above is 37)
- Mapped to phases: 37 (100%)
- Unmapped: 0

**By phase:** Phase 1 = 15 · Phase 2 = 8 · Phase 3 = 6 · Phase 4 = 8

---
*Requirements defined: 2026-07-08*
*Last updated: 2026-07-08 after roadmap creation (traceability populated; v1 count corrected 34 → 37)*
