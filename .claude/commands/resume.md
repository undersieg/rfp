---
description: Continue past the P3 halt gate — validate the user's answers, record them, then run P4→P8.
argument-hint: ""
allowed-tools: Read, Write, Bash, Task, AskUserQuestion
---

# /resume — gate continuation

Only meaningful after `/run` (or `/analyze-rfp`) has HALTED at P3.

## 1. Validate answers (gate check)

```bash
.venv/bin/python -m src.controller resume-check
```

- **Exit non-zero (BLOCKED):** the answers are missing or unchanged since the gate fired. **Print the command's instruction verbatim and STAY HALTED.** Do not record anything, do not run P4. Tell the user:
  > Still halted. Add your answers to `input/answers/answers.md`, then run `/resume` again.
  Then stop.
- **Exit 0 (OK):** proceed to step 2.

## 2. Record answers

```bash
.venv/bin/python -m src.controller record-answers
```
This folds `input/answers/answers.md` into state, marks P3 done, clears the gate, and converts any unanswered P1 question into an explicit `[assumption]` (surfaced in `output/00_open_assumptions.md`). Read that file and carry those assumptions into downstream phases.

## 3. Continue P4→P8

Run the remaining phases in order using the phase recipe from `/run` (read `prompts/grounding.md` + each `prompts/p<n>.v1.md`, ground via `graphify query`/`graphify path`/`graphify explain` + `src.retrieval`, cross-check with viewpoints + `reconciler`, write output, `phase-done`, then AskUserQuestion Approve/Revise/Redo):

- P4 → output/06_architecture.md + output/02_diagrams/*.mmd
- P5 → state/wbs.json → `src.write_wbs` → output/03_wbs.xlsx
- P6 → output/05_team_allocation.md
- P7 → `src.validators` → output/07_consistency.md
- P8 → dispatch `judge` subagent → output/99_selfscore.md

## 4. Done

Print `.venv/bin/python -m src.controller status` and the P8 score summary.
