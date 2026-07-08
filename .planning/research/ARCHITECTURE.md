# Architecture Research

**Domain:** Claude-Code-native, slash-command-driven, checkpointed document-analysis workflow (RFP Analyzer)
**Researched:** 2026-07-08
**Confidence:** HIGH

## Standard Architecture

### System Overview

```
┌──────────────────────────────────────────────────────────────────────┐
│                    INVOCATION (user types /analyze-rfp)              │
├──────────────────────────────────────────────────────────────────────┤
│  .claude/skills/analyze-rfp/SKILL.md   (frontmatter + orchestrator)  │
│  - resolves args, output dir, optional-input discovery               │
│  - drives the fixed 6-deliverable loop + checkpoint discipline       │
├──────────────────────────────────────────────────────────────────────┤
│              PER-DELIVERABLE INSTRUCTIONS (Claude reasoning)         │
│  ┌────────┐ ┌─────────┐ ┌──────────┐ ┌──────┐ ┌───────┐ ┌────────┐  │
│  │D1 Under-│ │D2 Quest-│ │D3 Diagrms│ │D4 WBS│ │D5 Risk│ │D6 Team │  │
│  │standing │ │ions+PAUSE│(mermaid) │(+script)│ register│ alloc  │  │
│  └───┬────┘ └────┬────┘ └────┬─────┘ └──┬───┘ └───┬───┘ └───┬────┘  │
│      │           │            │          │         │         │      │
│  each step: read prior disk state → draft → SELF-CHECK (grounding/  │
│  rubric) → display → approve/revise/redo → persist to disk           │
├──────────────────────────────────────────────────────────────────────┤
│                    THIN PLUMBING (never reasons)                     │
│  scripts/write_wbs.py (openpyxl)   scripts/init_run.py (folders)     │
│  invoked via Bash(python3 ...), takes JSON in, file out, no LLM call │
├──────────────────────────────────────────────────────────────────────┤
│                  ON-DISK STATE (the only "database")                 │
│  rfp-runs/<slug>-<date>/  — RFP text cache, deliverable .md/.json/   │
│  .xlsx files, answers.md, run-log.md — read back by every later step │
└──────────────────────────────────────────────────────────────────────┘
```

### Component Responsibilities

| Component | Responsibility | Typical Implementation |
|-----------|----------------|-------------------------|
| SKILL.md (orchestrator) | Entry point, argument parsing, run-folder setup, optional-input discovery, drives the fixed step order and the pause/approve/revise/redo loop | Claude Code Skill frontmatter + markdown instructions; no code executed until a deliverable needs plumbing |
| Per-deliverable instruction files | What Claude must produce for one deliverable, what prior state it must read first, what "done" looks like | Small markdown files under `deliverables/`, referenced (not inlined) from SKILL.md |
| Grounding/self-check procedure | Enforce RFP-sourced vs. assumption tagging, cross-deliverable consistency, optional rubric grading, before anything is shown to the user | One shared markdown reference file, invoked by every deliverable step (not duplicated per file) |
| Plumbing scripts | Deterministic file I/O only: write the Excel WBS, optionally scaffold the run folder | Small Python scripts (`openpyxl` for Excel), invoked via `Bash(python3 ...)`, take structured input (JSON/args) and file paths, **never call an LLM, never do document reasoning** |
| On-disk run folder | The only state store; source of truth across the whole session, immune to context compaction | Plain files: markdown deliverables, one JSON per deliverable that needs machine-structured data (WBS), one `.xlsx`, an `answers.md`, an optional `run-log.md` |
| Optional inputs | Client notes, sample WBS, evaluation rubric — enrich later deliverables when present, silently no-op when absent | Discovered by Glob against a fixed convention (sibling files / `inputs/` folder), never required |

## Recommended Project Structure

