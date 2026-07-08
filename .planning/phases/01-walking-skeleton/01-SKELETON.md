# Walking Skeleton — RFP Analyzer

**Phase:** 1
**Generated:** 2026-07-08

## Capability Proven End-to-End

> One sentence: the smallest user-visible capability that exercises the full stack.

A pre-sales user runs `/analyze-rfp <rfp.pdf>` and receives a grounded, provenance-tagged **Understanding Summary (Deliverable 1)** through an approve/revise/redo checkpoint, with the knowledge graph, PDF-coverage report, deliverable, and run record all persisted in a self-contained `runs/<slug>-<date>/` folder — so pointing the same command at a different RFP produces a fresh run with no code changes.

> Architecture note: this project has NO database and NO web UI by hard constraint. The generic skeleton elements ("scaffold + routing", "one real DB read/write", "one real UI interaction", "dev deployment") are mapped below to this architecture's real equivalents (per RESEARCH.md "System Architecture Diagram", which already IS the thinnest end-to-end slice).

## Architectural Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Command surface ("scaffold + routing") | Claude Code skill directory `.claude/skills/analyze-rfp/SKILL.md`; frontmatter `disable-model-invocation: true`, `argument-hint`, and a WIDENED `allowed-tools: Read, Write, Bash, Task, AskUserQuestion` | Skill dir gives the `/analyze-rfp` invocation plus a natural home (`${CLAUDE_SKILL_DIR}`) for the later `write_wbs.py`; `disable-model-invocation` because this is a side-effecting multi-step workflow the user must trigger explicitly (D-01). Tool allowlist widened past CLAUDE.md's stale `Bash(python3 *)` because driving `/graphify` in-session needs `uv`/`pip`/`mkdir`/`cp`/`graphify` CLI + `Task` subagent dispatch + `AskUserQuestion` (RESEARCH Pitfall 6). |
| Input discovery & routing ("routing") | Explicit path arg(s) with `./input/` single-PDF folder-fallback; argument surface extensible to multiple PDFs and config params, not hard-wired to one PDF (D-01, D-02) | Explicit when wanted, drop-and-run when not; an RFP package can be several files that graphify natively merges. |
| Knowledge graph engine ("DB write" #1) | graphify (`graphifyy`) driven via the `/graphify` skill **in-session, keyless** (subagent semantic extraction), targeting the `00-inputs/` FOLDER | Locked D-06; the only keyless path (GRAPH-03); self-installing hard dependency (GRAPH-01/02). Folder target (never a single file) is mandatory — `detect()` uses `os.walk()` (RESEARCH Pitfall 1). |
| Datastore ("DB read/write") | Filesystem only — `runs/<slug>-<date>/` self-contained per-run folder; disk is the sole source of truth | No DB by hard constraint; CORE-04 / D-04 / D-17; the run survives a context reset and is versionable/reproducible from its folder alone (D-05). |
| PDF ingestion | Claude Code native `Read` tool, **full-document read first**, page-range fallback only on failure | No PDF-parsing dependency (IN-01); avoids the undeclared Poppler dependency the `pages=` path shells out to (RESEARCH Pitfall 5). |
| Interaction ("UI") | `AskUserQuestion` approve / revise / redo menu after the deliverable | Native structured-choice tool, non-developer-friendly (D-15); Revise = targeted edit, Redo = fresh regenerate (D-16). |
| Provenance model | 5-way vocabulary `[RFP §x]` / `[assumption]` / `[trend]` / `[insight]` / `[architect-rec]`; RFP-sourced cited as page/section + graph `source_location`; graph EXTRACTED/INFERRED/AMBIGUOUS confidence drives the tag | D-11..D-14; Phase 1 locks ONLY the vocabulary + citation format — the ledger/self-check/rubric machinery is Phase 2. |
| Directory layout | `runs/<slug>-<date>/{ 00-inputs/, graphify-out/, run-record.json, run-log.md, 01-understanding-summary.md }` + `input/` fallback; numeric filename prefixes; `00-inputs/` holds copies | CLAUDE.md output-folder convention; per-run isolation makes "next RFP" a new sibling folder with no state reset (D-03, D-04, CORE-05). |
| "Dev deployment" | Running `/analyze-rfp` end-to-end on a sample RFP produces a complete, self-contained run folder (graph + PDF-coverage + D1 + run record) | The demoable slice; there is nothing to "deploy" — the local full-stack run command IS the deployment. |
| Shipped code | **Zero Python in Phase 1** — skill markdown + trivial shell (mkdir/cp) plumbing only; never calls an LLM | CORE-06 principle already binds Phase 1; `write_wbs.py`/openpyxl is Phase 2. |

## Slug / date & run-record conventions (Claude's-discretion decisions, locked here)

- **Run slug:** kebab-case of the primary RFP filename stem — lowercased, non-alphanumeric runs collapsed to single hyphens, leading/trailing hyphens trimmed.
- **Date:** `YYYY-MM-DD` (run start, local date). Folder = `runs/<slug>-<YYYY-MM-DD>/`. On collision append `-2`, `-3`, … .
- **Run record:** `run-record.json` (machine-readable, reproducible/versionable per D-05) with at least: `command`, `invoked_at` (ISO-8601), `inputs` (list of `{original_path, copied_to}`), `config` (extensible object), `graph` (`{path, node_count, edge_count}`), `pdf` (`{total_pages, pages_read, scanned_warning}`), `deliverables` (list of `{id, file, status}` where status ∈ `draft|approved`).
- **Run log:** `run-log.md` — minimal checkpoint history now (the richer POL-01 timestamped-rationale form is v2).

## Stack Touched in Phase 1

- [x] Project scaffold → `.claude/skills/analyze-rfp/` directory + `SKILL.md` frontmatter (Plan 01)
- [x] Routing → `/analyze-rfp` invocation + input-discovery / argument routing with `input/` fallback (Plan 01)
- [x] "Database" — real read AND write → graphify builds & writes `graphify-out/graph.json` (write); D1 generation queries the graph and reads it back (`graphify query`, `source_location`, confidence) (read) (Plans 02, 03); plus run-record / deliverable disk writes
- [x] "UI" — one interactive element → `AskUserQuestion` approve/revise/redo checkpoint (Plan 03)
- [x] "Deployment" / full-stack run → `/analyze-rfp` executed end-to-end on a sample RFP yields a complete `runs/<slug>-<date>/` folder (Plan 03 end-to-end proof)

## Out of Scope (Deferred to Later Slices)

> Explicit so future phases do not re-litigate Phase 1's minimalism.

- The shared grounding **engine** — Assumptions Ledger, skeptical self-check gate, cross-deliverable consistency pass, rubric grading → **Phase 2** (GRND-01..06, IN-05, CORE-06 formalization).
- The Excel WBS writer `scripts/write_wbs.py` + `openpyxl` → **Phase 2**.
- Clarification questions (D2) + answers pause + Mermaid diagrams (D3) + Architecture Decisions list → **Phase 3**.
- WBS (D4), risk register (D5), team allocation (D6) + whole-run consistency pass → **Phase 4**.
- BM25 / lexical retrieval index, questions-first deliverable order, `/test`+`/eval` harness, multi-agent cross-check → deferred (CONTEXT.md `## Deferred Ideas`).
- `poppler-utils` is NOT a Phase 1 prerequisite — only surfaced as a one-line install if a full-document Read of an oversized RFP genuinely fails.

## Subsequent Slice Plan

Each later phase adds one vertical slice on top of this skeleton without altering its architectural decisions (skill layout, run-folder convention, graphify-in-session engine, native-Read ingestion, provenance vocabulary):

- **Phase 2:** grounding/self-check discipline reused by every deliverable + the openpyxl WBS plumbing proven in isolation.
- **Phase 3:** Deliverable 2 (prioritized clarification questions + answers pause) and Deliverable 3 (context/data-flow/deployment Mermaid diagrams + captured Architecture Decisions list).
- **Phase 4:** Deliverables 4-6 (Excel WBS, risk register, team allocation) closed by a whole-run cross-deliverable consistency pass.
