# Project Research Summary

**Project:** RFP Analyzer
**Domain:** Claude-Code-native document-analysis tool for solution-architecture pre-sales deliverables
**Researched:** 2026-07-08
**Confidence:** HIGH (build approach & stack); MEDIUM (feature/pitfall prioritization — validate against a real RFP early)

> **⚠ Post-research decision (supersedes parts of this summary):** After research, the user made graphify a **mandatory first step (hard dependency)**. This overrides the earlier "no knowledge-graph engine / read-and-reason directly" simplicity stance. Concretely: (1) **Phase 1 now begins by running graphify** (`/graphify <rfp>`) to build `graphify-out/graph.json` before Deliverable 1; if graphify is missing, fails, or yields an empty graph, the run stops. (2) graphify runs **keyless** — semantic extraction goes through Claude Code in-session subagents (no `GEMINI_API_KEY`/`GOOGLE_API_KEY`), so the no-external-LLM constraint still holds. (3) All deliverables ground on the graph via `query`/`path`/`explain`, and its `source_location` + EXTRACTED/INFERRED/AMBIGUOUS audit trail feeds the RFP/assumption tagging. (4) Still excluded: external graph DBs (Neo4j/FalkorDB), vector search, embeddings, separate databases — only graphify's local `graph.json` is used. Native PDF Read is retained alongside the graph for full-text quoting. Requirements GRAPH-01..04 in REQUIREMENTS.md are the source of truth.

## Executive Summary

The RFP Analyzer is a Claude-Code slash-command tool that turns a single RFP PDF into six solution-architecture deliverables (understanding summary; prioritized clarification questions; Mermaid diagrams; an Excel WBS; a risk register; a team-allocation plan) in one ~4-hour session. All reasoning happens in-session via Claude; the only shipped code is thin Python plumbing (openpyxl for Excel I/O and file saving). It never calls an external LLM.

The tool's core differentiator is enforced *grounding*: every claim is tagged RFP-sourced or flagged as an assumption (with page/section citations), a running Assumptions Ledger prevents assumptions from silently graduating to "facts" downstream, and cross-deliverable consistency is verified at checkpoints before anything is shown. The recommended build follows a thin end-to-end vertical slice: get a working `/analyze-rfp` → PDF → one deliverable → approve/revise/redo loop running first (disk-as-state, not conversation memory), then layer in grounding rigor, the remaining deliverables, and the Excel plumbing.

The two most damaging risks are both known and cheaply mitigated. (1) **Long-RFP under-reading:** Claude Code's native PDF Read caps at ~20 pages per call, so long RFPs must be page-count-detected and read in ranges with coverage tracked ("Pages read: X of Y"), or the tool will silently reason over a truncated document. (2) **Excel corruption:** opening and re-saving the user's sample WBS with openpyxl can strip macros/named ranges/formatting — so the plumbing must only *read the sample's header row* and always build a *fresh* workbook, written atomically (temp file + rename).

## Key Findings

### Recommended Stack

Build the orchestrator as a **Claude Code Skill** (`.claude/skills/analyze-rfp/SKILL.md`) — this still gives the `/analyze-rfp` invocation the user wants, but (unlike a flat `.claude/commands/` file) it lets us colocate per-deliverable instruction files, a shared grounding reference, templates, and the plumbing `scripts/` folder, referenced portably via `${CLAUDE_SKILL_DIR}`. Set frontmatter `disable-model-invocation: true` (side-effecting workflow — explicit invocation only) and scope `allowed-tools` to `Read, Write, Bash(python3 *)`, deliberately excluding web tools so grounding can't be contaminated by web sources. The only runtime dependency is the Excel writer.