```
.claude/skills/analyze-rfp/
├── SKILL.md                       # orchestrator: frontmatter + the fixed loop + navigation to the files below
├── deliverables/
│   ├── 01-understanding.md        # what/why, functional & non-functional reqs, constraints
│   ├── 02-questions.md            # prioritized clarification questions + reason each matters
│   ├── 03-diagrams.md             # context/data-flow/deployment Mermaid diagrams
│   ├── 04-wbs.md                  # WBS reasoning: produce structured task/effort/confidence JSON
│   ├── 05-risks.md                # risk register: likelihood/impact/mitigation
│   └── 06-team.md                 # roles/seniority/FTE, consistent with WBS + diagrams
├── reference/
│   ├── grounding.md                # the tagging + skeptical self-check checklist (shared, one copy)
│   └── discovery.md                 # where/how to look for optional inputs, and the run-folder layout
├── templates/
│   └── wbs_columns_default.json    # fallback column layout used when no sample WBS is supplied
└── scripts/
    ├── write_wbs.py                 # JSON -> formatted .xlsx (openpyxl); no reasoning
    └── init_run.py                  # creates rfp-runs/<slug>-<date>/ and subfolders

rfp-runs/                           # OUTSIDE .claude/, one folder per RFP, this is the run state
└── <slug>-<YYYYMMDD>/
    ├── 00-rfp-source.md            # cached notes on which PDF/pages were read, for resumability
    ├── 01-understanding.md
    ├── 02-questions.md
    ├── 02-answers.md               # user-pasted answers — the special mid-run input file
    ├── 03-diagrams.md
    ├── 04-wbs-data.json            # structured data Claude produced, fed to the script
    ├── 04-wbs.xlsx                 # plumbing output
    ├── 05-risks.md
    ├── 06-team.md
    └── run-log.md                  # timestamps + revise/redo history (optional but cheap)
```

### Structure Rationale

- **`deliverables/` as separate files, not one long SKILL.md:** Skills stay resident in context for the rest of the session once invoked, so a single 800-line SKILL.md is a permanent token tax. Splitting per-deliverable instructions into small files that SKILL.md references (and Claude reads on demand with the Read tool, one at a time) keeps the orchestrator lean and each step's instructions focused. Official guidance: keep `SKILL.md` under ~500 lines and move detail to supporting files.
- **`reference/grounding.md` as one shared file:** The tagging discipline and skeptical self-check are identical across all six deliverables. Writing them once and having every deliverable step invoke the same checklist avoids drift (if the rule changes, it changes in one place) and keeps each deliverable file short.
- **`scripts/` colocated with the skill, referenced via `${CLAUDE_SKILL_DIR}`:** Claude Code substitutes this to the skill's own directory regardless of where the skill is installed (project vs. personal) or what the working directory is, so `Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/write_wbs.py ...)` is portable and works the same for the "next RFP" without path edits.
- **`rfp-runs/` lives outside `.claude/`:** it's user output, not tool configuration — keeping it separate makes the per-run folder trivially the reusable unit (git-ignorable, shareable, or deletable per engagement) independent of the skill definition itself.
- **`templates/wbs_columns_default.json` as a real file, not inline logic:** the "default column layout" requirement is a data question, not a reasoning question — storing it as data keeps the plumbing script trivial and lets a future engagement swap in a different default without touching code.

## Architectural Patterns

### Pattern 1: Disk-as-state-machine (no DB, no reliance on conversation memory)

**What:** Every checkpoint's approved output is written to a file in the run folder *before* moving to the next step. Each subsequent deliverable step re-reads the specific prior files it needs (via the Read tool) rather than trusting that the content is still "in context."
**When to use:** Any multi-step, pausable Claude Code workflow, especially ones long enough to risk context compaction, or that a user might resume in a new session.
**Trade-offs:** Slightly more I/O and explicit file-naming discipline up front; in exchange the workflow is resumable, auditable (you can literally read what informed deliverable 6), and immune to the model "forgetting" an early deliverable after many turns.

**Example (structure of the persist step, described in SKILL.md):**
```markdown
After the user approves a deliverable:
1. Write the approved content to `rfp-runs/<run>/NN-name.md` (overwrite if this is a redo).
2. Append one line to `run-log.md`: `NN-name approved at <timestamp> (revision count: X)`.
3. Only then proceed to the next deliverable's instructions.
```

