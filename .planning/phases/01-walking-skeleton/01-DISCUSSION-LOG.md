# Phase 1: Walking Skeleton - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-07-08
**Phase:** 1-walking-skeleton
**Areas discussed:** Input & run-folder layout, graphify invocation & failure UX, Provenance tagging for D1, Checkpoint UX & summary shape

---

## Input & run-folder layout

| Option | Description | Selected |
|--------|-------------|----------|
| Path arg, folder fallback | `/analyze-rfp path/to/rfp.pdf`; if no path, auto-discover a single PDF in `input/` | ✓ |
| Path argument only | Always require explicit path | |
| Drop-folder only | Drop PDF in `input/`, run bare `/analyze-rfp` | |

**User's choice:** Path arg, folder fallback
**Notes:** "keep it mind that there could be more pdf files or more params for configuration" — design the input surface for multiple PDFs and additional config params.

| Option | Description | Selected |
|--------|-------------|----------|
| runs/<slug>-<date>/ | Per-run self-contained folder (CLAUDE.md) | ✓ |
| input/ + output/ + state/ | Single fixed layout (rfp_engine_prompt.md) | |
| You decide | — | |

**User's choice:** runs/<slug>-<date>/
**Notes:** Resolves the direct CLAUDE.md vs rfp_engine_prompt.md layout conflict in favor of the locked per-run design.

| Option | Description | Selected |
|--------|-------------|----------|
| Copy into run folder | Copy inputs into `00-inputs/` for reproducibility | ✓ |
| Reference paths only | Store only paths in the run log | |

**User's choice:** Copy into run folder
**Notes:** "also store all the informations which were used to run analysis like provided params or input pdf so it could be versioned" — record invocation params + inputs so a run is versionable/reconstructable.

---

## graphify invocation & failure UX

| Option | Description | Selected |
|--------|-------------|----------|
| Drive /graphify skill in-session | Run graphify skill steps in-session, Claude subagents do keyless semantic extraction | ✓ |
| Shell out to graphifyy CLI | Headless CLI call (skips keyless semantic extraction without a Gemini key) | |
| You decide | — | |

**User's choice:** Drive /graphify skill in-session
**Notes:** Only path that honors GRAPH-03 (keyless in-session extraction).

| Option | Description | Selected |
|--------|-------------|----------|
| Inside the run folder | runs/<slug>-<date>/graphify-out/ | ✓ |
| Project root graphify-out/ | graphify's default, shared/overwritten across runs | |

**User's choice:** Inside the run folder
**Notes:** graphify writes graphify-out/ relative to cwd — run with cwd = run folder to keep the graph part of the versionable run.

| Option | Description | Selected |
|--------|-------------|----------|
| 0 nodes = fail, sparse = warn | Hard-stop on 0 nodes; warn+confirm on suspiciously sparse graph | |
| 0 nodes = fail only | Trust graphify's own empty-graph error | ✓ |
| You decide | — | |

**User's choice:** 0 nodes = fail only
**Notes:** Keep it simple; rely on graphify's built-in empty-graph error (exit 1).

| Option | Description | Selected |
|--------|-------------|----------|
| Plain cause + one fix, then stop | Show failure type + one suggested next step, then halt | ✓ |
| Minimal 'failed, stopping' | Terse halt | |

**User's choice:** Plain cause + one fix, then stop
**Notes:** Non-dev friendly, still a hard stop (no silent fallback).

---

## Provenance tagging for D1

| Option | Description | Selected |
|--------|-------------|----------|
| 3-way: RFP / assumption / notes | RFP-sourced, assumption, client-notes-sourced | |
| 2-way: RFP / assumption | Literal roadmap wording | |
| Full 5-way now | RFP / assumption / trend / insight / architect-rec | ✓ |

**User's choice:** Full 5-way now
**Notes:** Matches rfp_engine_prompt.md + the rubric's traceability. Reconciled with "minimal, forward-compatible" below: the vocabulary is fixed now (superset), Phase 2 builds the machinery.

| Option | Description | Selected |
|--------|-------------|----------|
| Page/section + graph source_location | e.g. [RFP p.12 §3.2] backed by the graph node | ✓ |
| Page number only | e.g. [RFP p.12] | |
| You decide | — | |

**User's choice:** Page/section + graph source_location

| Option | Description | Selected |
|--------|-------------|----------|
| Yes — map confidence to tags | EXTRACTED→sourced, INFERRED/AMBIGUOUS→assumption | ✓ |
| No — tags independent of graph | Use graph only for citations | |

**User's choice:** Yes — map confidence to tags

| Option | Description | Selected |
|--------|-------------|----------|
| Minimal, forward-compatible | Lock only tag set + citation format; Phase 2 extends | ✓ |
| Defer everything to Phase 2 | Ad-hoc tagging now, retrofit later | |

**User's choice:** Minimal, forward-compatible
**Notes:** Reconciliation — vocabulary locked at 5-way now (forward-compatible superset); Phase 2 adds the Assumptions Ledger, self-check gate, and rubric grading without reworking D1.

---

## Checkpoint UX & summary shape

| Option | Description | Selected |
|--------|-------------|----------|
| Structured menu (AskUserQuestion) | Approve / Revise / Redo menu at each pause | ✓ |
| Typed keywords | Free-text approve/revise/redo | |
| You decide | — | |

**User's choice:** Structured menu (AskUserQuestion)

| Option | Description | Selected |
|--------|-------------|----------|
| Revise=targeted edit, Redo=fresh | Revise edits existing draft; Redo regenerates from scratch | ✓ |
| Both = regenerate w/ feedback | No distinction | |
| You decide | — | |

**User's choice:** Revise=targeted edit, Redo=fresh

| Option | Description | Selected |
|--------|-------------|----------|
| Write draft now, mark status | Write on generation (status: draft), flip to approved on approve | ✓ |
| Write only on approve | Draft stays in-session until approved | |

**User's choice:** Write draft now, mark status
**Notes:** Strongest disk-as-source-of-truth reading of CORE-04 — survives context reset mid-review.

| Option | Description | Selected |
|--------|-------------|----------|
| Fixed sections, every claim tagged | overview / functional / non-functional / constraints / gaps | ✓ |
| Free-form narrative + tags | Flowing narrative with inline tags | |
| You decide | — | |

**User's choice:** Fixed sections, every claim tagged

---

## Claude's Discretion

- PDF long-read page threshold, "Pages read: X of Y" coverage mechanics, scanned/image-only detection heuristic (IN-02) — deferred to research/planning (STATE.md flags smoke-testing against a real 50–100pp RFP).
- Config-param schema, run slug/date format, internal file naming under `runs/<slug>-<date>/`, and how the run record stores invocation params.

## Deferred Ideas

- BM25/lexical retrieval index (`src/`) from rfp_engine_prompt.md — superseded by graphify + native Read.
- Questions-first deliverable order from rfp_engine_prompt.md — roadmap locks D1 = Understanding Summary, D2 = Questions.
- `/test` + `/eval` contract-test & regression harness (rubric Engineering = 50%) — not in current roadmap; raise as backlog/roadmap item.
- Multi-agent cross-check (architect/skeptic/DM/client-proxy/reconciler) — later judgment-heavy deliverables.
