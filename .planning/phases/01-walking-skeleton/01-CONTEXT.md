# Phase 1: Walking Skeleton - Context

**Gathered:** 2026-07-08
**Status:** Ready for planning

<domain>
## Phase Boundary

Deliver a complete, demoable end-to-end slice: `/analyze-rfp <pdf>` → graphify knowledge-graph ingestion (mandatory first step, keyless, hard-fail on missing/empty) → native PDF read with coverage reporting → **Deliverable 1: a grounded understanding summary** → approve/revise/redo checkpoint → the whole run persisted to a per-run folder on disk.

**In scope:** the command surface + input discovery, the graphify ingestion step, native PDF reading with "Pages read: X of Y" + scanned-PDF warning, client-notes ingestion into the graph, D1 (understanding summary) only, the approve/revise/redo checkpoint, and per-run disk persistence.

**Out of scope (later phases):** the shared grounding *engine* — Assumptions Ledger, skeptical self-check gate, cross-deliverable consistency pass, rubric grading (Phase 2); the Excel WBS writer (Phase 2); clarification questions + answers pause + Mermaid diagrams + Architecture Decisions list (Phase 3); WBS/risk/team deliverables + whole-run consistency pass (Phase 4). Deliverables 2–6 are explicitly NOT built here.

Requirements covered: CORE-01, CORE-02, CORE-03, CORE-04, CORE-05, GRAPH-01, GRAPH-02, GRAPH-03, GRAPH-04, IN-01, IN-02, IN-03, D1-01, D1-02, D1-03.
</domain>

<decisions>
## Implementation Decisions

### Input discovery & invocation
- **D-01:** `/analyze-rfp <path>` accepts an explicit PDF path; if no path is given, auto-discover a single PDF in a conventional `input/` folder (path-arg-with-folder-fallback). Explicit when wanted, drop-and-run when not.
- **D-02:** Design the input surface to anticipate **multiple input PDFs** (an RFP package can be several files — graphify natively merges multiple paths into one graph) and **additional configuration params**. The skeleton's argument handling should be extensible, not hard-wired to exactly one PDF and zero options.
- **D-03:** Reusability (CORE-05) is achieved by the per-run folder + fixed conventions, not by editing code — a different RFP is a new run with no rewrite.

### Run-folder layout & persistence
- **D-04:** Each run lives in `runs/<slug>-<date>/` (per CLAUDE.md), self-contained. This resolves the direct conflict with `prompts/rfp_engine_prompt.md`'s `input/`+`output/`+`state/` single-layout proposal — the `runs/<slug>-<date>/` layout wins because it satisfies one-RFP-per-run reuse and versioning without manual folder clearing.
- **D-05:** Copy the input PDF (and any client-notes) into the run folder (e.g. `00-inputs/`), **and** record the invocation params + inputs used for the run so it is reproducible and versionable (disk is the source of truth per CORE-04). A run should be re-explainable from its folder alone.

### graphify ingestion (mandatory first step)
- **D-06:** Drive the **`/graphify` skill in-session** (dispatching Claude general-purpose subagents for semantic extraction) rather than shelling out to the `graphifyy` CLI headless. This is the only path that performs *keyless* semantic extraction (GRAPH-03) — the CLI without a Gemini/Google key would skip semantic extraction. graphify's own skill auto-installs `graphifyy` (uv/pipx/pip) and falls straight through to subagent dispatch when no `GEMINI_API_KEY`/`GOOGLE_API_KEY` is set.
- **D-07:** The graph lives **inside the run folder**: `runs/<slug>-<date>/graphify-out/`. graphify writes `graphify-out/` relative to cwd by default, so the run must be executed with cwd = the run folder (or the outputs relocated into it) to keep the graph part of the versionable, isolated run.
- **D-08:** Hard-fail definition = graphify's own **0-node "Graph is empty" error** (it prints this and exits 1 at its build step). No extra sparse-graph heuristic in Phase 1 — trust graphify's signal. Any non-empty graph proceeds.
- **D-09:** On any graphify failure (not installed / install failed / extraction failed / empty graph), show a **plain-language cause + one suggested fix, then stop** — no silent fallback (GRAPH-02). Non-dev-friendly but still a hard stop.
- **D-10:** If a client-notes file is present it is fed into the same graphify corpus (graphify treats it as a doc), so deliverables reason over one merged graph (IN-03).