### Pattern 2: Checkpoint loop = draft → self-check → display → approve/revise/redo

**What:** Every deliverable follows the identical four-beat loop: (1) draft using disk state as input, (2) run the shared grounding/self-check pass silently against the draft, (3) show the (corrected) draft to the user with a short "approve / revise / redo" prompt, (4) branch — approve persists and advances, revise asks what to change and redrafts in place, redo restarts the deliverable from scratch using the same inputs.
**When to use:** Any deliverable-producing step in this workflow. Keep the loop identical across all six deliverables so the user learns it once.
**Trade-offs:** Uniformity costs a little flexibility (some deliverables might want a lighter check), but for a 4-hour build the consistency is what makes six deliverables cheap to add — deliverable 5 and 6 are near-copies of deliverable 1's control flow with different content instructions.

**Example (SKILL.md excerpt):**
```markdown
## Step loop (applies to every deliverable)
1. Read: rfp-runs/<run>/00-rfp-source.md + any earlier approved deliverables + 02-answers.md (once it exists) + optional inputs.
2. Draft the deliverable per deliverables/NN-name.md.
3. Apply reference/grounding.md self-check before showing anything.
4. Display the draft. Ask: "Approve, revise, or redo?"
5. Approve -> persist to disk, continue. Revise -> ask what to change, redraft, return to step 3. Redo -> discard draft, return to step 2.
```

### Pattern 3: Special pause with a state-mutating side-channel (clarification answers)

**What:** After deliverable 2 (questions) is approved, the loop diverges: instead of immediately continuing, the skill explicitly stops and asks the user to paste answers back in. Those answers are written verbatim to `02-answers.md` and from that point on are treated as first-class RFP-adjacent input — every later deliverable's "read prior state" step includes this file.
**When to use:** Any workflow where a later step needs information that literally does not exist until a human supplies it mid-run.
**Trade-offs:** This is the one place state flows *into* the run from outside the RFP; the grounding tagging discipline must extend to it (an answer becomes a *client-confirmed* fact, distinct from "RFP-sourced" and from "assumption" — treat it as a third, equally-cited category rather than silently merging it into "RFP-sourced").

### Pattern 4: Reasoning/plumbing boundary via structured intermediate files

**What:** For the one deliverable with a binary output (the Excel WBS), Claude does not shell out mid-thought. It first writes its finished, reasoned-about WBS as a plain JSON file (`04-wbs-data.json`) — tasks, effort, confidence, matching either the sample WBS's columns or the default template — then invokes the plumbing script once, non-interactively, to render that JSON into formatted `.xlsx`. The script's contract is "valid JSON in, formatted file out," nothing else.
**When to use:** Any time a deliverable's *content* must be produced in-session but its *format* requires a library the LLM can't emit directly (binary spreadsheet formatting, styled cells, column widths).
**Trade-offs:** Slightly more ceremony than asking Claude to "write the Excel file," but it hard-enforces the constraint that shipped code never reasons — the script can be unit-tested standalone with a fixture JSON, independent of any LLM behavior, which also makes it the easiest thing to build and verify first.

**Example invocation from SKILL.md:**
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/write_wbs.py \
  --data rfp-runs/<run>/04-wbs-data.json \
  --columns <sample-wbs-path-if-found|templates/wbs_columns_default.json> \
  --out rfp-runs/<run>/04-wbs.xlsx
```

### Pattern 5: Self-check as a gate, not a display step

**What:** The skeptical self-check (unsourced-claim scan, cross-deliverable contradiction scan, optional rubric grading) runs *before* the draft is shown, as an internal pass over the same draft — not a separate deliverable and not something the user watches happen turn-by-turn. If it finds problems, Claude fixes them and re-checks before displaying, rather than showing a flawed draft and asking the user to catch it.
**When to use:** Any step where "grounded, non-hallucinated output" is a hard requirement, per this project's constraints.
**Trade-offs:** Adds one internal pass per deliverable (cost in tokens/time), which is exactly the point — it is cheaper to catch an invented client fact before display than to have a human review process do it.

## Data Flow

### Primary Flow

```
RFP PDF (Read tool, native)
    ↓
