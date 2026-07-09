---
description: Headline entry point — analyze an RFP end to end, producing all solution-architect deliverables with checkpoints and the P3 halt gate.
argument-hint: "<rfp.pdf> [client-notes] [sample-wbs.xlsx]"
allowed-tools: Read, Write, Bash, Task, AskUserQuestion
disable-model-invocation: true
---

# /analyze-rfp — the headline pipeline

Full RFP analysis. This is the named entry point; it runs **exactly the same pipeline as `/run`** (init + ingest the given RFP, then P1→P3 HALT→resume→P4–P8) with approve/revise/redo checkpoints after every deliverable.

## 1. Initialize from the arguments

- `$1` = RFP PDF (required). `$2` = optional client notes. `$3` = optional sample WBS xlsx.

**★ MANDATORY FIRST — build the knowledge graph (hard dependency, no silent fallback) ★** Run the `graphify` CLI on the RFP (append the client notes path too if `$2` is given — graphify merges paths) to build `graphify-out/graph.json`:

```bash
graphify "$1"
```

If `graphify` is missing, fails, or produces an **empty graph** (0-node "Graph is empty"), **STOP** and report the plain-language cause + one suggested fix. Do NOT ingest or run any phase without a non-empty graph.

Then build the complementary BM25 retrieval index:

```bash
.venv/bin/python -m src.controller init --rfp "$1" --wbs-example "${3:-input/wbs_example.xlsx}"
.venv/bin/python -m src.controller ingest
```
If `$2` (client notes) is given, copy it into `input/context/` and read it — treat it as `[insight]` context, never as RFP fact (RFP facts must cite `[RFP §x]`).
If ingest warns the RFP looks scanned/image-only, tell the user before proceeding.

## 2. Run P1 → P3 (grounded, checkpointed)

For each of P1 (requirements → output/00_requirements.md), P2 (risks → output/04_risks.md), P3 (questions → output/01_questions.md): read `prompts/grounding.md` + `prompts/p<n>.v1.md`, ground every claim via `graphify query`/`graphify path`/`graphify explain` (cite `source_location`) + `.venv/bin/python -m src.retrieval "<query>"` cited `[RFP §<section> p.<page>]`, cross-check with the `architect`/`skeptic`/`dm`/`client-proxy` viewpoints and `reconciler` (re-ground or demote any unsourced claim), write the output, `phase-done`, then **AskUserQuestion → Approve / Revise / Redo**.

## 3. ★ P3 HALT GATE — STOP ★

After the questions deliverable is approved:

```bash
.venv/bin/python -m src.controller load-questions state/questions.json
.venv/bin/python -m src.controller gate-fire
```

**STOP. Do not run P4.** Tell the user:

> HALTED at P3. Fill your answers into `input/answers/answers.md`, then run `/resume`.

P4–P8 run only after `/resume` validates and records the answers (which also marks P3 done). Do not proceed in this invocation.

## 4. After /resume: P4 → P8

(Handled by `/resume`, identical recipe.) P4 architecture + `output/02_diagrams/*.mmd` → P5 WBS (`state/wbs.json` → `src.write_wbs` → `output/03_wbs.xlsx`) → P6 team → P7 consistency (`src.validators` → `output/07_consistency.md`) → P8 judge (`output/99_selfscore.md`). Checkpoint after each.

## 5. Done

Print final `.venv/bin/python -m src.controller status` and the P8 score summary. Deliverables land in `output/`.
