---
description: Show pipeline status — phase table, halt state, open assumptions, and metrics.
argument-hint: ""
allowed-tools: Read, Write, Bash, Task, AskUserQuestion
---

# /status

1. Print the controller status (phase table, halt banner if awaiting answers, open P1 assumptions, total recorded phase time):
   ```bash
   .venv/bin/python -m src.controller status
   ```
2. If `output/00_open_assumptions.md` exists, read it and list the open (unanswered P1) assumptions.
3. If `state/metrics.json` exists, summarize per-phase time from it.
4. If the run is HALTED at P3, remind the user: fill `input/answers/answers.md`, then `/resume`.
5. Report concisely: current phase, what's next (`.venv/bin/python -m src.controller next`), any blockers.
