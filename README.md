# RFP Analyzer

A **Claude Code project** that reads an RFP PDF and produces architect-grade
early deliverables — requirements, clarification questions, architecture +
diagrams, an Excel WBS, a risk register, and a team plan — every claim grounded
and provenance-tagged. Optimized against `docs/evaluation.md`
(Engineering 50% / HumanResults 30% / AIResults 20%).

## The two-layer rule (core constraint)

- **Deterministic layer (`src/`)** — pure plumbing, **zero LLM calls**: PDF text
  extraction + chunking, a local BM25 `query()` index, JSON/xlsx writers,
  contract validators, state + the halt gate. No API keys anywhere.
- **Reasoning layer (Claude Code in-session)** — every judgment phase is a slash
  command that reads grounded context via `query()` and writes an artifact.

## Pipeline (P0–P8, resumable)

```
P0 Ingest & Index   → state/index.json (BM25 query with page+section spans)
P1 Requirements     → output/00_requirements.md
P2 Risks            → output/04_risks.md
P3 Questions        → output/01_questions.md      ★ HALT GATE ★
   ── pause: fill input/answers/answers.md, then /resume (validated) ──
P4 Architecture     → output/06_architecture.md + output/02_diagrams/*.mmd
P5 WBS / Estimation → output/03_wbs.xlsx  (mirrors input/wbs_example.xlsx columns)
P6 Team Allocation  → output/05_team_allocation.md
P7 Consistency      → output/07_consistency.md  (component → WBS → role map)
P8 Self-Score       → output/99_selfscore.md  (LLM-judge) + /eval scorecard
```

## Run it (slash commands, in-session)

- `/analyze-rfp <rfp.pdf>` — full pipeline (halts at P3).
- `/run`, `/run-phase <P0..P8>`, `/resume`, `/status`, `/test`, `/eval`, `/selfscore`.

Every material claim carries one tag: `[RFP §x]` `[assumption]` `[trend]`
`[insight]` `[architect-rec]`. Unsourced claims are defects.

## Grounding & anti-hallucination

- The **halt gate** is enforced: `/resume` refuses to proceed unless
  `input/answers/answers.md` changed since the gate fired; unanswered **P1**
  questions become explicit assumptions in `output/00_open_assumptions.md`.
- Six subagent viewpoints (`.claude/agents/`): architect, skeptic, dm,
  client-proxy, judge, reconciler. A skeptic-flagged unsourced claim is never
  merged — it is re-grounded or demoted to `[assumption]`.

## Testing & measurement (Engineering = 50%)

```bash
.venv/bin/python tests/run_tests.py      # 9 LLM-free plumbing + contract tests
.venv/bin/python -m src.eval_scorecard   # rubric-mapped scorecard + regression
```

`/eval` is deterministic (regression/A-B of prompt versions); `/selfscore` is the
qualitative LLM judge. Prompts are versioned (`prompts/p*.v1.md`) for A/B.

## Reusability

Point at any RFP with no code change:

```bash
.venv/bin/python -m src.controller init --rfp path/to/other.pdf
.venv/bin/python -m src.controller ingest
# then run the phases (each is a slash command in-session)
```

## Setup

```bash
uv venv .venv
uv pip install --python .venv/bin/python openpyxl pypdf reportlab
python scripts/gen_sample_inputs.py     # builds input/rfp.pdf + wbs_example.xlsx
```

## Layout

```
.claude/agents/    six reconciled subagent viewpoints
.claude/commands/  /analyze-rfp /run /run-phase /resume /status /test /eval /selfscore
prompts/           grounding.md + versioned phase prompts p0..p8
src/               plumbing (NO LLM): ingest, retrieval, controller, validators, write_wbs, eval_scorecard
input/             rfp.(md|pdf), wbs_example.xlsx, context/, answers/
output/            the six+ deliverables (committed as demo evidence)
state/             run.json (source of truth), index.json, metrics, scorecard
tests/             fixtures + dep-free test harness
docs/evaluation.md the rubric — source of truth for scoring
.planning/         GSD planning artifacts (roadmap, phases, requirements)
```

The current `output/` is a real run on the sample NordMart RFP: deterministic
`/eval` scores **4.98 / 5**.
