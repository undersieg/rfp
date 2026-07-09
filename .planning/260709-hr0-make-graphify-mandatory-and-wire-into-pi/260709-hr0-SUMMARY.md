---
quick_id: 260709-hr0
title: Make graphify mandatory and wire into pipeline steps
status: complete
date: 2026-07-09
commit: uncommitted (held for user review)
---

# Quick Task 260709-hr0 — Summary

## Outcome

graphify is now a **must-have** in the executable pipeline, not just in the docs.
It is the mandatory P0 first step (hard dependency, no silent fallback) and is wired
into the grounding of every phase. BM25 (`src.retrieval`) is retained as the
complementary full-text layer. **No `src/*.py` was changed** — this is a
prompt/command/doc change only.

## Files changed (11)

| File | Change |
|------|--------|
| `prompts/p0.v1.md` | Rewrote P0: `graphify <rfp>` CLI build is the mandatory first sub-step; hard-fail on missing/failed/empty (0-node) graph; BM25 index kept as complement; dual output (`graphify-out/graph.json` + `state/index.json`). |
| `prompts/grounding.md` | Rule 1 now "graph first, then retrieval" (`graphify query`/`path`/`explain`, cite `source_location`). Added "Graph audit → provenance" subsection: EXTRACTED→`[RFP §…]`, INFERRED/AMBIGUOUS→`[assumption]`. |
| `prompts/p1.v1.md` | Inputs: `graphify query` per area (functional / non-functional / constraints / integrations) before retrieval. |
| `prompts/p2.v1.md` | Inputs: graph queries for risk/gap areas; INFERRED/AMBIGUOUS edges called out as gap/risk seeds. |
| `prompts/p3.v1.md` | Inputs: graph queries over ambiguous areas; AMBIGUOUS nodes/edges flagged as clarification-question candidates. |
| `prompts/p4.v1.md` | New Grounding section: `graphify query` + `graphify path` to trace requirement→component for the traceability map. |
| `prompts/p5.v1.md` | Ground each WBS workstream on graph + retrieval + Architecture Decisions. |
| `prompts/p6.v1.md` | Confirm component→role coverage against the graph (`graphify query`/`explain`). |
| `prompts/p7.v1.md` | New traceability-chain check via `graphify path`/`explain`. |
| `prompts/p8.v1.md` | Judge must confirm `[RFP §…]` claims are graph-grounded (EXTRACTED + `source_location`). |
| `.claude/commands/run.md` | Setup: mandatory `graphify "$1"` CLI build + hard-fail before ingest; phase-recipe grounding line updated; P0 table row updated. |
| `.claude/commands/run-phase.md` | Step 3 grounding graph-first; P0 table row updated. |
| `.claude/commands/resume.md` | P4→P8 grounding line now graph + retrieval. |
| `.claude/commands/analyze-rfp.md` | Init: mandatory `graphify` CLI build + hard-fail; P1–P3 grounding updated. |
| `.planning/STATE.md` | Marked the 2026-07-08 demotion bullet SUPERSEDED (kept for history); appended dated "Correction (2026-07-09)" note; added Quick Tasks Completed row. |

## Verification

- `graphify query`/`path`/`explain` present in `grounding.md` and `prompts/p1–p4`. ✓
- graphify build + hard-fail present in `p0.v1.md`, `run.md`, `run-phase.md`, `analyze-rfp.md`. ✓
- `git diff --name-only -- 'src/*.py'` → empty (no source changed). ✓

## Notes / follow-ups

- **Not committed.** The commit was held for user review (standing rule: commit only
  when asked; and the working tree already carried unrelated pre-existing changes in
  `output/`, `state/`, `input/`). Commit scope, when approved, is the 11 files above
  plus the three `.planning/quick/260709-hr0-*` artifacts.
- **`graphify` CLI is installed** at `~/.local/bin/graphify` (pip package `graphifyy`,
  binary `graphify`). The earlier "not installed" note was a wrong check (`which graphifyy`
  instead of `which graphify`) — corrected.
- **Keyless caveat (headless CLI vs. skill):** the pipeline now calls the `graphify` CLI
  directly, not the `/graphify` skill. The skill's keyless path dispatched in-session
  subagents for semantic extraction; the headless CLI does semantic extraction only when
  `GEMINI_API_KEY`/`GOOGLE_API_KEY` is set, otherwise it falls back to structural
  extraction — which on a text-only RFP can yield a thin/empty graph and trip the P0
  hard-fail. Mitigation: set a key, or pre-build the graph, before the first real `/run`.
  (This is a change from the original `.planning` D-06 "drive the skill for keyless"
  rationale — made per explicit user direction to use the `graphify` CLI.)
- **Doc drift resolved partially:** CLAUDE.md and REQUIREMENTS.md already stated graphify
  as mandatory, so they needed no change; STATE.md was the out-of-sync doc and is now
  corrected. The P0 architecture diagram (`output/02_diagrams/tools_and_gsd.mmd`) already
  depicts graphify as P0 — now consistent with the executable pipeline.
