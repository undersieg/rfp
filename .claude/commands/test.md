---
description: Run LLM-free contract validators and the pytest fixtures; print pass/fail.
argument-hint: ""
allowed-tools: Read, Write, Bash, Task, AskUserQuestion
---

# /test — contract tests (no LLM)

1. Run the structural contract validators over `output/` (exit 0 = pass, non-zero = fail):
   ```bash
   .venv/bin/python -m src.validators
   ```
   Report each `PASS`/`FAIL` line and the summary.
2. If a `tests/` suite exists, run pytest:
   ```bash
   .venv/bin/python -m pytest tests/ -q
   ```
3. Print a single clear verdict: **ALL PASS** or **FAIL** with the failing checks listed.
4. Do not fix anything here — just report. If validators fail, point to the offending deliverable and the contract it broke (e.g. missing provenance tag, WBS row without effort/confidence, empty required section, component with no WBS task or team role).
