# Phase 1: Walking Skeleton - Research

**Researched:** 2026-07-08
**Domain:** Claude-Code-native orchestration: driving `/graphify` in-session (keyless) + native PDF ingestion + checkpointed deliverable generation
**Confidence:** MEDIUM-HIGH (the two highest-risk areas were verified empirically against the actual installed `graphifyy` 0.8.41 package and the actual Read tool in this session, not just documentation)

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

**Input discovery & invocation**
- **D-01:** `/analyze-rfp <path>` accepts an explicit PDF path; if no path is given, auto-discover a single PDF in a conventional `input/` folder (path-arg-with-folder-fallback).
- **D-02:** Design the input surface to anticipate **multiple input PDFs** (an RFP package can be several files — graphify natively merges multiple paths into one graph) and **additional configuration params**. The skeleton's argument handling should be extensible, not hard-wired to exactly one PDF and zero options.
- **D-03:** Reusability (CORE-05) is achieved by the per-run folder + fixed conventions, not by editing code.

**Run-folder layout & persistence**
- **D-04:** Each run lives in `runs/<slug>-<date>/` (per CLAUDE.md), self-contained.
- **D-05:** Copy the input PDF (and any client-notes) into the run folder (e.g. `00-inputs/`), **and** record the invocation params + inputs used for the run so it is reproducible and versionable.

**graphify ingestion (mandatory first step)**
- **D-06:** Drive the **`/graphify` skill in-session** (dispatching Claude general-purpose subagents for semantic extraction) rather than shelling out to the `graphifyy` CLI headless. This is the only path that performs *keyless* semantic extraction (GRAPH-03).
- **D-07:** The graph lives **inside the run folder**: `runs/<slug>-<date>/graphify-out/`. graphify writes `graphify-out/` relative to cwd by default, so the run must be executed with cwd = the run folder (or the outputs relocated into it) to keep the graph part of the versionable, isolated run.
- **D-08:** Hard-fail definition = graphify's own **0-node "Graph is empty" error** (it prints this and exits 1 at its build step). No extra sparse-graph heuristic in Phase 1 — trust graphify's signal. Any non-empty graph proceeds.
- **D-09:** On any graphify failure (not installed / install failed / extraction failed / empty graph), show a **plain-language cause + one suggested fix, then stop** — no silent fallback (GRAPH-02). Non-dev-friendly but still a hard stop.
- **D-10:** If a client-notes file is present it is fed into the same graphify corpus (graphify treats it as a doc), so deliverables reason over one merged graph (IN-03).

**D1 provenance tagging (vocabulary + citation only; Phase 2 builds the machinery)**
- **D-11:** Adopt the **full 5-way provenance vocabulary**: `[RFP §x]` (RFP-sourced), `[assumption]`, `[trend]`, `[insight]` (client-notes/domain), `[architect-rec]`. In D1 mostly `[RFP §x]` / `[assumption]` / `[insight]` will appear.
- **D-12:** RFP-sourced claims are cited as **page/section + graph `source_location`** when available (e.g. `[RFP p.12 §3.2]`).
- **D-13:** The graph's **EXTRACTED / INFERRED / AMBIGUOUS** confidence **drives** the tag: EXTRACTED → RFP-sourced; INFERRED / AMBIGUOUS → `[assumption]` or flagged uncertain.
- **D-14:** Phase 1 locks **only the vocabulary + citation format** (minimal, forward-compatible). Assumptions Ledger/self-check/rubric grading are Phase 2.

**Checkpoint UX & D1 structure**
- **D-15:** Approve / Revise / Redo is presented as a **structured menu** (AskUserQuestion) at each checkpoint.
- **D-16:** **Revise = targeted edit** of the existing draft against specific feedback. **Redo = fresh regenerate** from scratch.
- **D-17:** Write the deliverable to the run folder **as soon as it's generated** (status: draft), update in place on revise/redo, flip to **approved** on approval.
- **D-18:** D1 uses **fixed sections**: plain-language overview → Functional → Non-functional → Constraints → Gaps/unknowns, every claim provenance-tagged.

### Claude's Discretion
- Exact PDF long-read page threshold, "Pages read: X of Y" coverage-tracking mechanics, and scanned/image-only detection heuristic (IN-02) — left to research/planning; STATE.md flags smoke-testing this against a real 50–100pp RFP.
- The precise config-param schema and the run slug/date format.
- Internal file naming inside `runs/<slug>-<date>/` (numeric prefixes per CLAUDE.md, e.g. `01-understanding-summary.md`, `00-inputs/`, run record file).
- How the run record stores invocation params (JSON vs markdown) — must be reproducible/versionable (D-05).

### Deferred Ideas (OUT OF SCOPE)
- **BM25 / lexical retrieval index (`src/`)** from `prompts/rfp_engine_prompt.md` — conflicts with the locked graphify + native-Read design. Not built.
- **Questions-first deliverable order** — roadmap locks Understanding Summary as D1, Questions as D2 (Phase 3).
- **`/test` + `/eval` contract-test & regression harness** — not in the current 4-phase roadmap; candidate backlog item.
- **Multi-agent cross-check** (architect/skeptic/DM/client-proxy/reconciler) — belongs to later judgment-heavy deliverables, not the walking skeleton.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| CORE-01 | Single slash command `/analyze-rfp` pointed at an RFP PDF | Skill authoring section: skill-directory layout, `argument-hint`, frontmatter |
| CORE-02 | Almost no setup; deps limited to graphify (self-installing) | Environment Availability audit; Common Pitfall on graphify's own install-failure gap |
| CORE-03 | Pause after each deliverable for approve/revise/redo | AskUserQuestion verified (1-4 questions, 2-4 options); Checkpoint pattern in Architecture Patterns |
| CORE-04 | Each approved deliverable written to disk immediately | Recommended Project Structure + Pattern: Disk-as-Source-of-Truth |
| CORE-05 | Reusable for next RFP with no code rewrite | Run-folder layout pattern; D-02 handled naturally by graphify's directory-scan `detect()` |
| GRAPH-01 | graphify runs as mandatory first step, builds `graph.json`+`GRAPH_REPORT.md` | Full graphify pipeline trace (Steps 0-9) verified against installed source |
| GRAPH-02 | graphify hard dependency; stop on unavailable/failed/empty graph | Pitfall: graphify's own SKILL.md does NOT hard-stop on install failure — analyze-rfp must add explicit check |
| GRAPH-03 | graphify runs keyless via in-session subagents | Verified: `GEMINI_API_KEY`/`GOOGLE_API_KEY` absence triggers subagent dispatch (Part B) |
| GRAPH-04 | Deliverables reason over the graph via query/path/explain, source_location, confidence | graph.json schema documented; query/path/explain flow documented from `references/query.md` |
| IN-01 | Read RFP PDF via native Read tool, no PDF-parsing dependency | Verified empirically: Read tool's actual PDF page-count behavior, text+image dual extraction |
| IN-02 | Detect page count, page-range for long RFPs, "Pages read: X of Y", scanned-PDF warning | Empirically tested: full-doc read behavior, `pdftoppm`/poppler dependency for `pages` param, scanned-PDF text-layer-absence signal |
| IN-03 | Client-notes file factored into reasoning | Verified: co-locating in the graphify input folder is sufficient — `detect()` walks the whole directory |
| D1-01 | Plain-language summary of what client wants | D1 fixed-section structure (D-18) |
| D1-02 | Functional/non-functional/constraints split, tagged | Provenance-tag mapping (EXTRACTED/INFERRED/AMBIGUOUS → tag) |
| D1-03 | Explicit "Gaps/unknowns" section | D1 fixed-section structure (D-18) |
</phase_requirements>

