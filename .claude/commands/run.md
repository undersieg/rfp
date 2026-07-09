---
description: Run the full RFP pipeline from current state, phase by phase, halting hard at the P3 answers gate.
argument-hint: "[optional: path to RFP pdf]"
allowed-tools: Read, Write, Bash, Task, AskUserQuestion
---

# /run — full pipeline

Runs P0→P8 in order from wherever state currently is. **Stops dead at the P3 halt gate** and does not touch P4 until answers are validated.

## 0. Setup (only if an RFP arg is given)

If `$1` is a path to an RFP PDF, build the knowledge graph FIRST, then initialize and ingest:

**★ MANDATORY — build the graph (hard dependency, no silent fallback) ★** Run the `graphify` CLI on the RFP to build `graphify-out/graph.json`:

```bash
graphify "$1"
```

If `graphify` is missing, fails, or produces an **empty graph** (0-node "Graph is empty"), **STOP** — report the plain-language cause + one suggested fix. Do NOT ingest or run any phase without a non-empty graph.

Then the BM25 retrieval index (the complementary full-text layer):

```bash
.venv/bin/python -m src.controller init --rfp "$1" --wbs-example input/wbs_example.xlsx
.venv/bin/python -m src.controller ingest
```

Otherwise assume state exists. Always start by reading state and the shared grounding rules:

```bash
.venv/bin/python -m src.controller status
```
Read `prompts/grounding.md` (provenance vocab + citation rules) — it governs every phase.

## 1. Determine where to resume

```bash
.venv/bin/python -m src.controller next
```
Run each pending phase in order using the phase recipe below. Skip phases already `done`.

## 2. Phase recipe (apply per phase)

For each phase P in {P0,P1,P2,P3,P4,P5,P6,P7,P8}:

1. Read `prompts/p<n>.v1.md` and follow it exactly. Ground every claim: query the graph first via `graphify query`/`graphify path`/`graphify explain` (cite `source_location`; EXTRACTED→RFP-sourced, INFERRED/AMBIGUOUS→`[assumption]`), then pull the exact span with `.venv/bin/python -m src.retrieval "<query>"` and cite `[RFP §<section> p.<page>]`. Untagged claims are defects — use `[RFP §x] [assumption] [trend] [insight] [architect-rec]`.
2. **Cross-check (substantive phases P1,P2,P4,P5,P6):** dispatch the relevant viewpoints with the Task tool — `architect`, `skeptic`, `dm`, `client-proxy` — then `reconciler`. Apply only surviving claims. A skeptic-flagged unsourced claim is re-grounded via retrieval or demoted to `[assumption]`; never shipped untagged.
3. Write the phase output file (table below).
4. Mark done: `.venv/bin/python -m src.controller phase-done P<n> --output <file>` — **except P3** (see gate below).
5. **Checkpoint:** use **AskUserQuestion** — options **Approve** / **Revise** / **Redo**.
   - Approve → next phase.
   - Revise → incorporate the feedback, rewrite the output, re-checkpoint.
   - Redo → redo the phase from scratch, re-checkpoint.

| Phase | Prompt | Output |
|-------|--------|--------|
| P0 ingest | graphify graph build (mandatory, hard-fail) + controller ingest | graphify-out/graph.json + state/index.json |
| P1 requirements | prompts/p1.v1.md | output/00_requirements.md |
| P2 risks | prompts/p2.v1.md | output/04_risks.md |
| P3 questions | prompts/p3.v1.md | output/01_questions.md |
| P4 architecture | prompts/p4.v1.md | output/06_architecture.md + output/02_diagrams/*.mmd |
| P5 WBS | prompts/p5.v1.md | output/03_wbs.xlsx |
| P6 team | prompts/p6.v1.md | output/05_team_allocation.md |
| P7 consistency | prompts/p7.v1.md | output/07_consistency.md |
| P8 self-score | prompts/p8.v1.md | output/99_selfscore.md |

## 3. ★ P3 HALT GATE — STOP HERE ★

After writing `output/01_questions.md` and passing its checkpoint:

```bash
.venv/bin/python -m src.controller load-questions state/questions.json   # questions JSON you produced (id,text,theme,priority)
.venv/bin/python -m src.controller gate-fire
```

Then **STOP THE PIPELINE**. Do **NOT** run P4. Tell the user:

> HALTED at P3. Fill your answers into `input/answers/answers.md`, then run `/resume`.

Do not proceed past this point in the same invocation. P4–P8 only run after `/resume` validates and records answers (that also marks P3 done).

## 4. Special-phase notes

- **P5 WBS:** produce `state/wbs.json` (every row: effort + confidence + provenance), then `.venv/bin/python -m src.write_wbs state/wbs.json -o output/03_wbs.xlsx`, then `phase-done P5 --output output/03_wbs.xlsx`.
- **P7 consistency:** run `.venv/bin/python -m src.validators` and reconcile viewpoints; write `output/07_consistency.md` noting any architecture↔WBS↔team↔timeline mismatch; `phase-done P7 --output output/07_consistency.md`.
- **P8:** dispatch the `judge` subagent (see `/selfscore`) to write `output/99_selfscore.md`, then `phase-done P8 --output output/99_selfscore.md`.

## 5. Done

After P8, print `.venv/bin/python -m src.controller status` and the P8 score summary.
