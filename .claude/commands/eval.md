---
description: Run the deterministic rubric scorecard and note any regression vs the previous run.
argument-hint: ""
allowed-tools: Read, Write, Bash, Task, AskUserQuestion
---

# /eval — rubric scorecard (deterministic)

1. Run the LLM-free scorecard:
   ```bash
   .venv/bin/python -m src.eval_scorecard
   ```
2. Present the scorecard mapped to the `docs/evaluation.md` rubric (Engineering 50% / HumanResults 30% / AIResults 20%, with the deterministic proxies per sub-dimension).
3. **Regression check:** compare against the previous scorecard if one was saved (e.g. under `state/` or `output/`). Call out any sub-score that dropped and why.
4. Keep this separate from `/selfscore`: `/eval` guards regressions with deterministic proxies; `/selfscore` grades reasoning quality with the judge.
5. Report the headline number and any regressions concisely.