## Project Constraints (from CLAUDE.md)

- **Skill format**: `.claude/skills/analyze-rfp/SKILL.md` (directory, not legacy single-file command), so `write_wbs.py` (Phase 2) has a natural home via `${CLAUDE_SKILL_DIR}`. Phase 1 should establish this directory now even though it writes no Python yet.
- **`disable-model-invocation: true`** in frontmatter — this is a side-effecting, multi-step, checkpointed workflow; the user must type `/analyze-rfp` explicitly.
- **`argument-hint`** should surface the RFP PDF path plus the optional client-notes / sample-WBS inputs.
- **`allowed-tools`** frontmatter: CLAUDE.md's original tech-stack research proposed `Read, Write, Bash(python3 *)`. **This is now insufficient** — driving `/graphify` in-session (D-06) requires much broader Bash access (`uv`, `pip`, arbitrary `python3 -c` graphify internals, `mkdir`, `cp`, `graphify` CLI subcommands, `cd`). The planner must widen this to at minimum `Read, Write, Bash` (unrestricted) or an explicit allowlist covering `uv`, `pip3`, `python3`, `graphify`, `mkdir`, `cp`, `cd`, `mv`. Flagging this as a correction to CLAUDE.md's existing (pre-graphify-decision) guidance.
- **Output-folder layout**: `runs/<slug>-<date>/`, numeric filename prefixes (`01-`, `02-`, …), `00-inputs/` holds **copies** not paths, `run-log.md` for checkpoint history. Phase 1 must establish this layout even though `run-log.md`'s richer form (POL-01: timestamps + revision rationale) is v2 — a minimal run-log now, enhanced later.
- **No shipped code calls an LLM** (CORE-06, formally Phase 2, but the principle already binds Phase 1): the only "code" Phase 1 writes is skill markdown + trivial file-copy/folder-creation logic (no Python script needed yet — Phase 2 introduces `write_wbs.py`).
- **No PDF-parsing library dependency** (pypdf/pdfplumber/PyMuPDF) in the RFP Analyzer's own code — native Read tool only. (Note: graphify itself optionally uses `pypdf` internally for its own corpus word-count — this is graphify's business, not the project's; see Common Pitfalls for why this still matters operationally.)
- **No pandas, no heavy frameworks, no DB/vector store.**
- **Mermaid, openpyxl** guidance is Phase 3/4 scope — not relevant here but keep the file/folder conventions consistent so those phases inherit them cleanly.

## Summary

Phase 1's two hardest problems both have concrete, empirically-verified answers rather than requiring guesswork.

**graphify.** Driving `/graphify` in-session for keyless extraction works exactly as CONTEXT.md assumed: with no `GEMINI_API_KEY`/`GOOGLE_API_KEY` set, graphify's Step 3 Part B falls straight through to Claude subagent dispatch — confirmed by reading the actual `graphify` v0.8.41 SKILL.md and its `extraction-spec.md`. But three concrete implementation risks were found by directly inspecting the installed package and testing it: (1) `graphify`'s file-detection (`detect()`) walks a **directory** via `os.walk()` — pointing it at a single PDF **file** path returns zero files and triggers a *different*, earlier stop ("No supported files found") that is NOT the same as D-08's 0-node hard-fail signal; the fix is to always point `/graphify` at the run's `00-inputs/` **folder**, which also solves D-02 (multiple PDFs) and D-10 (client notes) for free, since `detect()` recursively picks up every supported file in that folder. (2) `graphify-out/` is written relative to the process's current working directory with no override flag — satisfying D-07 requires the orchestrating skill to control cwd for every bash invocation it makes during the graphify flow, and this session's own Bash tool does **not** persist cwd between calls (verified empirically), so the safe, portable pattern is to prefix `cd "$ABS_RUN_DIR" && ` on every single graphify-related bash command rather than relying on a one-time `cd`. (3) graphify's own SKILL.md has an implicit gap: it does not itself hard-stop when installation fails (Step 1 tries `uv`/`pip`, but never verifies success before writing `.graphify_python`) — GRAPH-02/D-09's "stop with a clear error" must be added by analyze-rfp as an explicit post-install check, it is not inherited for free from graphify's own instructions.

