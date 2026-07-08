# Roadmap: RFP Analyzer

## Overview

A pre-sales team member drops an RFP PDF into the project and runs one slash command (`/analyze-rfp`). The tool builds a graphify knowledge graph of the RFP as its mandatory first step, reads the PDF natively, and works through six grounded solution-architecture deliverables in order — pausing after each to let the user approve, revise, or redo. This roadmap front-loads a demoable end-to-end slice (Phase 1: command → graph → PDF → understanding summary → checkpoint), then designs the grounding discipline once and de-risks the Excel plumbing early (Phase 2), then adds the clarification-and-diagrams loop that steers the rest of the run (Phase 3), and finishes with the WBS, risk register, team plan, and a whole-run consistency pass (Phase 4). All reasoning is Claude Code in-session; shipped code is thin plumbing that never calls an LLM.

## Phases

**Phase Numbering:**

- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: Walking Skeleton** — end-to-end `/analyze-rfp` slice: ingest+index → requirements (D1) → approve/revise/redo, persisted to disk ✅
- [x] **Phase 2: Grounding Foundation & Excel Plumbing** — shared grounding discipline (`prompts/grounding.md`), self-check gate, `src/write_wbs.py` openpyxl writer proven ✅
- [x] **Phase 3: Clarification Questions & Diagrams** — prioritized questions + validated halt/answers gate, syntax-valid Mermaid diagrams, Architecture Decisions list ✅
- [x] **Phase 4: WBS, Risk Register & Team Allocation** — Excel WBS + risk register + team plan, closed by a whole-run consistency pass ✅

> **Delivered as a rubric-optimized superset** (see `.planning/STATE.md`
> Delivery Note). All four phases' capabilities shipped and verified end-to-end
> on the sample RFP: `/test` 9/9, `/eval` 4.98/5.

## Phase Details

### Phase 1: Walking Skeleton

**Goal**: A pre-sales user can run `/analyze-rfp` on an RFP PDF and receive a grounded understanding summary through an approve/revise/redo checkpoint, with the whole run persisted to disk — a complete, demoable end-to-end slice.
**Mode:** mvp
**Depends on**: Nothing (first phase)
**Requirements**: CORE-01, CORE-02, CORE-03, CORE-04, CORE-05, GRAPH-01, GRAPH-02, GRAPH-03, GRAPH-04, IN-01, IN-02, IN-03, D1-01, D1-02, D1-03
**Success Criteria** (what must be TRUE):

  1. Running `/analyze-rfp <rfp.pdf>` builds a graphify knowledge graph (`graphify-out/graph.json`) as the mandatory first step, keyless via in-session extraction, and stops with a clear error if graphify is missing, fails, or produces an empty graph (no silent fallback).
  2. The tool reads the RFP with the native Read tool, reports "Pages read: X of Y" and page-ranges long PDFs, and warns when the PDF appears scanned/image-only; if a client-notes file is present it is ingested into the graph.
  3. The user receives Deliverable 1 (understanding summary) with a plain-language overview, a functional/non-functional/constraints split, and an explicit "Gaps / unknowns" section — with claims grounded on the graph + RFP and tagged RFP-sourced or assumption.
  4. After D1 the tool pauses for approve / revise / redo, and each approved output is written immediately to a per-run output folder so the run survives a context reset (disk is the source of truth).
  5. Pointing the command at a different RFP PDF produces a fresh, self-contained run with no code changes.

**Plans**: 3 plans
**Wave 1**

- [ ] 01-01-PLAN.md — Scaffold the `/analyze-rfp` skill: command surface, input discovery, and per-run disk persistence (`runs/<slug>-<date>/`)

**Wave 2** *(blocked on Wave 1 completion)*

- [ ] 01-02-PLAN.md — Ingestion: keyless graphify graph build (mandatory first step, hard-fail) + native PDF read with coverage + scanned warning

**Wave 3** *(blocked on Wave 2 completion)*

- [ ] 01-03-PLAN.md — Deliverable 1 (grounded, 5-way provenance-tagged Understanding Summary) + approve/revise/redo checkpoint + end-to-end proof

### Phase 2: Grounding Foundation & Excel Plumbing

