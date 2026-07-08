---
description: Run the P8 LLM-as-judge over the current output bundle → output/99_selfscore.md.
argument-hint: ""
allowed-tools: Read, Write, Bash, Task, AskUserQuestion
---

# /selfscore — P8 judge

1. Confirm the bundle exists (`.venv/bin/python -m src.controller status`); the judge needs at least requirements, risks, questions, architecture, WBS, and team outputs.
2. Read `prompts/p8.v1.md` and `docs/evaluation.md` (the AIResults rubric).
3. Dispatch the **`judge`** subagent via the Task tool. Instruct it to score the whole `output/` bundle 1–5 on each AIResults dimension — CompletenessAndDepth, GroundingAndRfpFaithfulness, HallucinationControl, QuestionQuality, InternalConsistency — with cited evidence, verifying `[RFP §x]` citations via `src.retrieval`, penalizing every unsourced claim and every internal inconsistency, and to **write the result to `output/99_selfscore.md`**.
4. Mark the phase done:
   ```bash
   .venv/bin/python -m src.controller phase-done P8 --output output/99_selfscore.md
   ```
5. Print the score table, the AIResults average, penalties applied, and the top-3 fixes to raise the score.
