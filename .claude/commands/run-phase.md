---
description: Run a single pipeline phase (P0..P8) in isolation, grounded and checkpointed.
argument-hint: "<P0..P8>"
allowed-tools: Read, Write, Bash, Task, AskUserQuestion
---

# /run-phase — one phase in isolation

Runs exactly the phase named in `$1` (e.g. `P4`). Does not advance to the next phase.

## Steps

1. Confirm state and that prerequisites are done:
   ```bash
   .venv/bin/python -m src.controller status
   ```
   If the target phase's predecessors are not `done`, tell the user and stop (except when re-running a phase deliberately).
2. Read `prompts/grounding.md`, then read the phase prompt `prompts/p<n>.v1.md` and follow it exactly.
3. **Ground everything — graph first.** Query the knowledge graph via `graphify query`/`graphify path`/`graphify explain` (cite `source_location`; EXTRACTED→RFP-sourced, INFERRED/AMBIGUOUS→`[assumption]`), then pull the exact span with `.venv/bin/python -m src.retrieval "<query>"` and cite `[RFP §<section> p.<page>]`. Every material claim carries exactly one tag: `[RFP §x] [assumption] [trend] [insight] [architect-rec]`. (The graph is built in P0 — if `graphify-out/graph.json` is missing, run P0 first.)
4. **Cross-check** (P1,P2,P4,P5,P6): dispatch relevant viewpoints via Task (`architect`, `skeptic`, `dm`, `client-proxy`) then `reconciler`; apply only surviving claims; re-ground or demote any skeptic-flagged unsourced claim.
5. Write the phase output:

   | Phase | Prompt | Output | Controller |
   |-------|--------|--------|------------|
   | P0 | (graphify + controller) | graphify-out/graph.json + state/index.json | `graphify <rfp>` (mandatory, hard-fail on missing/empty) + `controller ingest` |
   | P1 | prompts/p1.v1.md | output/00_requirements.md | `phase-done P1 --output output/00_requirements.md` |
   | P2 | prompts/p2.v1.md | output/04_risks.md | `phase-done P2 --output output/04_risks.md` |
   | P3 | prompts/p3.v1.md | output/01_questions.md | `load-questions state/questions.json` + `gate-fire` (NO phase-done) |
   | P4 | prompts/p4.v1.md | output/06_architecture.md + output/02_diagrams/*.mmd | `phase-done P4 --output output/06_architecture.md` |
   | P5 | prompts/p5.v1.md | output/03_wbs.xlsx | build state/wbs.json → `write_wbs` → `phase-done P5 --output output/03_wbs.xlsx` |
   | P6 | prompts/p6.v1.md | output/05_team_allocation.md | `phase-done P6 --output output/05_team_allocation.md` |
   | P7 | prompts/p7.v1.md | output/07_consistency.md | run `src.validators` → `phase-done P7 --output output/07_consistency.md` |
   | P8 | prompts/p8.v1.md | output/99_selfscore.md | dispatch `judge` subagent → `phase-done P8 --output output/99_selfscore.md` |

6. **P3 note:** after writing questions, `load-questions` + `gate-fire`, then STOP and tell the user to fill `input/answers/answers.md` and run `/resume`. Do not phase-done P3 (that happens at resume).
7. **P5 note:** `.venv/bin/python -m src.write_wbs state/wbs.json -o output/03_wbs.xlsx` (every row needs effort + confidence + provenance).
8. **Checkpoint:** use **AskUserQuestion** — **Approve** / **Revise** / **Redo**. Revise → rewrite with feedback; Redo → redo from scratch; Approve → finish (do not auto-advance).