### D1 provenance tagging (vocabulary + citation only; Phase 2 builds the machinery)
- **D-11:** Adopt the **full 5-way provenance vocabulary** as the locked convention: `[RFP §x]` (RFP-sourced), `[assumption]`, `[trend]`, `[insight]` (client-notes/domain), `[architect-rec]`. This matches `prompts/rfp_engine_prompt.md` and the rubric's traceability requirement (`funkcja_oceny.md` §2.3), and enriches beyond the roadmap's literal two-way wording (GRND-01) — a legitimate HOW-level enrichment. In D1 itself mostly `[RFP §x]` / `[assumption]` / `[insight]` will appear; `[trend]` / `[architect-rec]` mainly surface in later deliverables but the vocabulary is fixed now so nothing gets reworked.
- **D-12:** RFP-sourced claims are cited as **page/section + graph `source_location`** when available (e.g. `[RFP p.12 §3.2]` backed by the graph node). Ties every claim to both the PDF and the graph (GRAPH-04).
- **D-13:** The graph's **EXTRACTED / INFERRED / AMBIGUOUS** confidence **drives** the tag: EXTRACTED → RFP-sourced; INFERRED / AMBIGUOUS → `[assumption]` or flagged uncertain. Keeps D1 honest about what the graph actually knows (GRAPH-04).
- **D-14:** Phase 1 locks **only the vocabulary + citation format** (minimal, forward-compatible). The Assumptions Ledger, skeptical self-check gate, and rubric grading are Phase 2 and must extend this convention without reworking D1.