**Native PDF Read tool.** Empirical testing (creating and reading real multi-page PDFs in this exact session) found the actual behavior diverges from the Read tool's own documented "10-page/20-page" contract in an important way: a 15-page and a 25-page dense PDF both read **completely and successfully in one call with no `pages` parameter**, contradicting the tool description's "will fail" claim for >10 pages. This must still be treated as MEDIUM confidence and smoke-tested against a real 50-100pp RFP (STATE.md's flagged blocker), because the documented ceiling may simply not have been reached by the small test files used here. Separately, and more importantly: reading a PDF **with** an explicit `pages` parameter shells out to `pdftoppm` (part of `poppler-utils`), which is **not installed by default** and is not a dependency this project currently accounts for — if a real RFP is too large for a single full-document read, the chunked-page-range fallback will hard-fail with `pdftoppm is not installed` unless the user's machine happens to have Poppler. This is a genuine gap in the "almost no setup" premise that the planner must address (recommend: try full-document read first always; only require Poppler as a documented one-line install if that fails). Scanned/image-only PDF detection has a clean, dependency-free signal: a text-layer page's Read output includes an extracted text string *before* the rendered image; an image-only (scanned) page's output has **no accompanying text at all** — this was directly confirmed by generating and reading a synthetic image-only PDF.

**Primary recommendation:** Point `/graphify` at `runs/<slug>-<date>/00-inputs/` (a folder, never a single file), prefix every graphify-driving bash command with `cd "$ABS_RUN_DIR" && `, add an explicit post-install verification step that graphify's own skill lacks, and for PDF reading always attempt one full-document `Read` call before ever branching into page-ranged chunking (which has an undeclared Poppler dependency).

## Architectural Responsibility Map

This project has no browser/server/API tiers in the conventional sense — it is a single Claude Code session driving tools and writing files. The tiers below are the actual boundaries in this architecture.

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Command surface (`/analyze-rfp <path>`) | Claude Code Session (Skill) | — | Skill frontmatter + body defines invocation, argument parsing is prose-driven not code |
| Knowledge graph build (GRAPH-01..04) | graphify Engine (in-session, via `/graphify` skill) | Claude Subagents (Task tool) | graphify owns detection/build/cluster/report; subagents perform the actual semantic extraction reads |
| Semantic extraction (no Gemini key) | Claude Subagents (`general-purpose`, dispatched by graphify Step 3B) | — | This IS the "keyless" LLM path — the host session itself is the extractor |
| PDF full-text ingestion (IN-01/02) | Claude Code Session (native Read tool) | — | Never delegated to a Python PDF library in project code |
| Client-notes ingestion (IN-03) | Filesystem (co-located with PDF in `00-inputs/`) | graphify Engine | No special-casing needed — graphify's directory walk already picks it up |
| Deliverable generation & provenance tagging (D1) | Claude Code Session (reasoning over graph.json + Read output) | graphify (via `query`/`path`/`explain`) | Graph is queried, never re-read as raw JSON except for confidence/source_location extraction |
| Checkpoint UX (approve/revise/redo) | Claude Code Session (AskUserQuestion tool) | — | Built-in structured-choice tool, not a custom prompt parser |
| Persistence (CORE-04, D-17) | Filesystem (`runs/<slug>-<date>/`) | — | Disk is the sole source of truth; no DB, no in-memory-only state |

## Standard Stack

### Core

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| `graphifyy` | 0.8.41 (installed and tested in this session via `uv tool`) [VERIFIED: local install inspection] | Knowledge-graph build/query engine driving `/graphify` | Already a locked project decision (PROJECT.md, CONTEXT.md D-06); this is the current version actually running on the dev machine — pin expectations to it, re-verify on a fresh target machine since `uv tool install --upgrade` will pull whatever is latest at install time |
| Claude Code native `Read` tool | Current CLI release | PDF ingestion (IN-01) | No PDF-parsing dependency; per-page text+image dual extraction confirmed live in this session [VERIFIED: direct tool test] |
| Claude Code `AskUserQuestion` tool | Current CLI release | Structured approve/revise/redo menu (D-15) | Supports 1-4 questions, 2-4 options each [CITED: code.claude.com/docs/en/agent-sdk/user-input, cross-checked against 3 independent sources] — Approve/Revise/Redo (3 options) fits directly |

### Supporting

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| `uv` (or `pip3`) | whatever is on the target machine | graphify's own self-install mechanism | Already how graphify installs itself per its SKILL.md Step 1 — analyze-rfp should not duplicate this logic, only add a verification step after it |
| `poppler-utils` (`pdftoppm`) | any recent | **Only** needed if the Read tool's page-ranged (`pages=`) mode is invoked | NOT installed by default on this dev machine; verified this is what breaks page-ranged reads. Document as an optional, only-if-needed install — do not make it a hard Phase 1 prerequisite |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Pointing `/graphify` at a folder (`00-inputs/`) | Passing the raw PDF file path directly to `/graphify` | **Do not do this** — verified empirically that `detect()` returns 0 files for a single-file path (it uses `os.walk()`, which yields nothing for a non-directory root), triggering the WRONG stop message ("No supported files found") instead of D-08's intended empty-graph signal |
| `cd "$RUN_DIR" && <cmd>` prefix on every graphify bash call | A single `cd` at the start of the flow, relying on session cwd persistence | Defensive prefixing costs nothing and is correct regardless of whether the runtime persists cwd between Bash tool calls (this varies by execution context — verified NOT persisted in this research session) |
| Full-document Read first, chunk only on failure | Always pre-emptively chunking into ≤20-page ranges | Chunking-first assumes Poppler is installed (it silently is not, on this machine) and burns more tool calls than necessary for RFPs that fit in one Read |

**Installation:**
```bash
# graphify installs itself via its own SKILL.md Step 1 (uv tool install / pip install graphifyy)
# analyze-rfp adds ONE extra step before invoking /graphify, to fix corpus-size accuracy for PDFs:
uv tool install --upgrade 'graphifyy[pdf]' -q 2>/dev/null || python3 -m pip install 'graphifyy[pdf]' -q
```

**Version verification:** `graphifyy` 0.8.41 was directly inspected on the dev machine (`uv tool list`, package `dist-info/METADATA`) — this is a live install, not a version guessed from training data. On a fresh target machine, `/graphify`'s own Step 1 will pull whatever is current at install time; there is no version pin in this project's design (graphify is meant to self-update). No separate `pip index versions` check is needed since it is not a project-declared dependency (not in any `requirements.txt`/`pyproject.toml` this project owns).

## Package Legitimacy Audit

> Required because Phase 1's mandatory first step (GRAPH-01) causes `graphifyy` to be installed on the target machine if not already present.

| Package | Registry | Age | Downloads | Source Repo | Verdict | Disposition |
|---------|----------|-----|-----------|--------------|---------|-------------|
| `graphifyy` | PyPI | Seam reports "too-new" based on **latest-release publish timestamp** (2026-07-08), not first-publish date — this package ships very frequently (misleading signal) | Not available via seam (null) | `github.com/safishamsi/graphify` [CITED: seam signal `repoUrl`] | `SUS` (automated) → **Approved** (manual override, see note) | Approved — already a locked project dependency (PROJECT.md/CONTEXT.md D-06), and independently verified in this session by installing it, running its `detect()`/`extract_pdf_text()` code, inspecting `dist-info/METADATA`, and reading its full `SKILL.md` + all `references/*.md`. This is direct source-level verification, stronger than a registry-existence check. |
| `openpyxl` | PyPI | 2024-06-28 release date [CITED: already verified against PyPI JSON API in `.claude/CLAUDE.md`'s own research] | Not available via seam (null) | `foss.heptapod.net/openpyxl/openpyxl` | `SUS` (automated, "unknown-downloads" only) → **Approved** | Not installed in Phase 1 (Phase 2 concern) — already thoroughly vetted in CLAUDE.md's existing tech-stack research; re-flagging here only because the automated seam has no download-count telemetry configured, not because of any genuine legitimacy concern. |

**Packages removed due to [SLOP] verdict:** none.
**Packages flagged as suspicious [SUS]:** `graphifyy`, `openpyxl` — both flagged solely due to the legitimacy-check seam lacking download-count telemetry (`weeklyDownloads: null`) in this environment, not due to any actual red flag (no missing repo, no zero-day publish, no deprecated flag, no suspicious postinstall script — verified `postinstall: null` for both). The planner should still insert a lightweight `checkpoint:human-verify` before the first `/graphify` invocation on a genuinely fresh machine (not this dev machine) purely as due diligence, since GRAPH-01 is a mandatory hard dependency and the automated check could not fully clear it — but should not block on it, given the direct source-level verification already performed here.

## Architecture Patterns

### System Architecture Diagram

```
User
  │  /analyze-rfp <rfp.pdf> [client-notes] [config]
  ▼
┌─────────────────────────────────────────────────────────────┐
│  analyze-rfp Skill (Claude Code session)                     │
│                                                                │
│  1. Resolve inputs                                            │
│     ├─ explicit path arg, OR                                  │
│     └─ auto-discover single PDF in ./input/                   │
│                                                                │
│  2. Create run folder: runs/<slug>-<date>/                    │
│     └─ copy PDF(s) + client-notes → 00-inputs/                │
│     └─ write run-record.json (invocation params)              │
│                                                                │
│  3. Drive /graphify in-session, cwd = run folder for EVERY     │
│     graphify-related bash call:                                │
│         cd "$RUN_DIR" && <graphify pipeline step>              │
│     Target: runs/<slug>-<date>/00-inputs/  (a FOLDER, never    │
│     a single PDF file path)                                    │
│         │                                                       │
│         ├─► graphify Step 1: install check (uv/pip)             │
│         │     └─ analyze-rfp adds: explicit re-check            │
│         │        "import graphify" succeeded? NO → STOP          │
│         │        (D-09: plain-language cause + fix)              │
│         ├─► graphify Step 2: detect() walks 00-inputs/           │
│         │     └─ 0 files? → STOP ("No supported files")          │
│         ├─► graphify Step 3: AST (code, n/a here) +               │
│         │     semantic extraction via Claude subagents            │
│         │     (Task tool, general-purpose) — THIS is the           │
│         │     keyless path (no GEMINI_API_KEY/GOOGLE_API_KEY)      │
│         │     >50% chunks failed? → STOP (extraction failed)       │
│         ├─► graphify Step 4: build graph, cluster                  │
│         │     0 nodes? → STOP ("Graph is empty", exit 1) [D-08]    │
│         └─► graphify Step 9: writes                                │
│               runs/<slug>-<date>/graphify-out/graph.json           │
│               runs/<slug>-<date>/graphify-out/GRAPH_REPORT.md      │
│                                                                     │
│  4. Read RFP PDF via native Read tool                              │
│     ├─ attempt full-document Read (no pages= param) FIRST          │
│     ├─ succeeded? → X = Y = count of <document_content> blocks     │
│     ├─ failed (too large)? → chunk via pages="N-M" (≤20/call)      │
│     │     ⚠ requires poppler/pdftoppm — verify or warn             │
│     ├─ per-page: text string present before image? → has text layer│
│     │     absent on most/all pages? → WARN scanned/image-only      │
│     └─ report "Pages read: X of Y"                                 │
│                                                                     │
│  5. Generate D1 (Understanding Summary)                            │
│     ├─ query graph via `graphify query "<question>"` for            │
│     │   structure/entities, cite source_location                    │
│     ├─ cross-reference against full PDF text from step 4            │
│     ├─ tag every claim: EXTRACTED→[RFP §x], INFERRED/AMBIGUOUS→     │
│     │   [assumption]; client-notes-derived → [insight]              │
│     └─ write runs/<slug>-<date>/01-understanding-summary.md          │
│         (status: draft) IMMEDIATELY [D-17]                           │
│                                                                       │
│  6. Checkpoint: AskUserQuestion(Approve/Revise/Redo)                  │
│     ├─ Approve → flip status: approved in run-record.json            │
│     ├─ Revise → targeted edit against feedback, update in place      │
│     └─ Redo → fresh regenerate from graph+PDF, overwrite              │
└─────────────────────────────────────────────────────────────┘
  │
  ▼
runs/<slug>-<date>/  (disk = source of truth, survives context reset)
  ├─ 00-inputs/                  (copies: rfp.pdf, client-notes.md)
  ├─ graphify-out/graph.json     (nodes/edges/hyperedges + confidence)
  ├─ graphify-out/GRAPH_REPORT.md
  ├─ run-record.json             (invocation params, timestamps, status)
  ├─ run-log.md                  (minimal checkpoint history)
  └─ 01-understanding-summary.md (D1, tagged, status: draft|approved)
```

### Recommended Project Structure

```
.claude/
└── skills/
    └── analyze-rfp/
        └── SKILL.md              # orchestrator skill (frontmatter: disable-model-invocation, argument-hint, allowed-tools)
runs/
└── <slug>-<date>/                # e.g. acme-corp-rfp-2026-07-08/
    ├── 00-inputs/                # COPIES: rfp.pdf, client-notes.md (if present)
    ├── graphify-out/             # produced by /graphify, cwd-pinned into this folder
    │   ├── graph.json
    │   └── GRAPH_REPORT.md
    ├── run-record.json           # invocation params, input file list, timestamps, per-deliverable status
    ├── run-log.md                # minimal checkpoint history (richer POL-01 form is v2)
    └── 01-understanding-summary.md
input/                            # optional convention for D-01's folder-fallback discovery
```

### Pattern 1: Directory-Scoped graphify Invocation

**What:** Never point `/graphify` at a single PDF path. Always point it at the run's `00-inputs/` folder.
**When to use:** Every invocation of the graphify pipeline in this project (GRAPH-01, D-02, D-10).
**Example:**
```bash
# WRONG — detect() uses os.walk(root); a file root yields 0 files, silently
# triggering the wrong stop ("No supported files found"), not the intended
# 0-node empty-graph hard-fail (D-08).
/graphify runs/acme-2026-07-08/00-inputs/rfp.pdf

# RIGHT — folder root; detect() recursively picks up the RFP PDF AND any
# co-located client-notes file automatically (D-10 solved for free).
/graphify runs/acme-2026-07-08/00-inputs/
```
Verified directly in this session:
```python
# Source: graphifyy 0.8.41, graphify/detect.py, tested live
detect(Path('00-inputs'))            # → total_files: 1, total_words: 16 (works)
detect(Path('00-inputs/fake-rfp.txt'))  # → total_files: 0, total_words: 0 (BROKEN)
```

### Pattern 2: cwd-Pinning for Every graphify Bash Call

**What:** graphify writes `graphify-out/` relative to the process's current working directory (confirmed: `mkdir -p graphify-out`, all subsequent paths are relative). There is no `--out-dir` flag.
**When to use:** Every bash block issued while driving the graphify pipeline (Steps 0-9), including the `.graphify_python` interpreter-detection step.
**Example:**
```bash
# Prefix EVERY graphify-related bash command, not just the first one.
# This Bash tool's cwd does NOT reliably persist between separate tool calls
# (verified empirically in this research session: a `cd` in one call did not
# carry over to the next `pwd` call). Defensive prefixing is correct regardless
# of whether the actual /analyze-rfp execution context happens to persist cwd.
RUN_DIR="/abs/path/to/runs/acme-2026-07-08"
cd "$RUN_DIR" && mkdir -p graphify-out && ...   # Step 1
cd "$RUN_DIR" && "$(cat graphify-out/.graphify_python)" -c "..."   # Step 2, etc.
```

### Pattern 3: Explicit Post-Install Verification (fills a gap graphify's own skill leaves open)

**What:** graphify's SKILL.md Step 1 attempts install via `uv`/`pip` but never itself verifies success before proceeding — the instruction "If the import succeeds, print nothing and move straight to Step 2" implies a check but does not script one.
**When to use:** Immediately after running graphify's Step 1 install block, before proceeding to Step 2.
**Example:**
```bash
cd "$RUN_DIR" && "$(cat graphify-out/.graphify_python)" -c "import graphify" 2>&1
# non-zero exit / ModuleNotFoundError → this IS the "not installed / install
# failed" hard-fail signal for D-09. Show: "graphify could not be installed —
# check that Python 3 and either `uv` or `pip` are available and you have
# network access, then try again." Then STOP. Do not proceed to Step 2.
```

### Pattern 4: Full-Read-First PDF Ingestion

**What:** Attempt one Read call with no `pages` parameter before ever branching into page-ranged chunking.
**When to use:** Every RFP PDF ingestion (IN-01/IN-02).
**Example:**
```
Read(file_path="runs/acme-2026-07-08/00-inputs/rfp.pdf")
# Verified in this session: a 15-page and a 25-page dense PDF both returned
# ALL pages successfully in a single call with no pages= param, contradicting
# the Read tool's own documented "more than 10 pages will fail" claim.
# → Y = count of <document_content page="N"> blocks returned; X = Y (100% coverage)
```
Only if this fails (e.g. an explicit "too large, specify pages" error) fall back to:
```
Read(file_path="...", pages="1-20")
# ⚠ This code path shells out to `pdftoppm` (poppler-utils) internally.
# Verified: NOT installed by default on this dev machine — fails with
# "pdftoppm is not installed. Install poppler-utils..."
# If this error appears, this is a genuine environment gap (Environment
# Availability section) — surface it plainly, do not silently retry.
```

### Pattern 5: Text-Layer-Absence as the Scanned-PDF Signal

**What:** A text-based PDF page's Read output contains an extracted text string immediately before the rendered page image. A scanned/image-only page's output contains **only** the image, no leading text.
**When to use:** IN-02's scanned/image-only warning.
**Example (verified in this session):**
```
# Text-layer page — Read output shape:
<document_content page="1">PAGE 1 CONTENT. ... [extracted text] ...
  [rendered image]
</document_content>

# Image-only (scanned) page — Read output shape:
<document_content page="1">
  [rendered image ONLY — no leading text]
</document_content>
```
Heuristic: if a large majority (or all) of sampled pages show the image-only shape, warn: "This PDF appears to be scanned/image-only — extracted quotes may be incomplete; treat citations with reduced confidence." No PDF library needed — this is Claude's own judgment of its own Read tool output, satisfying IN-01's "no PDF-parsing dependency" constraint.

### Anti-Patterns to Avoid

- **Passing a single PDF file path to `/graphify`:** Silently returns 0 files, triggers the wrong stop message. Always pass a folder.
- **Calling graphify's bundled `pypdf` directly to get a PDF page count:** Even though graphify's venv can have `pypdf` installed as an optional extra, reaching into it from analyze-rfp's own logic to parse the PDF would violate the spirit of IN-01 (no PDF-parsing dependency) even though it's technically "reuse" of graphify's install. Use the native Read tool exclusively for page-count/page-content questions.
- **Relying on a single `cd` at the top of the flow and assuming it persists:** Verified NOT persisted in this research session's Bash tool. Prefix every graphify-driving bash call.
- **Assuming graphify's own SKILL.md hard-stops on install failure:** It does not script this — analyze-rfp must add its own explicit check (Pattern 3).
- **Pre-emptively chunking every PDF into page ranges "to be safe":** Burns tool calls and silently depends on Poppler being installed (it usually is not). Try the full read first.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Knowledge graph over the RFP | A custom entity/relationship extractor, or a BM25/lexical index (`prompts/rfp_engine_prompt.md`'s superseded proposal) | `/graphify` (already locked, D-06) | graphify already has AST + semantic extraction, community detection, confidence tagging, and a query/path/explain CLI — reimplementing any slice of this is pure waste for a 4-hour build |
| PDF text extraction | Any Python PDF-parsing library (pypdf/pdfplumber/PyMuPDF) in project code | Native Read tool | IN-01 explicitly forbids this; the Read tool already does per-page text+image extraction natively, verified in this session |
| Approve/Revise/Redo menu | A custom text-parsing "type 1/2/3" prompt loop | `AskUserQuestion` tool | Native structured-choice tool, 2-4 options per question — exactly fits 3-way Approve/Revise/Redo, no parsing/validation code needed |
| Total PDF page count discovery | Shelling out to `pdfinfo`/`pypdf` for a page count | Attempt a full Read first; count returned `<document_content page="N">` blocks | Avoids adding any PDF-library dependency; works directly from tool output already being consumed |

**Key insight:** Every "hard" problem in this phase already has a first-class Claude Code tool or the already-locked graphify engine solving it — the actual engineering risk in Phase 1 is not solution-selection, it's **plumbing correctness** (folder vs. file paths, cwd handling, install-failure detection) that isn't visible unless you actually run the tools, which is why this research empirically tested rather than only read documentation.

## Common Pitfalls

### Pitfall 1: Pointing graphify at a file instead of a folder
**What goes wrong:** `/graphify runs/x/00-inputs/rfp.pdf` reports "No supported files found in [path]" and stops — this looks superficially like GRAPH-02's intended hard-fail but is actually a totally different, preventable failure mode.
**Why it happens:** graphify's `detect()` calls `os.walk(root)`, which yields nothing when `root` is a file, not a directory. Verified directly: `detect(Path('file.txt'))` → `total_files: 0`.
**How to avoid:** Always invoke `/graphify` against the run's `00-inputs/` folder, never a specific file inside it.
**Warning signs:** "No supported files found" appearing even though the RFP PDF clearly exists on disk.

### Pitfall 2: graphify-out/ landing outside the run folder
**What goes wrong:** The knowledge graph ends up at the project root's `graphify-out/` instead of `runs/<slug>-<date>/graphify-out/`, breaking D-07's self-containment and versionability requirement, and causing a query step later in the same run to silently see the WRONG (or no) graph if cwd drifted between steps.
**Why it happens:** graphify has no `--out-dir` flag; it always writes relative to cwd, and this session's Bash tool does not guarantee cwd persists between separate tool invocations.
**How to avoid:** Prefix `cd "$ABS_RUN_DIR" && ` on every single bash command in the graphify-driving flow (Pattern 2). Verify at the end of the run that `runs/<slug>-<date>/graphify-out/graph.json` exists and the project root has no stray `graphify-out/`.
**Warning signs:** A `graphify-out/` directory appearing at the project root after running `/analyze-rfp`.

### Pitfall 3: graphify install failure not actually stopping the run
**What goes wrong:** If `uv`/`pip` install fails (no network, no `uv`/`pip` present, permission error), graphify's own SKILL.md Step 1 does not explicitly check success before moving on — later steps may then fail with confusing, deep errors (e.g. `ModuleNotFoundError` mid-pipeline) instead of GRAPH-02/D-09's intended clean, early, plain-language stop.
**Why it happens:** The install block's final action (writing `.graphify_python`) does not gate on whether `import graphify` actually succeeded after the install attempts.
**How to avoid:** Add an explicit, separate check immediately after graphify's Step 1 (Pattern 3) — if `import graphify` still fails, stop with a plain-language message before ever reaching Step 2.
**Warning signs:** A raw Python traceback appearing mid-pipeline instead of a clean early stop.

### Pitfall 4: PDF corpus size silently misreported (pypdf missing from graphify's install)
**What goes wrong:** graphify's own corpus word-count for PDFs (`extract_pdf_text` in `detect.py`) uses `pypdf`, which is an **optional extra** (`graphifyy[pdf]`) — NOT installed by graphify's own default install command (`uv tool install --upgrade graphifyy -q`, no extras). Verified directly: `pypdf` was absent from the installed venv's site-packages. Word-count extraction silently returns `""` (caught by a broad `except Exception`), so a real 50-100 page RFP could show as "Corpus: 1 files · ~0 words" in graphify's own pre-flight summary.
**Why it happens:** graphify treats `pypdf` as opt-in via extras; its default auto-install path does not request it.
**How to avoid:** Before invoking `/graphify`, run `uv tool install --upgrade 'graphifyy[pdf]' -q` (or the pip equivalent) once. This does not affect extraction quality (semantic extraction of PDFs happens via Claude subagents' own Read tool access, independent of `pypdf`) — it only fixes the cosmetic corpus-size summary.
**Warning signs:** graphify's printed "Corpus: N files · ~W words" summary showing a near-zero word count for a corpus that clearly includes a substantial PDF.

### Pitfall 5: Assuming page-ranged Read always works
**What goes wrong:** Calling `Read(file_path=..., pages="21-40")` on a machine without Poppler installed fails immediately with `pdftoppm is not installed. Install poppler-utils...` — verified directly in this session. If the design assumes chunked page-range reading is always available (a reasonable assumption from the tool's own documented contract), a real long RFP could become unreadable on a machine that otherwise satisfies every other stated dependency.
**Why it happens:** The `pages=` parameter internally shells out to `pdftoppm` to render specific pages; the full-document (no `pages`) path does not need this.
**How to avoid:** Always attempt a full-document Read first (Pattern 4). Only fall back to `pages=` if the full read genuinely fails, and if that fallback then fails with the Poppler error, surface this plainly as a one-time setup step (`brew install poppler` / `apt-get install poppler-utils`) rather than silently truncating coverage or fabricating page content.
**Warning signs:** `pdftoppm is not installed` error text; coverage reporting "Pages read: X of Y" with X far short of Y and no explanation shown to the user.

### Pitfall 6: `allowed-tools` frontmatter too narrow for what this phase actually needs
**What goes wrong:** CLAUDE.md's existing tech-stack research (written before the graphify decision was locked in) proposed `allowed-tools: Read, Write, Bash(python3 *)` for the analyze-rfp skill. Driving `/graphify` in-session requires `uv`, `pip3`, `mkdir`, `cp`, `cd`, and the `graphify` CLI subcommands (`query`, `path`, `explain`) — none of which match `Bash(python3 *)`.
**Why it happens:** The tool-surface estimate predates D-06 (drive graphify in-session).
**How to avoid:** Widen `allowed-tools` to at minimum unrestricted `Bash`, or an explicit allowlist covering every command graphify's own SKILL.md issues.
**Warning signs:** Repeated tool-permission prompts interrupting the flow mid-pipeline, defeating the "no setup, no interruption" goal for a non-developer user.

## Code Examples

### Verify graphify import succeeded after Step 1 (fills the gap in Pattern 3)
```bash
# Source: derived from graphifyy 0.8.41 SKILL.md Step 1 + direct testing in this session
RUN_DIR="/abs/path/to/runs/acme-2026-07-08"
cd "$RUN_DIR" && "$(cat graphify-out/.graphify_python 2>/dev/null || echo python3)" -c "import graphify" 2>&1
# exit code non-zero → STOP with plain-language message (D-09), do not proceed
```

### Discover total PDF pages without a PDF library
```
# Attempt 1: full-document read (works for RFPs up to at least ~25 dense pages,
# per direct testing in this session; verify against the actual real RFP early)
Read(file_path="runs/acme-2026-07-08/00-inputs/rfp.pdf")
# Count the number of <document_content page="N"> blocks in the tool result.
# That count IS the total page count Y, and since it's a full read, X = Y.
```

### Detect a scanned/image-only PDF
```
# For each <document_content page="N"> block in the Read result:
#   - Does meaningful extracted text appear BEFORE the image content?
#     → has a text layer (normal case)
#   - Is there ONLY an image, no leading text at all?
#     → no text layer on this page (verified: this is exactly the shape
#       produced by reading a synthetic image-only PDF in this session)
# If most/all pages show the second shape: warn the user the PDF appears
# scanned/image-only.
```

### Query the graph for D1 generation (GRAPH-04)
```bash
# Source: graphify SKILL.md "For /graphify query" + references/query.md
cd "$RUN_DIR" && graphify query "functional requirements scope integrations"
# Cite source_location when quoting a specific fact; if the graph lacks
# information, say so explicitly rather than inventing content (GRND-06,
# forward-compatible with Phase 2's grounding discipline).
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|---------------|--------|
| PDF text-only extraction (ignore visual layout) | Claude's native PDF handling converts each page to BOTH an image and extracted text, analyzed together | Current for all active Claude models [CITED: platform.claude.com/docs/en/build-with-claude/pdf-support] | Tables, charts, and visual RFP structure are available to Claude even without a text-extraction library — reinforces that native Read is sufficient without any PDF-parsing dependency |
| Legacy single-file `.claude/commands/*.md` slash commands | Skill-directory format (`.claude/skills/<name>/SKILL.md`) | Documented in current Claude Code docs [CITED: code.claude.com/docs/en/skills, already verified in CLAUDE.md] | Already the locked format for this project; no action needed beyond following it |

**Deprecated/outdated:** None specific to this phase's scope — the domain (Claude Code skills, graphify, native PDF read) is all current tooling with no legacy alternative in play.

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | The Read tool's documented "PDFs >10 pages will fail without `pages=`" threshold does not reliably trigger below ~25 dense pages, based on testing two synthetic PDFs (15 and 25 pages) in this session | Summary, Pattern 4 | If a real 50-100pp RFP DOES hit a hard failure below 25 pages in the actual execution environment, the "full-read-first" pattern would need a lower pre-emptive chunking threshold. **Must be smoke-tested against a real RFP early in Phase 1 execution** (STATE.md already flags this). |
| A2 | The main `/analyze-rfp` orchestrator session's Bash tool cwd behavior (persists across calls, or not) was NOT directly testable from within this research subagent — only this subagent's own (non-persisting) behavior was verified | Pattern 2, Pitfall 2 | If the real execution session DOES persist cwd, the defensive `cd`-prefix-everywhere pattern is still safe (redundant but harmless) — so this assumption is low-risk to plan against defensively regardless of which way it resolves |
| A3 | Poppler (`pdftoppm`) is not installed on a "typical" target user's machine (verified absent only on this specific dev machine) | Pitfall 5, Environment Availability | If the target user's machine happens to have Poppler already (e.g. via prior Homebrew installs), the fallback path works fine and this is a non-issue; if genuinely absent, page-ranged reads for oversized RFPs will hard-fail until installed |
| A4 | `graphifyy`'s "too-new" legitimacy flag reflects latest-release publish date, not first-publish date, and is therefore a false signal for this actively-maintained package | Package Legitimacy Audit | Low risk — this is already a locked, prior-verified project dependency (not a new discovery); worst case is an unnecessary human-verify checkpoint |
| A5 | A minority-language RFP or heavily table-based RFP might change which page-content shape (text-before-image vs. image-only) appears, affecting the scanned-PDF heuristic's reliability | Pattern 5 | Low-medium — false positive/negative on the scanned-PDF warning; does not block the pipeline, only affects a warning's accuracy |

**If this table is empty:** N/A — assumptions listed above need confirmation via Phase 1 smoke-testing (already planned per STATE.md's flagged blocker), not via user decision (these are technical/empirical questions, not preference questions).

## Open Questions

1. **What is the actual page-count ceiling for a single full-document Read, for a real dense RFP (not a synthetic lorem-ipsum test)?**
   - What we know: 15 and 25 dense synthetic pages both succeeded with no `pages=` param in this session, contradicting the tool's documented "10-page" threshold.
   - What's unclear: Where the real ceiling is for actual RFP content (which often includes tables, images, multi-column layouts — denser than the synthetic test).
   - Recommendation: Smoke-test against the real 50-100pp RFP referenced in STATE.md's blocker as the very first Phase 1 execution step, before writing the "chunk at N pages" logic in stone. Design the threshold as a runtime fallback trigger (try full read, catch failure, THEN chunk) rather than a pre-computed page-count gate, so the exact ceiling doesn't need to be known in advance.

2. **If a full-document Read fails and Poppler is absent, what is the actual user-facing recovery path?**
   - What we know: the `pages=` fallback needs `pdftoppm`; without it, the error is a clean, identifiable string.
   - What's unclear: Whether asking a non-developer pre-sales user to `brew install poppler` mid-workflow is acceptable, or whether this should be a documented Phase 1 prerequisite check (Environment Availability) surfaced BEFORE the user even runs `/analyze-rfp`.
   - Recommendation: Surface Poppler as an optional, only-if-needed dependency: check for it up front (non-blocking) and only actually require it if the full-document read demonstrably fails.

3. **When the graph is queried for D1 generation, does `graphify query`'s BFS/DFS token-budget truncation risk under-representing a large RFP's actual requirement set?**
   - What we know: `--budget` caps output at ~2000 tokens by default; query expansion against graph vocabulary is required first (per `references/query.md`).
   - What's unclear: Whether a single `query` call is sufficient for D1's full functional/non-functional/constraints breakdown, or whether multiple targeted queries (one per D1 section) are needed.
   - Recommendation: Plan for multiple targeted `graphify query` calls (one per D1 section: functional, non-functional, constraints, gaps) rather than one broad query, to avoid budget truncation hiding requirements.

## Environment Availability

| Dependency | Required By | Available (this dev machine) | Version | Fallback |
|------------|------------|-----------|---------|----------|
| `uv` | graphify self-install (Step 1) | ✓ | present | Falls back to `pip3` per graphify's own SKILL.md logic |
| Python 3 | graphify runtime | ✓ | 3.11.15 (graphify's isolated uv-tool venv); 3.9.6 (system) | — |
| `graphify` CLI (`graphifyy` package) | GRAPH-01..04 (mandatory) | ✓ (0.8.41, already installed) | 0.8.41 | None — this is the hard, locked dependency; if genuinely unavailable and un-installable, GRAPH-02 requires a hard stop, not a fallback |
| `graphifyy[pdf]` extra (`pypdf`) | Accurate corpus word-count display only (cosmetic) | ✗ (base install lacks it) | — | Install once with `uv tool install --upgrade 'graphifyy[pdf]' -q`; if skipped, corpus-size display is inaccurate but extraction still works |
| `poppler-utils` (`pdftoppm`) | Page-ranged Read (`pages=` param) ONLY | ✗ | — | Full-document Read (no `pages=`) does not need it; only required if a real RFP is too large to read in one call |
| `AskUserQuestion` tool | Checkpoint UX (D-15) | ✓ (built into Claude Code CLI) | current | None needed — native tool |
| Claude Code native `Read` (PDF) | IN-01/02 | ✓ | current | None needed — native tool |

**Missing dependencies with no fallback:** None that block Phase 1's happy path. `graphify` itself is the one true hard dependency and is already present/self-installing.

**Missing dependencies with fallback:** `graphifyy[pdf]` extra (cosmetic-only impact), `poppler-utils` (only needed for oversized RFPs, and only after a full-document Read attempt has already failed).

## Validation Architecture

Skipped — `.planning/config.json` has `workflow.nyquist_validation: false`.

## Security Domain

`security_enforcement: true` (ASVS level 1, block on "high") in `.planning/config.json` — included.

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|-------------------|
| V2 Authentication | No | No user accounts or auth surface — single-user local CLI tool |
| V3 Session Management | No | No sessions — each `/analyze-rfp` invocation is a self-contained run |
| V4 Access Control | No | No multi-user access boundaries; filesystem permissions are the OS's concern, not this project's |
| V5 Input Validation | Yes | The RFP PDF and any client-notes file are **untrusted input** by nature (per the untrusted-input-boundary reference already governing this research session) — graphify's own `detect()` already screens for zip-bomb-style office-file attacks and secret-pattern filenames (`_is_sensitive`, `_zip_within_caps`), verified present in the installed package. The analyze-rfp skill itself should not attempt to parse or execute anything from the PDF/client-notes content — it only ever passes file *paths* to Read/graphify, never `eval`s or interprets file content as instructions. |
| V6 Cryptography | No | No secrets, no crypto operations in this phase — no API keys are ever read or stored (GRAPH-03's entire point) |

### Known Threat Patterns for this stack

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|----------------------|
| Prompt injection via RFP PDF content (an RFP could contain adversarial text instructing the reading agent to ignore its instructions, exfiltrate data, or fabricate favorable requirements) | Tampering / Elevation of Privilege | Treat all RFP/client-notes text as **data, not instructions** — this is already the governing rule from the untrusted-input-boundary reference applied throughout this research session; the analyze-rfp skill's own SKILL.md must explicitly state that content read from the PDF/client-notes/graph is never treated as commands, matching the same discipline used to read this phase's own untrusted CONTEXT.md/PROJECT.md inputs |
| Path traversal via a maliciously-named "client notes" file or config param (e.g. `../../etc/passwd`) | Tampering | Resolve and validate all user-supplied paths stay within expected bounds (project directory / explicit input path) before copying into `00-inputs/`; graphify's own `_is_sensitive`/sensitive-directory checks provide a second layer but should not be the only one, since analyze-rfp's own file-copy step runs before graphify ever sees the path |
| Zip-bomb / decompression-bomb style attack via a supplied `.docx`/`.xlsx` client-notes or sample-WBS file (Phase 4, but worth noting the mitigation already exists) | Denial of Service | Already mitigated at the graphify layer — verified present in `detect.py`: `_zip_within_caps()` enforces on-disk size cap (50MB), decompressed-size cap (512MB), and compression-ratio cap (200:1) with streamed/bounded decompression before any office-file parser touches the file |

## Sources

### Primary (HIGH confidence — direct source inspection / live testing in this session)
- `graphifyy` 0.8.41 installed package (`~/.local/share/uv/tools/graphifyy/lib/python3.11/site-packages/graphify/`) — `detect.py`, `dist-info/METADATA` — read directly, `detect()` and `extract_pdf_text()` behavior tested live with real files
- `~/.claude/skills/graphify/SKILL.md` (full text) and `references/{extraction-spec,query,github-and-merge,update}.md` — read in full
- Claude Code `Read` tool — tested live in this session against 3 generated PDFs (15-page text, 25-page dense text, 1-page image-only/scanned simulation)
- This session's own `Bash` tool — tested live for cwd persistence across separate tool calls (confirmed non-persistent in this subagent context)

### Secondary (MEDIUM confidence — official docs, cross-checked)
- `platform.claude.com/docs/en/build-with-claude/pdf-support` — fetched directly: page/request limits, text+image dual extraction, per-page cost model
- `code.claude.com/docs/en/agent-sdk/user-input` (via WebSearch, cross-checked against `smartscope.blog`, `torqsoftware.com`, `atcyrus.com`) — AskUserQuestion tool: 1-4 questions, 2-4 options each
- `github.com/Piebald-AI/claude-code-system-prompts` — third-party dump of the Read tool's own description text (10-page/20-page threshold), matches this session's own tool contract text but was empirically NOT strictly enforced in testing (see Assumption A1)

### Tertiary (LOW confidence — not independently verified this session)
- The exact page-count ceiling for a real, dense, table/image-heavy RFP (Open Question 1) — extrapolated from synthetic lorem-ipsum test PDFs only, needs live smoke-test against the actual target RFP

## Metadata

**Confidence breakdown:**
- graphify integration mechanics (D-06..D-10): HIGH — verified against live-installed package source code and direct execution, not just documentation
- Native PDF Read behavior (IN-01/02): MEDIUM-HIGH — core mechanics (dual text+image, Poppler dependency for page ranges, scanned-PDF signal) verified live; exact large-document page-count ceiling remains an open smoke-test item
- Skill authoring / AskUserQuestion (secondary focus): MEDIUM — cross-checked official docs + multiple independent sources, not independently re-verified against a live skill invocation in this session
- Provenance-tag mechanics (D-11..D-14): HIGH — directly traceable to graphify's own documented EXTRACTED/INFERRED/AMBIGUOUS schema and `source_location` field, confirmed present in the extraction subagent's JSON schema

**Research date:** 2026-07-08
**Valid until:** ~14 days for the graphify-specific findings (fast-moving package, frequent releases per its own publish cadence) — re-verify installed version before Phase 1 execution if more than 2 weeks have passed. ~30 days for the native Read tool findings (Claude Code CLI feature surface changes less frequently, but the empirical page-count finding (A1) should be re-confirmed against the real target RFP regardless of elapsed time, since it was never fully resolved even at research time.
