# Stack Research

**Domain:** Claude-Code-native document-analysis tool (RFP → solution-architect deliverables), zero-LLM-API, thin Python plumbing only
**Researched:** 2026-07-08
**Confidence:** HIGH (Claude Code primitives, openpyxl version — verified against official docs/PyPI directly) / MEDIUM (formatting patterns, Mermaid conventions — cross-checked web sources)

## Recommended Stack

### Core Technologies

| Technology | Version | Purpose | Why Recommended |
|------------|---------|---------|-----------------|
| Claude Code Skill (`.claude/skills/analyze-rfp/SKILL.md`) | Claude Code ≥2.1.x (any current release) | Defines and hosts the `/analyze-rfp` slash command and its full multi-step, checkpointed instructions | This is the only "framework" the project needs. As of the current Claude Code docs, **custom commands have been merged into skills**: a skill directory gets you the same `/name` invocation as a `.claude/commands/*.md` file, plus a directory for bundled files (the WBS-writing script), frontmatter to control who can invoke it, and dynamic context injection. Since this project ships one Python script alongside the command prompt, the skill-directory layout is the natural container — no separate "scripts location" convention to invent. Confidence: HIGH (fetched directly from `code.claude.com/docs/en/skills`). |
| Python 3 (stdlib only, ≥3.9) | Whatever Python 3 is already on the machine | Runs the one plumbing script (`write_wbs.py`) invoked via the Bash tool | No PDF parsing, no LLM SDK, no orchestration — the only import beyond stdlib is `openpyxl`. Any Python 3.9+ already installed is sufficient; openpyxl's floor is 3.8. Do not add a virtualenv/poetry/uv toolchain for a single script — that's overhead this 4-hour project doesn't need. Confidence: HIGH. |
| `openpyxl` | **3.1.5** (current stable, released 2024-06-28; verified live against PyPI's JSON API — no newer release exists) | Writes the Work-Breakdown-Structure `.xlsx` file: sheet, header row, columns, styles, column widths | Already decided in PROJECT.md; confirmed as the correct choice — it's the standard, dependency-light (single transitive dep: `et_xmlfile`) library for writing native `.xlsx` from Python with no Excel/COM installation required, and it can also *read* an existing `.xlsx` (useful for matching a sample WBS's column layout — see Supporting Libraries). Confidence: HIGH (verified directly against `pypi.org/pypi/openpyxl/json`). |

### Supporting Libraries

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| Python stdlib `pathlib`, `datetime`, `re`, `json`, `argparse` | bundled with Python | Slugify the RFP name for the output folder, build the per-run directory, pass structured data from Claude's session into the Excel-writing script | Always — no reason to add `python-slugify`, `click`, or similar for a script this small. |
| `openpyxl.utils.get_column_letter`, `openpyxl.styles.Font/PatternFill/Alignment/Border`, `openpyxl.worksheet.table.Table` | part of `openpyxl` (no extra install) | Bold/fill header row, freeze the header, set column widths, optionally wrap the WBS range in a named Excel Table for built-in filter/sort in the client's Excel | Use when writing Deliverable 4 (WBS). Only pull in what's needed — a single "style header row" helper function is enough, no need for a whole styling module. |
| `openpyxl.load_workbook(..., data_only=True)` | part of `openpyxl` | Read a **sample WBS spreadsheet's header row** (when the user supplies one) to copy its column layout | Only invoked when the optional "sample WBS" input file is present; this is legitimate plumbing (reading an `.xlsx`, not a PDF, and not LLM reasoning) — it stays within the hard constraints. |

### Development Tools

| Tool | Purpose | Notes |
|------|---------|-------|
| None beyond the Claude Code CLI itself | — | This project has no build step, no test framework requirement, no linter mandated by the hard constraints. For a 4-hour build, skip adding pytest/ruff/mypy scaffolding unless the user already has project-wide conventions requiring it — it adds setup time without protecting the actual risk surface (which is grounding/hallucination, not code correctness). |
| `python3 -m py_compile write_wbs.py` (manual sanity check) | Cheap syntax/import check on the one script before first real run | Optional; not a dependency, just a habit. |

## Installation

```bash
# The only runtime dependency for the whole project
pip install openpyxl==3.1.5

# Nothing else. No LLM SDKs, no PDF libraries, no DB drivers, no vector-store clients.
```

If the target machine restricts global installs, a lightweight `venv` is fine, but do not over-engineer this — a single `pip install --user openpyxl` or a repo-local `venv/` is enough for a demoable 4-hour project.

## Claude Code Structure: Slash Command / Skill

**Recommended layout:**

```
.claude/
└── skills/
    └── analyze-rfp/
        ├── SKILL.md              # the /analyze-rfp prompt: the 6-deliverable workflow, checkpoints, grounding rules
        └── scripts/
            └── write_wbs.py      # thin plumbing: JSON in -> styled .xlsx out (and reads sample WBS columns if given)
```

**Frontmatter for `SKILL.md`:**

```yaml
---
name: analyze-rfp
description: Analyze an RFP PDF and produce six checkpointed solution-architect deliverables (understanding summary, clarification questions, Mermaid diagrams, WBS Excel file, risk register, team allocation). Use only when explicitly invoked with /analyze-rfp — never auto-trigger.
argument-hint: [path-to-rfp.pdf] [optional: path-to-client-notes] [optional: path-to-sample-wbs.xlsx]
disable-model-invocation: true
allowed-tools: Read, Write, Bash(python3 *)
---
```

Rationale for each field, tied to the hard constraints and project requirements:

- **Skill format over legacy `.claude/commands/*.md`**: both still work and both produce `/analyze-rfp`, but the skill directory is the only one of the two that gives the plumbing script (`write_wbs.py`) a natural, portable home via `${CLAUDE_SKILL_DIR}` — referencing it as `python3 ${CLAUDE_SKILL_DIR}/scripts/write_wbs.py …` works regardless of the current working directory, and the whole `analyze-rfp/` folder can be copied into another project unchanged, directly serving the "reusable for the next RFP with no code rewrite" requirement (and, as a bonus, reusable across *projects*, not just across RFPs in one project).
- **`disable-model-invocation: true`**: this skill writes files and drives a long, multi-step, side-effecting workflow (checkpoints, pauses for user input, an Excel file on disk). Per Claude Code's own guidance, that's exactly the case for blocking auto-invocation — you don't want Claude deciding to kick off a six-deliverable RFP analysis because a PDF happened to be mentioned in conversation. The user always types `/analyze-rfp` explicitly.
- **`argument-hint`**: surfaces the expected inputs (RFP PDF path, plus the two optional inputs called out in PROJECT.md — client notes and a sample WBS) directly in autocomplete, which matters for a non-developer user.
- **`allowed-tools: Read, Write, Bash(python3 *)`**: pre-approves exactly the tool surface this skill needs (reading the PDF/optional inputs, writing the Markdown deliverables, running the one Python script) so the user isn't interrupted with permission prompts mid-flow, without opening the door to arbitrary shell commands.
- **Body content**: keep `SKILL.md` as *task* content (step-by-step instructions: read PDF → summarize → produce questions → pause → …), not reference material — this keeps the file focused and matches Claude Code's own authoring guidance ("state what to do rather than narrating how or why"). If the grounding/self-check rules grow long, put them in a small `scripts/` or `reference.md` sibling file and link to it from `SKILL.md`, rather than inlining everything.

**Passing data into the plumbing script:** use `$ARGUMENTS` for the PDF path (and optional paths) in the skill body, and have Claude invoke the script per deliverable with a small JSON payload (written to a temp file in the run's output folder, e.g. `04-wbs.json`) that the script reads, converts to a styled workbook, and deletes or keeps as a debug artifact. This keeps the "thin plumbing" boundary crisp: **Claude decides the content, the script only formats and writes it.**

## openpyxl: Writing a Clean, Multi-Column WBS

Concrete pattern verified against the official openpyxl docs (`openpyxl.readthedocs.io/en/3.1/styles.html`) and cross-checked against community examples:

```python
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

wb = Workbook()
ws = wb.active
ws.title = "WBS"

headers = ["ID", "Task", "Phase", "Owner Role", "Effort (days)", "Confidence", "Notes"]
ws.append(headers)

header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
header_font = Font(bold=True, color="FFFFFF")
for col_idx, _ in enumerate(headers, start=1):
    cell = ws.cell(row=1, column=col_idx)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

ws.freeze_panes = "A2"          # keep header visible while scrolling

for row in wbs_rows:             # wbs_rows: list of tuples/lists built from Claude's reasoning
    ws.append(row)

# Auto-size columns based on content (openpyxl has no built-in "autofit")
for col_idx, header in enumerate(headers, start=1):
    letter = get_column_letter(col_idx)
    max_len = max(
        [len(str(header))] + [len(str(ws.cell(row=r, column=col_idx).value or "")) for r in range(2, ws.max_row + 1)]
    )
    ws.column_dimensions[letter].width = min(max_len + 2, 60)  # cap width so long notes don't blow out the sheet

wb.save(output_path)
```

Key points to carry into implementation:

- **openpyxl has no row/column-level bulk styling** — styles are per-cell. Loop over the header row's cells once; don't try to style `ws.row_dimensions[1]` directly for fonts/fills (that only controls row *height*).
- **No built-in autofit.** Column width must be computed manually (character-count heuristic above is the standard community pattern) or left at Excel's default — for a WBS with a "Notes"/description column, cap the computed width so one long cell doesn't stretch the sheet unreadably.
- **`ws.freeze_panes = "A2"`** is a one-line, high-value addition for a multi-row WBS — keeps the header visible on scroll with negligible code cost.
- **If a sample WBS is supplied**, `load_workbook(sample_path)` and read `ws[1]` (or the first non-empty row) to extract the column headers/order, then reuse that header list instead of the default seven-column layout — this directly satisfies the "copy a sample WBS's column layout if provided" requirement using the same library, no new dependency.
- **Do not add `pandas`** just to shape the WBS into a DataFrame before writing — it's an unnecessary heavy dependency (and a data-processing abstraction) for what's fundamentally "write these rows with this header, styled." openpyxl alone is sufficient and keeps the dependency count at exactly one.

## Mermaid Diagram Authoring Conventions

Verified against Mermaid's own docs (`mermaid.ai/open-source/syntax/*`) via search; cross-checked against multiple independent sources.

**Recommendation: use `flowchart` (a.k.a. `graph`) with subgraphs for all three diagrams — context, data flow, and deployment — rather than Mermaid's newer specialized diagram types (`architecture-beta`, `C4Context`).** Rationale: flowchart/subgraph syntax is the most broadly and stably supported Mermaid diagram type across renderers the client is likely to view the deliverable in (GitHub Markdown preview, VS Code, Obsidian, Confluence Mermaid plugins) and across Mermaid versions bundled with each. `architecture-beta` (v11.1.0+) and full `C4Context` diagrams render inconsistently on older bundled Mermaid versions and are easy to get subtly wrong syntactically — a real risk for a tool whose whole selling point is "grounded, client-ready" output. Simplicity and reliability (a hard constraint) point at the well-worn flowchart syntax.

Conventions to bake into the skill's instructions for each of the three required diagrams:

- **Context diagram**: `flowchart TB` (or `LR`), one node per external actor/system (`[Client Users]`, `[Payment Gateway]`, `((Proposed System))` as the shape), labeled edges (`-->|submits request|`) describing the interaction, no internal implementation detail — this is a boundary diagram, not an architecture diagram.
- **Data-flow diagram**: `flowchart LR`, nodes for each processing stage/component, arrows labeled with the data/artifact that moves between them (`-->|validated order|`), grouped into `subgraph` blocks for logical zones (e.g., `subgraph "Frontend"` / `subgraph "Backend"`) when the RFP describes distinct tiers.
- **Deployment diagram**: `flowchart TB` with `subgraph` per environment or infrastructure boundary (e.g., `subgraph "Cloud Provider"`, `subgraph "On-Prem"`), nodes for concrete deployable units (services, databases, load balancers), plain arrows for network/deploy relationships — deliberately not the dedicated `architecture-beta` syntax, for the compatibility reason above.
- **Syntax hygiene** (prevents broken renders, which is a real failure mode for LLM-authored diagrams): quote node labels containing spaces or special characters (`A["Load Balancer"]`), keep one statement per line, put comments on their own line prefixed `%%`, and have the self-check step (already required by PROJECT.md) specifically validate that each Mermaid block parses — e.g., balanced brackets, no unescaped `"` inside a label, no orphaned node references — before presenting the diagrams deliverable.
- **Embed as fenced ` ```mermaid ` code blocks** inside the deliverable's Markdown file — this is the universal convention and renders natively wherever the output is later viewed or pasted (GitHub, most wikis, Mermaid Live Editor for manual touch-up).

## Output-Folder Layout (One-RFP-Per-Run Reuse)

Not a library choice, but a structural decision this research should still pin down, since it's load-bearing for the "reusable for the next RFP with no code rewrite" requirement and the "deliverables as separate files" decision already logged in PROJECT.md.

```
runs/
└── <rfp-slug>-<YYYY-MM-DD>/
    ├── 00-inputs/
    │   ├── rfp.pdf                    # copy or reference note; read via native Read tool
    │   ├── client-notes.md            # optional, if supplied
    │   └── sample-wbs.xlsx            # optional, if supplied — column layout source
    ├── 01-understanding.md
    ├── 02-clarification-questions.md
    ├── 02-clarification-answers.md    # user-pasted answers; the primary human-input checkpoint
    ├── 03-diagrams.md                 # context / data-flow / deployment Mermaid blocks
    ├── 04-wbs.xlsx
    ├── 05-risk-register.md
    ├── 06-team-allocation.md
    └── run-log.md                     # checkpoint history: approve/revise/redo decisions per deliverable, timestamps
```

Rationale:

- **`runs/<slug>-<date>/`** as the per-run root keeps every artifact for one RFP self-contained and makes "next RFP" trivially a new sibling folder — no state to reset, no shared mutable files between runs (this directly satisfies "reusable for the next RFP with no code rewrite" and "no persistence across runs").
- **Numeric filename prefixes** (`01-`, `02-`, …) enforce the fixed six-deliverable order visually in a file listing, matching the required "six deliverables in fixed order with a pause after each" workflow, and make it obvious which deliverables exist yet if a run is interrupted mid-way.
- **`02-clarification-questions.md` / `02-clarification-answers.md` as separate files** keeps the pause point auditable — it's visible on disk that questions were asked and what the user answered, and later deliverables can be regenerated from the answers file without re-deriving them from a chat transcript.
- **`run-log.md`** gives the "approve / revise / redo" checkpoint loop a persistent record — useful both for the self-check step (PROJECT.md requires flagging contradictions with earlier steps) and for a human re-opening the run later to see what was revised and why.
- **`00-inputs/` holds copies, not just paths**, so a run remains reproducible/inspectable even if the original PDF is later moved or deleted from wherever the user first pointed the command at it.

## Alternatives Considered

| Recommended | Alternative | When to Use Alternative |
|-------------|-------------|--------------------------|
| `openpyxl` for the WBS file | `XlsxWriter` | XlsxWriter is write-only (can't read a sample WBS's columns back, which this project needs) but has marginally richer chart/conditional-formatting support and is often faster for very large sheets. Since this project needs to *read* a sample WBS's header row and writes only one modest-sized sheet, openpyxl's read+write capability wins; XlsxWriter would need a second library added just for the read side. |
| Skill directory (`.claude/skills/analyze-rfp/`) | Legacy `.claude/commands/analyze-rfp.md` (single file) | If the project truly never needs a bundled script (e.g., if Excel writing were done by asking the user to open a template and paste values manually, which isn't the case here), the single-file legacy command is marginally simpler to set up. Once a bundled `write_wbs.py` script is in scope, the skill directory is strictly better — same invocation, plus a natural home for the script. |
| Mermaid `flowchart`/`subgraph` for all three diagrams | Mermaid `architecture-beta` or `C4Context` diagram types | If the deliverable will only ever be viewed inside a Mermaid Live Editor or a tool guaranteed to run a current Mermaid version (not a general assumption for client-facing PDFs/wikis), the specialized diagram types give more semantically precise deployment/architecture visuals. Given the client-facing, "works everywhere" requirement here, flowchart/subgraph is the safer default. |
| Per-deliverable Markdown files + one `.xlsx` | A single combined "report" document (e.g., one big Markdown or Word file with all six deliverables) | Combining into one file could suit a final polished handoff *after* all checkpoints are approved, but during the working/checkpointed phase, separate files make the approve/revise/redo loop per deliverable much easier to reason about — keep them separate through the run, optionally concatenate into a single summary at the end if a "final report" need emerges later. |

## What NOT to Use

| Avoid | Why | Use Instead |
|-------|-----|--------------|
| Any LLM SDK (`anthropic`, `openai`), LangChain, LlamaIndex, or any agent-orchestration framework | Hard constraint: all reasoning happens in-session in Claude Code; project code must never call an LLM. These libraries exist specifically to call an LLM API, which this project is explicitly forbidden from doing. | Claude Code's own reasoning, driven by the `SKILL.md` instructions — no code-level LLM call at all. |
| `pypdf`, `pdfplumber`, `PyMuPDF`/`fitz`, `pdfminer.six`, or any PDF-parsing library | Hard constraint: the RFP PDF is read via Claude Code's native Read tool, not a Python PDF parser. Adding one would duplicate ingestion logic outside Claude's reasoning loop and violate the "native Read tool, no PDF dependency" decision already locked in PROJECT.md. | Claude Code's built-in `Read` tool, with page-range reads for long/table-heavy RFPs. |
| Any database (SQLite, Postgres, etc.), vector store (Chroma, FAISS, pgvector), or embeddings library (`sentence-transformers`, OpenAI/Cohere embeddings) | Hard constraint: no DB, no vector search, no embeddings — this is a single-RFP, read-and-reason-directly tool with no persistence or retrieval need. | Plain files on disk under `runs/<slug>-<date>/`; Claude re-reads the relevant deliverable files directly when it needs prior context (e.g., re-reading the WBS when building the team-allocation plan for consistency). |
| `pandas` for shaping WBS data before writing | Unnecessary heavy dependency for a single "write these rows with a header" operation; adds a data-processing abstraction layer where a Python list of tuples plus openpyxl's `ws.append()` is already sufficient and keeps total dependencies at one (`openpyxl`). | Plain Python lists/dicts passed straight into the openpyxl write routine. |
| Mermaid `architecture-beta` / `C4Context` as the default diagram type for all three required diagrams | Newer, less universally supported across the range of Mermaid-rendering surfaces a client-facing deliverable might be viewed in; higher syntactic-error surface for LLM-authored diagrams. | `flowchart`/`graph` with `subgraph` grouping — same expressive power for context/data-flow/deployment diagrams, far more broadly compatible. |
| A CLI framework (`click`, `typer`, `argparse`-heavy subcommand structure) for the plumbing script | The Excel-writing script has exactly one job and is invoked once per deliverable from inside the skill via `Bash(python3 …)` — it doesn't need a command-line UX layer. | A single-purpose script that reads a JSON payload path as its one argument (or from stdin) and writes the `.xlsx`. |

## Stack Patterns by Variant

**If the environment already has a Python virtualenv/uv workflow for other tools in the repo:**
- Add `openpyxl` to that existing environment rather than creating a second, project-specific one.
- Because consistency with existing project tooling outranks introducing a new isolated environment for one script.

**If this needs to be dropped into a brand-new, empty repo with nothing else installed:**
- A single `pip install --user openpyxl==3.1.5` (or a minimal `venv`) is enough — skip any `pyproject.toml`/packaging setup entirely for a 4-hour, single-script project.
- Because packaging scaffolding is pure overhead when the "package" is one script invoked locally by one skill.

## Version Compatibility

| Package A | Compatible With | Notes |
|-----------|------------------|-------|
| `openpyxl==3.1.5` | Python ≥3.8 (verified: PyPI metadata) | No known compatibility issues with any Python 3.9–3.13 install; single transitive dependency is `et_xmlfile`, which has no compiled/native-extension requirements — installs cleanly everywhere `pip` runs. |
| Claude Code skills (frontmatter fields used above: `disable-model-invocation`, `argument-hint`, `allowed-tools`) | Current Claude Code releases | These frontmatter fields are part of the stable skills documentation as of this research date; `disable-model-invocation` and `argument-hint` have been available for multiple releases and are not gated behind a recent minimum-version note in the docs (unlike a few newer substitution features such as `${CLAUDE_PROJECT_DIR}`, which the docs flag as requiring v2.1.196+). If the target machine runs an unusually old Claude Code CLI, run `claude --version` and update before relying on skills; the legacy `.claude/commands/*.md` format is the fallback and works on effectively any version. |
| Mermaid `flowchart`/`subgraph` syntax | All Mermaid versions in wide current use (v8 through current) | This is the most stable, longest-supported part of Mermaid's syntax surface — safe default for a client-facing deliverable of unknown future viewing environment. |

## Sources

- `code.claude.com/docs/en/skills` — fetched directly (official Claude Code documentation): skill directory structure, `SKILL.md` frontmatter reference, custom-commands-merged-into-skills note, `disable-model-invocation`/`argument-hint`/`allowed-tools` semantics, `${CLAUDE_SKILL_DIR}` substitution. Confidence: HIGH.
- `pypi.org/pypi/openpyxl/json` — fetched directly via PyPI's JSON API: confirmed `3.1.5` (2024-06-28) is the current latest release, no newer stable version exists. Confidence: HIGH.
- `openpyxl.readthedocs.io/en/3.1/styles.html` and cross-checked community examples (Medium, GeeksforGeeks) — header styling, column-width, freeze-panes patterns. Confidence: MEDIUM (web search, cross-checked across multiple independent sources).
- `mermaid.ai/open-source/syntax/flowchart.html`, `mermaid.ai/open-source/syntax/architecture.html`, `mermaid.ai/open-source/intro/syntax-reference.html` — flowchart/subgraph syntax, comment rules, newer `architecture-beta` diagram type and its version gate (v11.1.0+). Confidence: MEDIUM (web search, cross-checked against Mermaid's own docs pages).
- Output-folder layout — original design synthesis grounded in the constraints stated in `.planning/PROJECT.md` (one-RFP-per-run, per-deliverable checkpoints, no persistence across runs), not an external source. Confidence: HIGH (directly derivable from the project's own locked-in requirements, not a claim requiring external verification).

---
*Stack research for: Claude-Code-native RFP analyzer (in-session reasoning, thin Python plumbing only)*
*Researched: 2026-07-08*