### Checkpoint UX & D1 structure
- **D-15:** Approve / Revise / Redo is presented as a **structured menu** (AskUserQuestion) at each checkpoint — unambiguous for a non-developer.
- **D-16:** **Revise = targeted edit** of the existing draft against specific user feedback (keeps the good parts). **Redo = fresh regenerate** from scratch, ignoring the prior draft. Two distinct behaviors.
- **D-17:** Write the deliverable to the run folder **as soon as it's generated** (status: draft), update in place on revise/redo, and flip its status to **approved** in the run record on approval. Strongest disk-as-source-of-truth reading of CORE-04 — survives a context reset even mid-review.
- **D-18:** D1 uses **fixed sections**: plain-language overview → Functional requirements → Non-functional requirements → Constraints → Gaps/unknowns, with **every claim provenance-tagged** (D1-01/02/03; maps to the rubric's CompletenessAndDepth).

### Claude's Discretion
- Exact PDF long-read page threshold, "Pages read: X of Y" coverage-tracking mechanics, and scanned/image-only detection heuristic (IN-02) — left to research/planning; STATE.md flags smoke-testing this against a real 50–100pp RFP.
- The precise config-param schema and the run slug/date format.
- Internal file naming inside `runs/<slug>-<date>/` (numeric prefixes per CLAUDE.md, e.g. `01-understanding-summary.md`, `00-inputs/`, run record file).
- How the run record stores invocation params (JSON vs markdown) — must be reproducible/versionable (D-05).
</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Project scope & requirements
- `.planning/ROADMAP.md` — Phase 1 goal, success criteria, and the fixed 4-phase boundary (D1 here; D2–D6 later).
- `.planning/REQUIREMENTS.md` — CORE-01..05, GRAPH-01..04, IN-01..03, D1-01..03 (Phase 1 scope) with exact wording.
- `.planning/PROJECT.md` — locked constraints (no external LLM/API keys, minimal deps, 4-hour build) and Key Decisions table.

### Tech stack & conventions (locked)
- `.claude/CLAUDE.md` — locked stack: skill-directory layout `.claude/skills/analyze-rfp/`, `runs/<slug>-<date>/` output layout with numeric prefixes + `00-inputs/` copies + `run-log.md`, openpyxl (later phase), Mermaid conventions (later phase), and the `disable-model-invocation` / `argument-hint` / `allowed-tools` frontmatter guidance.

### Rubric (scoring target — IN-05 / GRND-05, applied in full from Phase 2)
- `funkcja_oceny.md` — the evaluation function the whole system is graded against: `Score = 0.50×Engineering + 0.30×HumanResults + 0.20×AIResults`. In Polish. Engineering (measurability, architecture, reusability, efficiency) is half the grade; §2.3 Correctness and §3.2 Grounding directly motivate D1's provenance discipline. Present in the repo now — this IS the "rubric file" the requirements reference.

### Design source doc (rich, but diverges — use with care)
- `prompts/rfp_engine_prompt.md` — a detailed alternative design. **Adopted here:** the two-layer no-LLM-in-code rule, provenance-tag discipline, halt-gate concept, grounded-not-hallucinated principle, default WBS schema (later). **Superseded by locked decisions — do NOT follow these parts:** its `src/` BM25 lexical retrieval index (we use graphify + native Read, no index), its `input/`+`output/`+`state/run.json` layout (we use `runs/<slug>-<date>/`), and its Questions-first deliverable order (roadmap makes the Understanding Summary D1, Questions D2/Phase 3). Treat divergences as ideas, not instructions.

### graphify (mandatory ingestion engine)
- `~/.claude/skills/graphify/SKILL.md` — the skill flow to drive in-session: install detection (Step 1), keyless subagent dispatch for semantic extraction (Step 3 Part B, when no Gemini key), the 0-node empty-graph hard error (Step 4), and outputs `graphify-out/graph.json` + `GRAPH_REPORT.md` with the EXTRACTED/INFERRED/AMBIGUOUS + `source_location` audit trail. Query via `graphify query`/`path`/`explain`.
</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- No code exists yet (greenfield). No `src/`, no `.claude/skills/` dir. The build starts from scratch as `.claude/skills/analyze-rfp/`.
- graphify (`graphifyy`) is the one external engine reused wholesale — invoked via its skill, not reimplemented.

### Established Patterns
- Two source docs shape the design: `funkcja_oceny.md` (scoring rubric) and `prompts/rfp_engine_prompt.md` (design proposal). Where the proposal conflicts with `.planning/*` + `.claude/CLAUDE.md`, the planning docs win (see D-04, D-06, and the canonical-refs note on the prompt doc).
- CLAUDE.md already fixes the skill layout, output-folder layout, and (for later phases) openpyxl + Mermaid conventions — Phase 1 must set them up consistent with those.

### Integration Points
- `/analyze-rfp` skill → `/graphify` skill (in-session) → `graphify-out/graph.json` inside the run folder → native Read of the PDF → D1 generation reading graph + PDF → disk write under `runs/<slug>-<date>/`.
</code_context>

<specifics>
## Specific Ideas

- The user explicitly wants runs to be **versionable**: everything used to produce a run (input PDFs, invocation params, config) is stored in the run folder so a past run can be reconstructed/compared — this reinforces disk-as-truth (CORE-04) and supports the rubric's MeasurementQuality (comparing versions).
- The input surface should not assume exactly one PDF — plan for a package of PDFs and a small config-param surface from the start (D-02).
- Provenance tagging should be genuinely granular (5-way), not a token gesture — the rubric penalizes unsourced claims and rewards traceability.
</specifics>

<deferred>
## Deferred Ideas

- **BM25 / lexical retrieval index (`src/`)** from `prompts/rfp_engine_prompt.md` — conflicts with the locked graphify + native-Read design (no separate index). Not built.
- **Questions-first deliverable order** from the prompt doc — roadmap locks Understanding Summary as D1 and Questions as D2 (Phase 3). Order stays as roadmapped.
- **`/test` + `/eval` contract-test & regression harness** — the rubric weights Engineering (MeasurementQuality) at 50%, and the prompt doc emphasizes testability-first; this measurability/benchmark tooling is not in the current 4-phase roadmap. Worth raising as a roadmap/backlog item — noted, not acted on in Phase 1.
- **Multi-agent cross-check** (architect / skeptic / DM / client-proxy / reconciler) from the prompt doc — belongs to later judgment-heavy deliverables (architecture, estimation, consistency), not the walking skeleton.

*These were surfaced during discussion; the first two are firmly superseded by locked decisions, the last two are candidates for later phases or a roadmap revisit — not scope creep into Phase 1.*
</deferred>

---

*Phase: 1-walking-skeleton*
*Context gathered: 2026-07-08*
