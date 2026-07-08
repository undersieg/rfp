# Claude Code Project Prompt — RFP Analysis Engine

> Paste the block below as the opening instruction to Claude Code in a fresh repo.
> Designed for a **4-hour workshop build**, **testability-first**, scoring against the
> attached evaluation function (Engineering 50% / HumanResults 30% / AIResults 20%).

---

## ROLE & GOAL

You are building a **Claude Code project** (not a standalone tool, not an API client) that ingests an RFP PDF and produces architect-grade deliverables. All reasoning/LLM work runs **inside the Claude Code session** — never call the Anthropic API or any external LLM API. Use Claude Code's own agents, subagents, and slash commands for anything that requires an LLM.

Optimized against `docs/evaluation.md` (copied from `funkcja_oceny.md`):

```
Score = 0.50 × Engineering + 0.30 × HumanResults + 0.20 × AIResults   (scale 1–5)
```

Engineering is half the grade, so build modular, testable, resumable, and cheap — not one giant prompt.

## THE TWO-LAYER RULE (read this first — it resolves the "no API" constraint)

This project has a strict separation. Getting this wrong breaks the core constraint.

- **Deterministic layer = code you write and run** (`src/`, `tests/`, Makefile). This is ONLY plumbing: PDF text extraction, chunking/indexing, xlsx writing, JSON-schema validation, state read/write, file orchestration. **This code contains ZERO LLM calls.** No `import anthropic`, no API keys, no HTTP to any model provider. If you're tempted to call an LLM from code, stop — that work belongs in the reasoning layer.
- **Reasoning layer = Claude Code itself.** Every phase that needs judgment (extract requirements, write questions, design architecture, estimate, review) is performed by **Claude Code executing a slash command / subagent** that reads the prepared context files and writes the output artifact. The deterministic layer prepares inputs and validates outputs; Claude Code does the thinking in-session.

Concretely: a phase = (1) a small script that gathers the grounded context into a prompt-ready file, then (2) a Claude Code slash command that reads it and produces the deliverable, then (3) a validator script that checks the result. The controller is a thin runner that sequences these and manages state. **No step (1) or (3) ever invokes an LLM.**

## HARD CONSTRAINTS

1. **Claude Code native for all reasoning.** See two-layer rule. Code = plumbing only.
2. **4-hour budget.** A thin end-to-end pipeline that runs beats any one perfect stage. Every phase demoable in isolation.
3. **Testability first.** Scaffold the harness before pipeline logic. A phase isn't done without a fixture and a passing check.
4. **Human-in-the-loop gate is real and enforced.** After the Questions deliverable, the engine **halts** and will not proceed until validated answers are supplied.
5. **Resumable at any point.** State persisted after every phase; stop, add input, resume without redoing work.
6. **Grounded, not hallucinated.** Every material claim carries a provenance tag: `[RFP §x]`, `[assumption]`, `[trend]`, `[insight]`, or `[architect-rec]`. Unsourced business/technical/organizational claims are defects.

## INPUTS

- `input/rfp.pdf` — the RFP (primary input).
- `input/context/` — optional market trends, client insights, domain notes (`.md`/`.txt`).
- `input/wbs_example.xlsx` — WBS template to mirror. **If absent, use the default schema below** and flag that no example was provided.
- `input/answers/answers.md` — where human answers to the gate land.

## PIPELINE (enterprise RFP-analysis workflow)

Discrete, independently runnable phases. Each reads shared state, writes its artifact, updates state, and can re-run alone.

```
P0  Ingest & Index        → extract PDF text, chunk, build queryable index of the RFP
P1  Requirements Extract   → structured functional / non-functional / constraints table
P2  Gap & Risk Detection   → missing info, ambiguities, risks + mitigations
P3  Questions to Client    → prioritized clarification questions       ← ★ HALT GATE ★
    ───────────────────── PAUSE: wait for validated answers ─────────────────────
P4  Architecture Synthesis → solution options, trade-offs, diagrams
P5  WBS / Estimation       → work breakdown + effort, in the Excel template shape
P6  Team Allocation        → roles, FTE, staffing model aligned to WBS + architecture
P7  Consistency Review     → cross-check all artifacts for contradictions
P8  Assemble & Self-Score  → bundle deliverables + run the LLM-as-judge rubric
```

Traceability is a first-class requirement: maintain the chain **requirement → architectural decision → cost / team / timeline** so any line item can be traced back to an RFP clause or a tagged assumption.