**Core technologies:**
- **Claude Code Skill (`/analyze-rfp`)**: orchestration + six-step checkpoint loop — colocates instructions, references, templates, and scripts; explicit-invocation only. *(HIGH — verified vs official Claude Code docs)*
- **Python 3.9+ (stdlib) + `openpyxl` 3.1.5**: the *only* runtime dependency; renders the WBS `.xlsx` and reads a sample workbook's header row. Chosen over XlsxWriter because we must *read* sample headers. *(HIGH — verified vs PyPI + docs)*
- **Mermaid `flowchart`/`subgraph` syntax** (not `architecture-beta` or `C4Context`): most broadly/stably rendered across GitHub, VS Code, Confluence for the three required views. *(MEDIUM — web, cross-checked vs Mermaid docs)*
- **Native Claude Code Read tool for the PDF** (no parser library) — with page-ranged reads for long docs. *(HIGH constraint; page cap MEDIUM-HIGH — Anthropic issues #13518, #30546)*

**Explicitly NOT used:** external LLM APIs/SDKs, LangChain/LlamaIndex/agent frameworks, PDF-parsing libs (pypdf/pdfplumber/PyMuPDF), pandas, databases, vector search, embeddings, knowledge-graph engines, virtualenv scaffolding.

### Expected Features

**Must have (table stakes):**
- Per-statement RFP-sourced/assumption tagging with page/section citations — one shared convention (e.g. `[RFP p.N]` / `[ASSUMPTION]`) applied identically across all six deliverables
- Understanding summary with an explicit FR / NFR / Constraints split and a dedicated "Gaps / unknowns" section
- Clarification questions grounded in specific RFP ambiguities, each with a priority and a "why this matters" line; coverage across scope, integrations, NFRs, data, compliance, timeline, budget
- Three Mermaid diagrams (context, data flow, deployment) with consistent component naming
- Two-level (Phase → Task) WBS in Excel with effort + confidence + per-task assumption rationale
- Risk register: ~6 fields, 6–12 grounded risks, sorted by risk score, cross-referenced to clarification questions
- Team allocation: role + seniority + rough FTE, consistent with the WBS phases and the architecture, with role rationales
- Skeptical self-check gate before each deliverable; cross-deliverable consistency pass; running Assumptions Ledger

**Should have (competitive):** risk-score sorting, "Pages read: X of Y" coverage note, contingency buffer in the WBS, rubric-aware self-grading when a rubric file is present.

**Defer (v2+):** full C4 four-level diagrams, RACI matrices, pricing/cost generation, formal traceability database, staffing ramp curves, multi-RFP batch/persistence.

### Architecture Approach

Disk-as-state, checkpoint-based orchestration: the per-run output folder *is* the state machine. Each approved deliverable is written to disk immediately; each later step re-reads specific files rather than trusting conversation memory — making the workflow resumable and immune to context compaction, with no database. The reasoning/plumbing boundary is enforced through a structured intermediate file: Claude writes fully-reasoned, tagged `04-wbs-data.json`, then a `python3 scripts/write_wbs.py` call serializes it to `.xlsx` — the script never reasons.

**Major components:**
1. **SKILL.md orchestrator** — navigation + fixed six-step loop (draft → self-check gate → approve/revise/redo → persist)
2. **Per-deliverable instruction files** — what/why/done-criteria for each of the six
3. **Shared grounding/self-check reference** — tagging convention, Assumptions Ledger rules, cross-deliverable consistency checklist, optional rubric grading
4. **Thin plumbing scripts** — `write_wbs.py` (JSON → styled fresh workbook, atomic write); optional-input discovery via fixed glob patterns
5. **On-disk per-run folder** — the single source of truth (e.g. `runs/<slug>-<date>/00-rfp-source.md`, `01-…` … `06-…`, `assumptions-ledger.md`, `run-log.md`)

### Critical Pitfalls

1. **Silent invention of client facts** — require a citation for every `[RFP]` tag; fail the self-check if a claim can't be backed by a quote/page. Missing info is stated, never guessed.
2. **Tag theater (assumptions silently becoming facts downstream)** — maintain one Assumptions Ledger every later deliverable reads first; retire resolved assumptions after the answers pause and flag affected deliverables for redo.
3. **Cross-deliverable drift** (e.g. propose Kubernetes, omit DevOps) — extract a verbatim "Architecture Decisions" list after the diagrams step; reuse it in WBS/risks/team; run a consistency pass before finishing.
4. **Long RFPs silently under-read** — detect page count first; page-range the Read calls beyond ~20 pages; record "Pages read: X of Y"; warn on image-only/scanned PDFs.
5. **openpyxl corrupts Excel** — never open/re-save the sample file; read it read-only for headers only, build a fresh `Workbook()`, write via temp file + atomic rename.
6. **False-precision estimates / anchoring** — WBS effort and FTE as ranges with stated rationale, not decorative decimal-precision numbers.

## Implications for Roadmap

Granularity is **coarse** (3–5 phases). The research's finer 8-step build order collapses into the following, structured so a working end-to-end demo exists after Phase 1 and the one real code risk (Excel plumbing + PDF chunking) is de-risked early.

### Phase 1: Walking Skeleton — command, graphify ingestion, PDF read, first deliverable, checkpoint loop
**Rationale:** Prove invocation, on-disk state, graphify ingestion + PDF read, and the approve/revise/redo loop before adding content breadth — gives an end-to-end demo immediately (top user priority: thin path over any one elaborate feature).
**Delivers:** `/analyze-rfp` Skill scaffold; per-run output folder + disk-as-state persistence; **graphify run as the mandatory first step (hard dependency) building `graphify-out/graph.json`, keyless/in-session, with an explicit stop-on-failure/empty-graph gate**; native PDF read with page-count detection + chunked/page-ranged reads and coverage tracking; Deliverable 1 (understanding summary) grounded on the graph + RFP with RFP/assumption tagging; generic approve/revise/redo checkpoint loop.
**Uses:** Claude Code Skill format; graphify (`graphifyy`, keyless); native Read tool.
**Avoids:** long-RFP under-reading (Pitfall 4); state loss across checkpoints; ungrounded claims (graph audit trail).

### Phase 2: Grounding foundation + Excel plumbing (built & tested in isolation)
**Rationale:** Design the grounding/consistency discipline once and reuse it across all six deliverables; de-risk the only library-heavy, non-reasoning component (openpyxl) standalone rather than last.
**Delivers:** shared `reference/grounding.md` (tagging convention, self-check gate, rubric-aware grading when a rubric file is present); Assumptions Ledger; cross-deliverable consistency checklist; `scripts/write_wbs.py` (JSON → fresh styled `.xlsx`, reads sample headers only, atomic write) with standalone test fixtures.
**Uses:** openpyxl 3.1.5.
**Avoids:** hallucination/tag-theater (Pitfalls 1, 2), Excel corruption (Pitfall 5).

### Phase 3: Clarification questions (+ answers pause) and diagrams
**Rationale:** The clarification loop is the primary human-input mechanism and must land before downstream deliverables consume the answers; diagrams establish the Architecture Decisions that WBS/team depend on.
**Delivers:** Deliverable 2 (prioritized clarification questions with reasons) + the special pause to paste answers back in (written to disk, ledger updated); Deliverable 3 (context/data-flow/deployment Mermaid diagrams, syntax-validated) + extracted verbatim Architecture Decisions list.
**Avoids:** drift (Pitfall 3); ungrounded questions (Pitfall 1).

### Phase 4: WBS, risk register, team allocation + final consistency pass
**Rationale:** These structurally depend on the architecture and on each other (team needs WBS + architecture); group them and close with a whole-run consistency check.
**Delivers:** Deliverable 4 (WBS `04-wbs-data.json` → `write_wbs.py` → `.xlsx`, matching sample columns if provided); Deliverable 5 (risk register); Deliverable 6 (team allocation consistent with WBS + architecture); final cross-deliverable consistency pass (every component → task → risk → role).
**Uses:** Phase 2 plumbing + grounding.
**Avoids:** drift & inconsistency (Pitfalls 3, 6), Excel issues (Pitfall 5).

### Phase 5: Optional-input discovery & polish *(cut if time-short)*
**Rationale:** Fallbacks already exist from earlier phases; this is pure enhancement and reusability hardening.
**Delivers:** fixed glob discovery for client notes / sample WBS / rubric; rubric-aware self-grading polish; `run-log.md`; output cleanup (no temp artifacts).

### Phase Ordering Rationale
- Orchestration + a working slice first, so there is always a demoable end-to-end path (matches the ~4h, thin-path mandate).
- Grounding discipline and the Excel script are shared foundations — designed/tested once in Phase 2, not reinvented per deliverable and not deferred to the end.
- Deliverables follow their natural dependency chain (understanding → questions/answers → diagrams/architecture → WBS → risks → team), each checkpointed before the next.
- Optional inputs last because fallbacks are already in place.

### Research Flags
Phases likely needing deeper research during planning:
- **Phase 1 (PDF ingestion):** confirm the native Read page threshold behavior against a real 50–100pp RFP; decide the exact chunking threshold. Smoke-test early.
- **Phase 2 (rubric-aware self-check):** if rubric grading is in scope, define the rubric-parsing contract carefully to avoid making grading its own hallucination surface; MVP can rely on grounding + consistency checklist if no rubric is present.

Phases with standard patterns (skip research-phase):
- **Phase 2 (Excel plumbing):** openpyxl is mature; the corruption mitigation is a simple "build fresh, read headers only" rule.
- **Phases 3–5 (deliverable content):** grounded in established SA/PM conventions.

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Stack | HIGH | Official Claude Code docs + PyPI verification (openpyxl 3.1.5) + library docs |
| Features | MEDIUM | Grounded in established SA/PM conventions, cross-checked; no validation against a real enterprise SA process yet |
| Architecture | HIGH | Official Claude Code docs + project constraints; build order from dependency analysis |
| Pitfalls | MEDIUM-HIGH | PDF page-cap and openpyxl corruption corroborated by official Anthropic/openpyxl GitHub issues; estimation/orchestration items reasoned, not exhaustively tested |

**Overall confidence:** HIGH for build approach and technology; MEDIUM for feature/pitfall prioritization — would benefit from validation against one real RFP early in the build.

### Gaps to Address
- **Native PDF page limit in practice:** docs indicate ~20 pages/call; actual behavior varies by format/image density — include a real-RFP smoke test in Phase 1.
- **Assumptions Ledger format:** recommend a separate on-disk file (`assumptions-ledger.md`) for auditability rather than session-local memory — confirm in Phase 2.
- **Sample-WBS column validation:** add a post-generation check that the output header row matches the provided sample.
- **Clarification-answers integration scope:** decide whether the tool proactively re-scans for resolved assumptions after the pause or leaves that to the user.
- **Output-folder naming:** researchers proposed both `runs/<slug>-<date>/` and `rfp-runs/<slug>-<date>/` — pick one convention in Phase 1 (recommend `runs/<slug>-<date>/`).

## Sources

### Primary (HIGH confidence)
- Official Claude Code docs — `code.claude.com/docs/en/skills` (skill frontmatter, `${CLAUDE_SKILL_DIR}`, allowed-tools, file conventions)
- PyPI JSON API — `openpyxl` 3.1.5 latest-stable verification
- openpyxl official docs (readthedocs) — styling/column-width patterns, read-only header reads
- Anthropic Claude Code GitHub issues #13518, #30546 — native PDF Read ~20-page/call limit
- Anthropic `xlsx` skill GitHub issue #22044 — openpyxl round-trip corruption of complex workbooks

### Secondary (MEDIUM confidence)
- Mermaid official docs — flowchart/subgraph vs architecture-beta/C4Context renderer support
- c4model.com — context/deployment view conventions for pre-sales scoping
- Established IEEE-830 / FURPS+-style FR/NFR and standard PM WBS / risk-register conventions

### Tertiary (LOW confidence)
- Academic sources on LLM anchoring bias in estimation — consistent but not corroborated by a primary/official source

---
*Research completed: 2026-07-08*
*Ready for roadmap: yes*