00-rfp-source.md (cached: which file/pages were read — resumability aid)
    ↓
01-understanding.md  (self-check: grounding tags) ──approve──┐
    ↓                                                         │
02-questions.md (self-check) ──approve──> SPECIAL PAUSE       │
    ↓ (user pastes answers)                                   │
02-answers.md  ═══════════════════════════════════════════════╪══ read by every step below
    ↓                                                          │
03-diagrams.md (reads 01 + answers)                            │
    ↓                                                          │
04-wbs-data.json (reads 01+03+answers, + optional sample-wbs.xlsx columns)
    ↓ [plumbing: write_wbs.py]
04-wbs.xlsx
    ↓
05-risks.md (reads 01+03+04-wbs-data.json+answers)
    ↓
06-team.md (reads 03+04-wbs-data.json+05, must stay consistent with WBS & architecture)
```

### Optional-Input Injection

```
client-notes.*  ──┐
sample-wbs.xlsx ──┼── discovered once at Step 0 (Glob), path recorded in run-log.md,
rubric.*        ──┘   then referenced by name from any deliverable/self-check step that needs it
                       (client-notes → deliverable 1 context; sample-wbs → deliverable 4 columns;
                        rubric → self-check grading criterion for every deliverable)
```

### Key Data Flows

1. **RFP text never gets re-parsed:** the PDF is read once (native Read tool) at Step 0; `00-rfp-source.md` records what was read (file, page ranges if the doc was long) so later steps re-derive understanding from `01-understanding.md` rather than re-reading the raw PDF, keeping later steps cheap and consistent.
2. **Answers propagate one-directionally forward:** `02-answers.md` is written once (at the special pause) and only ever *read* afterward — no later deliverable is allowed to mutate it — so it behaves like an append-only fact source, mirroring how the RFP itself is treated.
3. **Structured data forks from narrative deliverables exactly once:** every deliverable is markdown except the WBS step, which must additionally emit `04-wbs-data.json` purely so the plumbing script has something machine-readable to consume; nothing else in the pipeline needs a non-markdown intermediate.
4. **Optional inputs are additive, never blocking:** if `client-notes`, `sample-wbs.xlsx`, or `rubric` are absent, the corresponding deliverable/self-check step falls back to a documented default and states the assumption explicitly — the pipeline shape never branches structurally on their presence, only the content does.

## Scaling Considerations

Reframed for this project's actual scale axis (not concurrent users, but run size / reuse):

| Scale | Architecture Adjustments |
|-------|--------------------------|
| One short RFP (a few pages) | Whole pipeline as designed; PDF read in one shot, all six deliverables in one sitting |
| One long/table-heavy RFP (50+ pages) | Read the PDF in page ranges (native Read tool supports offsets); record which ranges were read in `00-rfp-source.md` so a revise/redo can target the right section without re-reading everything |
| Many RFPs over time (reuse, not this milestone) | Already supported for free by the "one run folder per RFP" convention — no code changes needed, only `rfp-runs/<new-slug>-<date>/` is created; if this ever needs cross-run comparison, that is a new capability (out of scope), not a scaling fix to this architecture |

### Scaling Priorities

1. **First bottleneck: long-PDF context cost.** A very long RFP read in one native `Read` call can consume a large fraction of context before any deliverable work starts. Mitigate by chunked/page-ranged reads driven by the discovery step (check page count first, then decide single-shot vs. ranged reads), and by treating `01-understanding.md` as the durable digest so later steps stop re-reading the source PDF at all.
2. **Second bottleneck: SKILL.md size creep.** As deliverable instructions and self-check rules accumulate detail over iterations, resist inlining everything into `SKILL.md` — keep pushing detail into `deliverables/*.md` and `reference/*.md`, which only load into context when actually invoked/read.

## Anti-Patterns

### Anti-Pattern 1: Letting plumbing scripts "help" with reasoning

**What people do:** Write a Python helper that also summarizes, classifies, or scores content (e.g., a script that scans the WBS JSON and "suggests" risk items) because it's convenient once you're already scripting.
**Why it's wrong:** Violates the hard constraint that shipped code must never call/emulate an LLM's reasoning role, and creates a second, untracked place where grounding/tagging discipline could be silently bypassed.
**Do this instead:** Scripts take fully-reasoned, already-tagged content or structured data and only format/serialize/save it. If a script needs to "decide" anything beyond formatting, that decision belongs in a deliverable instruction file for Claude to do in-session.

### Anti-Pattern 2: Treating the conversation as the source of truth

**What people do:** Skip persisting a deliverable to disk immediately after approval, assuming "it's still in context" for the next step, especially under time pressure during a 4-hour build.
**Why it's wrong:** Long sessions with six checkpoints plus revise/redo cycles are exactly the scenario where context compaction, session interruption, or simply model attention drift causes an earlier "approved" fact to be misremembered or dropped — breaking cross-deliverable consistency, which is an explicit project requirement.
**Do this instead:** Persist to the run folder the moment something is approved, and make every later step's first instruction "read the specific files you need from disk," not "recall what was decided earlier."

### Anti-Pattern 3: One giant orchestrator file with all six deliverables inlined

**What people do:** Put all deliverable instructions, the self-check checklist, and the plumbing invocation directly inside `SKILL.md` because it's the only file "wired up" to the slash command.
**Why it's wrong:** Skill content stays resident in context for the rest of the session once invoked; a 500+ line monolith taxes every subsequent turn even for deliverables not yet reached, and makes revising one deliverable's instructions risk touching unrelated ones.
**Do this instead:** `SKILL.md` stays a short navigator (frontmatter + the fixed loop description + pointers), and Claude reads each `deliverables/NN-*.md` file only when it starts that step.

### Anti-Pattern 4: Discovering optional inputs implicitly / ad hoc

**What people do:** Leave "check for a client-notes file" as a vague instruction Claude interprets fresh each run, risking a different search pattern (or none) on the next RFP.
**Why it's wrong:** Breaks the "reusable for the next RFP with no code rewrite" requirement in spirit — if discovery behavior isn't a fixed, documented convention, it isn't actually reliable or reusable, just accidentally-consistent.
**Do this instead:** Write the discovery rule once as data/procedure in `reference/discovery.md` (fixed glob patterns + fixed search locations + fixed precedence), so it behaves identically on RFP #1 and RFP #50.

### Anti-Pattern 5: Letting the skill reach for external/web tools

**What people do:** Leave general-purpose tools (web search/fetch) available to the skill "just in case," so Claude fills a gap in the RFP with something it found online.
**Why it's wrong:** Directly undermines the grounding requirement — every claim must be RFP-sourced or a flagged assumption; content quietly sourced from the web is neither, and is easy to mis-tag as one of the two.
**Do this instead:** Scope `allowed-tools`/`disallowed-tools` in the skill frontmatter to exactly what's needed (Read, Write, Glob, and `Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/*.py *)`), explicitly excluding web-fetching tools while this skill is active.

## Integration Points

### External Services

None. This is a fully local, in-session workflow by hard constraint — no LLM API, no external service calls, no network dependency for the plumbing scripts.

### Internal Boundaries

| Boundary | Communication | Notes |
|----------|---------------|-------|
| SKILL.md ↔ deliverable instruction files | Claude reads the file via the Read tool when a step begins | Keeps orchestrator small; each file is independently editable |
| Claude reasoning ↔ plumbing script | One `Bash(python3 ...)` call per invocation, JSON/file-path args in, file(s) out, exit code as the only "return value" | No stdin dialogue, no retries with reasoning inside the script; if the script fails, Claude reports the error and can redo the JSON, not patch the script's logic at runtime |
| Deliverable step ↔ on-disk run folder | Read tool (input) / Write tool (output), plain files, human-readable except the one `.xlsx` and its `.json` source | This is the only "state layer" in the system — no in-memory-only state is trusted to survive a step boundary |
| Skill ↔ optional inputs | Glob against a fixed convention (documented in `reference/discovery.md`), then Read | Absence is a normal, expected outcome, not an error |

## Suggested Build Order (thin end-to-end path, ~4 hours)

1. **Skeleton + Deliverable 1, no self-check, no pause polish (30–45 min).** `SKILL.md` frontmatter, argument parsing (RFP path required, output dir optional), run-folder creation, native PDF read, produce and persist `01-understanding.md`, display it, stop. Proves the thinnest possible vertical slice: PDF in, one grounded-looking artifact out, on disk. Do this before anything else — it validates the whole invocation and file-layout approach cheaply.
2. **Generic checkpoint loop + Deliverable 2 + the special answers pause (30 min).** Implement approve/revise/redo once, generically, and immediately reuse it for deliverable 1 retroactively. Add the answers-paste pause and persist `02-answers.md`. This is the highest-value step to get right early because every other deliverable copies this exact loop.
3. **Grounding/self-check reference file, wired into steps 1–2 (20–30 min).** Extract the tagging + skeptical-check rules into `reference/grounding.md`, reference it from the existing two deliverables before their "display" step. Cheaper to retrofit onto two deliverables now than onto six later.
4. **De-risk the Excel plumbing in isolation (30–45 min), in parallel conceptually with step 5.** Write `scripts/write_wbs.py` and test it standalone against a hand-written fixture `04-wbs-data.json` and the default column template — before wiring it into any Claude-driven deliverable. This is the only non-text output and the only "real code," so validating it independently of the LLM flow removes the biggest risk from the critical path early.
5. **Deliverable 3 (diagrams) then Deliverable 4 (WBS) wired to the script (45–60 min).** Diagrams are pure markdown/Mermaid — same pattern as 1/2, no plumbing, quick. WBS reuses the loop but adds "emit `04-wbs-data.json`, then invoke the script, then display a summary of the resulting file" before the approve/revise/redo prompt.
6. **Deliverables 5 and 6 (30 min).** Near-identical copies of the established pattern with different content instructions; the main new content is the "must stay consistent with WBS/architecture" cross-check, which the shared `reference/grounding.md` already supports.
7. **Optional-input discovery + polish (remaining time, 20–30 min).** `reference/discovery.md` fixed glob conventions for client notes / sample WBS / rubric; wire rubric-aware grading into the self-check; add `run-log.md` if time allows. This is correctly last because every deliverable already has a documented, safe fallback for these inputs being absent — discovery is pure enhancement, not a dependency of the core loop.

**Dependency shape:** step 2 (checkpoint loop) is the load-bearing component every later deliverable depends on — build and stabilize it second, right after proving the PDF-in/file-out path. Step 4 (Excel plumbing) is the only component with real implementation risk (a library, not a prompt) and has no dependency on the checkpoint loop, so it can be built and tested standalone at any point once the run-folder layout (step 1) exists — do not leave it until the end.

## Sources

- [Extend Claude with skills — Claude Code Docs](https://code.claude.com/docs/en/skills) — HIGH confidence, official first-party documentation, fetched and verified directly (frontmatter fields, `${CLAUDE_SKILL_DIR}`/`${CLAUDE_PROJECT_DIR}` substitutions, `.claude/commands/` legacy vs `.claude/skills/` recommended format, supporting-files pattern, 500-line guidance, skill content lifecycle/context retention).
- [Slash Commands in the SDK — Claude Code Docs](https://code.claude.com/docs/en/agent-sdk/slash-commands) — supporting reference for `$ARGUMENTS`/argument-hint conventions surfaced during search.
- Project constraints synthesized from `.planning/PROJECT.md` (hard constraints: in-session-only reasoning, no LLM calls in shipped code, no DB/vector/graph, native PDF read, `openpyxl` for the one Excel output, ~4h build, six ordered deliverables with pause-and-approve, special pause for clarification answers, grounding/tagging + skeptical self-check, optional client-notes/sample-WBS/rubric inputs, one-RFP-per-run reuse).

---
*Architecture research for: Claude-Code-native checkpointed RFP analysis workflow*
*Researched: 2026-07-08*