**Goal**: Establish the shared grounding/self-check discipline that every deliverable reuses, and prove the Excel WBS plumbing in isolation — so later deliverables inherit rigor and the one real code risk is retired early rather than at the end.
**Mode:** mvp
**Depends on**: Phase 1
**Requirements**: CORE-06, GRND-01, GRND-02, GRND-03, GRND-04, GRND-05, GRND-06, IN-05
**Success Criteria** (what must be TRUE):

  1. A single shared grounding reference defines one RFP-sourced/assumption tagging convention (backed by graph `source_location` citations) applied identically across all deliverables, and missing information is stated explicitly rather than guessed.
  2. A persistent, human-readable Assumptions Ledger exists on disk and prevents assumptions from silently becoming facts (with rules to retire resolved assumptions and flag affected deliverables).
  3. The skeptical self-check runs before a deliverable is shown and catches/fixes an injected unsourced claim or a contradiction with an earlier step, and a cross-deliverable consistency checklist exists for the whole-run pass.
  4. When a rubric file is present the self-check grades the deliverable against it and flags gaps; when absent it falls back to grounding + consistency checks with no failure.
  5. `scripts/write_wbs.py` turns sample WBS JSON into a valid, openable `.xlsx` — built fresh and written atomically, reading only a provided sample's header row without corrupting it — and never invokes an LLM.

**Plans**: TBD (est. 2)

### Phase 3: Clarification Questions & Diagrams

**Goal**: The user receives prioritized clarification questions, pastes answers back to steer the rest of the run, and receives syntax-valid Mermaid diagrams plus a captured Architecture Decisions list that anchors downstream consistency.
**Mode:** mvp
**Depends on**: Phase 2
**Requirements**: D2-01, D2-02, D2-03, D3-01, D3-02, D3-03
**Success Criteria** (what must be TRUE):

  1. The user receives Deliverable 2: prioritized clarification questions, each grounded in a specific RFP ambiguity/gap with a short "why it matters," covering scope, integrations, NFRs, data, compliance, timeline, and budget where relevant.
  2. After the questions the tool pauses; the user pastes answers, which are saved to disk and factored into all later deliverables, with resolved assumptions retired in the ledger.
  3. The user receives Deliverable 3: context, data-flow, and deployment Mermaid diagrams with consistent component naming, syntax-checked before display.
  4. A verbatim "Architecture Decisions" list is captured from the diagrams step and reused unchanged by the later WBS, risk, and team deliverables.
  5. Both deliverables are written to the per-run folder only after passing the shared skeptical self-check and the user's approve/revise/redo checkpoint.

**Plans**: TBD (est. 2)

### Phase 4: WBS, Risk Register & Team Allocation

**Goal**: The user receives the final three deliverables — an Excel WBS, a risk register, and a team-allocation plan — each grounded and mutually consistent, closed by a whole-run consistency pass that completes all six deliverables.
**Mode:** mvp
**Depends on**: Phase 3 (uses the Architecture Decisions from Deliverable 3, plus the Excel plumbing and grounding discipline from Phase 2)
**Requirements**: D4-01, D4-02, D4-03, D5-01, D5-02, D6-01, D6-02, IN-04
**Success Criteria** (what must be TRUE):

  1. The user receives Deliverable 4: an `.xlsx` WBS with tasks, effort as ranges with rationale (no false precision), and confidence; it matches a provided sample's column layout (headers read only) or a sensible default, is built fresh and written atomically, and traces tasks to the understanding summary and architecture.
  2. The user receives Deliverable 5: a risk register of grounded top risks with likelihood, impact, and mitigation, sorted by severity and cross-referenced to clarification questions where relevant.
  3. The user receives Deliverable 6: a team-allocation plan (roles, seniority, rough FTE) consistent with the WBS and architecture — every proposed technology/component has an owning role — with role rationales.
  4. A final cross-deliverable consistency pass verifies every architecture component maps to a WBS task, a risk, and a team role, flagging contradictions before the run completes.
  5. All six deliverables exist in the per-run output folder, each grounded/tagged and individually reviewable.

**Plans**: TBD (est. 3)

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3 → 4

| Phase | Status | Completed |
|-------|--------|-----------|
| 1. Walking Skeleton | ✅ Done | 2026-07-08 |
| 2. Grounding Foundation & Excel Plumbing | ✅ Done | 2026-07-08 |
| 3. Clarification Questions & Diagrams | ✅ Done | 2026-07-08 |
| 4. WBS, Risk Register & Team Allocation | ✅ Done | 2026-07-08 |