### Deliverables
1. **Questions to the client** — `output/01_questions.md` (gate output).
2. **Diagrams** — `output/02_diagrams/` (Mermaid `.mmd` + rendered `.svg`): context/C4-ish, data flow, deployment.
3. **WBS Excel** — `output/03_wbs.xlsx`, mirroring `input/wbs_example.xlsx`.
4. **Risks** — `output/04_risks.md` (register: risk, likelihood, impact, mitigation, owner, provenance).
5. **Team allocation** — `output/05_team_allocation.md` (roles, seniority, FTE, phase mapping, rationale).

Supporting: `output/00_requirements.md`, `output/06_architecture.md`, `output/99_selfscore.md`.

### Default WBS schema (only if no example provided)
Columns: `WBS ID | Workstream | Task | Description | Dependencies | Role | Est. Effort (person-days) | Confidence (H/M/L) | Provenance`. Sheet `WBS` + summary sheet `Rollup` (effort per workstream + total). Always inspect the real example first and match its columns/sheets when present.

## THE HALT GATE (implement precisely)

- P3 writes `output/01_questions.md`: questions grouped by theme, each tagged with **why it matters** (`[scope]`/`[estimate]`/`[architecture]`/`[risk]`) and priority (P1/P2/P3).
- Controller then writes `state/AWAITING_ANSWERS`, prints instructions, and **exits**:
  > "Answer questions in `input/answers/answers.md` (one answer per question ID). You may add extra Q&A from other teams. Then type `/resume` in this session."
- **Resume is validated, not silent.** On `/resume`:
  - If `input/answers/answers.md` is missing or unchanged since the gate fired → refuse to proceed, re-print instructions, stay halted.
  - Parse answers, map each to its question ID, fold into `state/run.json`.
  - Any **unanswered P1** question is not silently guessed: it becomes an explicit `[assumption]` recorded in state AND surfaced in a `output/00_open_assumptions.md` list the human sees before downstream phases run.
  - Only then clear the flag and continue from P4.

## RETRIEVAL / GROUNDING (P0)

Build a **queryable index of the RFP** so later phases pull grounded snippets instead of re-reading the whole PDF (better grounding, fewer tokens). **Use keyword/lexical retrieval (e.g. BM25 or structured section lookup) — NOT vector embeddings**, because embeddings would require downloading a model or an API and don't fit the budget or the zero-API rule. Requirements:
- Pure local, zero network at query time, zero LLM calls in the retrieval code.
- Index stores each chunk with its **source span** (page + section) for provenance.
- Exposes one interface: `query(question) → [grounded snippets with citations]`, called by phases when assembling context.
- Ship this `query()` interface first; a smarter backend is a stretch goal, not a blocker. (A queryable relationship graph is a nice-to-have; only attempt if P0–P8 already run.)

## MULTI-AGENT CROSS-CHECK (anti-hallucination — scope it to fit time)

Judgment-heavy phases (P2 risks, P4 architecture, P5 estimation, P7 consistency) use **subagents with distinct viewpoints**, reconciled:
- **Solution Architect** — feasibility, design coherence.
- **Skeptic / Red-team** — challenges every unsourced claim, hunts hallucination and optimistic estimates.
- **Delivery Manager** — cost, staffing, timeline realism.
- **Client-proxy** — "does this actually answer the RFP and the client's real problem?"

A **reconciler** merges outputs, keeps only claims that survive cross-check, logs disagreements as open items. **A Skeptic-flagged unsourced claim is never merged** — find provenance or demote to `[assumption]`.
> **Budget guard:** the full 4-viewpoint pass is required only for **P4 (architecture)** and **P7 (consistency)** — the highest-risk phases. For P2 and P5, a single Skeptic pass is acceptable if time is short. Do not let orchestration overrun the demo.

## TESTABILITY (build FIRST — it's 50% of the score)

- `tests/fixtures/` — 1 tiny synthetic RFP (`.pdf` + expected-shape `.json`) so the whole pipeline runs in seconds without the real PDF.
- **Contract tests per phase:** validate each output against a JSON schema (required sections present, provenance tags present, no empty required fields). Fast, deterministic, **no LLM**.
- **Structural assertions:** "≥3 P1 questions", "every WBS row has effort + provenance", "risk count > 0", "no claim without a provenance tag".
- **Regression harness:** `/eval` runs fixtures through the pipeline and prints a scorecard mapped to `docs/evaluation.md` categories, so version A vs B is comparable and regressions surface.
- **A/B switch:** phase prompts live in versioned files (`prompts/pX.vN.md`); record which version scored higher.
- Provide `/test` (contracts, seconds) and `/run` (full pipeline), both driven from inside the Claude Code session.

Note: contract tests validate structure and are LLM-free, so they run in CI-speed. The reasoning quality is checked separately by the P8 judge — keep the two concerns separate.

## STATE, EFFICIENCY & AUTONOMY

- Single source of truth: `state/run.json` (phase status, requirements, assumptions, answers, provenance index). Every phase reads/writes it — this is what enables resume.
- Log time (and, where observable, token/context size) per phase to `state/metrics.json`; self-score reports cost. Prefer `query()` retrieval over dumping the whole RFP into context.
- Idempotent phases: re-running a completed phase reuses cached output unless inputs changed (`--force` overrides).

## SELF-EVALUATION (P8 — LLM-as-judge, the 20%)

A judge subagent scores the bundle against the AIResults rubric — CompletenessAndDepth, GroundingAndRfpFaithfulness, HallucinationControl, QuestionQuality, InternalConsistency — 1–5 each with written justification and cited evidence → `output/99_selfscore.md`. It must penalize any unsourced claim and any internal inconsistency (e.g. architecture assumes Kubernetes but WBS/staffing has no DevOps/SRE; HA promised but no HA infra cost; timeline vs. scope mismatch).

## REPO LAYOUT

```
.claude/            # Claude Code config
  agents/           # architect.md, skeptic.md, dm.md, client-proxy.md, judge.md, reconciler.md
  commands/         # /run-phase, /resume, /selfscore  (these do the reasoning)
prompts/            # versioned phase prompts pX.vN.md
src/                # controller, retrieval query() interface, context builders, validators, xlsx writer (NO LLM calls)
docs/evaluation.md  # copied rubric — source of truth for scoring
input/              # rfp.pdf, context/, wbs_example.xlsx, answers/
output/             # 5 deliverables + supporting artifacts
state/              # run.json, metrics.json, AWAITING_ANSWERS flag
tests/fixtures/     # synthetic RFP + expected shapes
Makefile            # optional thin wrapper; primary interface is /slash commands in-session
```

## BUILD ORDER (fits 4 hours — MVP first, stretch last)

**MVP path (must finish — ~3h):**
1. **(40m) Skeleton + testability:** layout, `state/run.json` schema, slash commands, contract-test harness, 1 synthetic fixture, `docs/evaluation.md`. Prove `/test` runs.
2. **(40m) P0 ingest + `query()` (lexical), P1 requirements extraction**, contract tests for both.
3. **(45m) P2 risks + P3 questions + HALT GATE.** Demo the validated pause/resume loop on the fixture — this is the headline feature, protect its time.
4. **(45m) P4 diagrams + P5 WBS xlsx (match example) + P6 team allocation**, grounded, single-Skeptic cross-check where time-limited.

**Stretch (if time remains — ~1h buffer):**
5. **(20m) P7 full 4-viewpoint consistency review + P8 self-score.** Run on the real `rfp.pdf`.
6. **(remaining) Polish the scorecard; only then consider the relationship-graph backend.**

> If falling behind, cut in this order: relationship graph → extra viewpoints on P2/P5 → SVG rendering (keep `.mmd`). **Never cut: the halt gate, provenance tags, contract tests, or the WBS output.**

## HOW IT'S DRIVEN (in-session, from the Claude Code prompt)

Everything is operated **from inside the Claude Code session** by typing slash commands at the Claude Code prompt — not by shelling out to an external CLI. Claude Code runs the plumbing scripts itself (via its own tools) as part of executing each command. Provide these slash commands:

- `/run` — run the full pipeline from the current state; stops at the halt gate.
- `/run-phase <P0..P8>` — run a single phase in isolation.
- `/resume` — validate answers and continue from P4 (see halt gate).
- `/status` — print phase status, open assumptions, and metrics from `state/run.json`.
- `/test` — run the LLM-free contract tests against fixtures.
- `/eval` — run fixtures through the pipeline and print the rubric-mapped scorecard.
- `/selfscore` — run the P8 judge on the current bundle.

A Makefile may exist as a thin convenience wrapper, but the intended and demoed interface is these slash commands inside Claude Code.

## DEFINITION OF DONE

- Typing `/run` in the Claude Code session produces all 5 deliverables + self-score.
- The run **halts at P3** and, after answers are added to `input/answers/answers.md`, **`/resume` continues only when answers validate**; unanswered P1s appear as explicit open assumptions.
- Every deliverable claim is provenance-tagged; the self-score flags none unsourced.
- `/test` and `/eval` pass in-session and print a rubric-mapped scorecard.
- No API keys anywhere; `src/` contains no LLM calls; all reasoning ran via Claude Code in-session.

**Start now** by (a) confirming the two-layer split in one sentence, then (b) proposing the `state/run.json` schema and the contract-test harness. Wait for my go-ahead before implementing phases.
