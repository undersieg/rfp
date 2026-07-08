# RFP Analyzer

## What This Is

A reusable Claude Code project that reads an RFP (Request for Proposal) PDF and produces the early deliverables a solution architect needs to respond to it. The user — a delivery or pre-sales team member, not a developer — drops in a PDF, runs a single slash command (`/analyze-rfp`), and the tool first builds a knowledge graph of the RFP with graphify, then works through six deliverables in order, pausing after each to let the user approve, revise, or redo it. All reasoning happens inside Claude Code in-session (graphify included — it extracts via in-session subagents, no API keys); the only code written is thin plumbing (writing an Excel file, saving outputs).

## Core Value

A pre-sales team member can point the tool at one RFP PDF and get grounded, non-hallucinated, client-ready early deliverables — with every claim marked as RFP-sourced or an assumption — without writing or configuring anything.

## Requirements

### Validated

(None yet — ship to validate)

### Active

- [ ] Run end-to-end from a single slash command (`/analyze-rfp`) pointed at an RFP PDF, with minimal setup
- [ ] As the mandatory first step, build a knowledge graph of the RFP with graphify (hard dependency); ground all deliverables on it via `query`/`path`/`explain` and its EXTRACTED/INFERRED/AMBIGUOUS audit trail
- [ ] Read the RFP PDF using Claude Code's native Read tool (no PDF-parsing dependency), complementing the graph for full-text quoting
- [ ] Produce Deliverable 1 — Understanding summary: what the client wants, plus functional/non-functional requirements and constraints
- [ ] Produce Deliverable 2 — Clarification questions: prioritized, each with a short reason it matters
- [ ] Pause after clarification questions and let the user paste in answers, which feed all later deliverables (the main input loop)
- [ ] Produce Deliverable 3 — Diagrams: a few Mermaid diagrams of the proposed solution (context, data flow, deployment)
- [ ] Produce Deliverable 4 — Work-breakdown structure: an Excel file with tasks, effort estimates, and confidence; copy a sample WBS's column layout if provided, else a sensible default
- [ ] Produce Deliverable 5 — Risk register: top risks with likelihood, impact, and mitigation
- [ ] Produce Deliverable 6 — Team allocation: roles, seniority, and rough FTE, consistent with the WBS and the proposed architecture
- [ ] Pause after each deliverable for approve / revise / redo before moving on
- [ ] Tag every statement in every deliverable as RFP-sourced or an assumption; never invent requirements or client facts; state missing information rather than guessing silently
- [ ] Run a skeptical self-check before showing each deliverable — flag/fix unsourced claims and contradictions with earlier steps
- [ ] When an evaluation rubric file is present in the project, grade each deliverable against it during the self-check; fall back to grounding + consistency checks when absent
- [ ] Pick up optional inputs if present: a client-notes file (extra context) and a sample WBS spreadsheet (match its columns)
- [ ] Reusable for the next RFP with no code rewrite

### Out of Scope

- External LLM API calls / API keys — all reasoning is Claude Code in-session; any project code must never call an LLM. graphify runs in its keyless mode (in-session subagent extraction); `GEMINI_API_KEY`/`GOOGLE_API_KEY` must not be relied upon
- External graph databases (Neo4j, FalkorDB), vector search, embeddings, and any separate database — not used; graphify's local `graphify-out/graph.json` is the only graph store, and one RFP per run needs nothing more
- Heavy frameworks / elaborate orchestration libraries (LangChain, agent frameworks) — simplicity and reliability outrank sophistication (graphify is the one deliberate exception, chosen for grounded traceability)
- Later-stage proposal artifacts (pricing models, full proposal document, contracts) — this covers the *early* SA deliverables only
- Multi-RFP batch processing / persistence across runs — one RFP per run

## Context

- **Runtime environment:** Runs entirely inside a Claude Code session. Claude Code does all analysis and reasoning; there is no separate model server and no API key.
- **Code role:** Any code the project ships is plumbing only — writing the Excel WBS (via `openpyxl`), saving deliverable files, and light orchestration. It must never call an LLM.
- **PDF ingestion:** Uses Claude Code's built-in Read tool for the PDF (native), avoiding any PDF-parsing dependency. For long or table-heavy RFPs this may need page-range reads.
- **Knowledge graph (graphify):** The mandatory first step runs graphify (`/graphify <rfp>`) to build a persistent local knowledge graph (`graphify-out/`) of the RFP's entities and relationships. graphify self-installs (`graphifyy` via uv/pipx/pip) and, with no Gemini/Google key set, does its semantic extraction through Claude Code in-session subagents — so it adds a dependency but no external LLM/API-key dependence. Its `source_location` citations and EXTRACTED/INFERRED/AMBIGUOUS audit trail directly support the grounding discipline; deliverables use `graphify query`/`path`/`explain`. It is a hard dependency: if graphify is unavailable, fails, or yields an empty graph, the run stops with a clear error.
- **Interaction model:** Mostly autonomous but checkpointed — the tool does the work, then pauses after each deliverable (approve / revise / redo). The clarification-questions step is a special pause where the user pastes answers back in to inform later deliverables.
- **Cross-deliverable consistency matters:** deliverables must not contradict each other (e.g., don't propose Kubernetes and then omit DevOps from the team plan).
- **Reference material the user provides:** the RFP PDF (required input); optionally a client-notes file and a sample WBS spreadsheet; and an evaluation rubric describing how output is scored.

## Constraints

- **Runtime**: All reasoning in-session via Claude Code — no external LLM API, no API keys — because the project must run with almost no setup and no credentials.
- **Tech stack**: Minimal — Python plumbing with `openpyxl` for Excel; native Read tool for PDF; graphify (`graphifyy`) for the knowledge graph, run keyless (in-session extraction); no DB, no vector search, no other heavy deps — because simplicity and reliability are the top-priority quality bar, and graphify is the one deliberate exception for grounded traceability.
- **Timeline**: Built and demoable in ~4 hours — favor a thin end-to-end path over any one elaborate feature.
- **Correctness**: Grounded output only — every claim tagged RFP-sourced or assumption, no hallucinated client facts, missing info stated explicitly.
- **Reusability**: Must handle the next RFP with no rewrite — invocation and outputs are parameterized per run.

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Slash-command invocation (`/analyze-rfp`) | Deterministic, repeatable, easiest for a non-developer to run the same way every time; reusable for the next RFP without changes | — Pending |
| graphify as mandatory first step (hard dependency) | Builds a knowledge graph whose `source_location` citations + EXTRACTED/INFERRED/AMBIGUOUS audit trail strengthen the grounding/no-hallucination goal; keyless in-session extraction honors the no-external-LLM rule. Deliberately overrides the original "no knowledge-graph engine" simplicity exclusion | — Pending |
| Claude native Read tool for PDF (no parser lib) | Keeps ingestion dependency-free and provides full text for accurate quoting alongside the graph; aligns with "keep it simple" | — Pending |
| Excel via `openpyxl` (Python plumbing) | Standard, lightweight library for the one required binary output; no LLM involvement | — Pending |
| Self-check grades against rubric file when present | Makes output optimize for exactly how it will be judged; harmless no-op when the file is absent | — Pending |
| Deliverables as separate files in a per-run output folder | Keeps each checkpoint reviewable in isolation and supports one-RFP-per-run reuse | — Pending |
| Six deliverables in fixed order with a pause after each | Matches the SA response workflow; the questions step is the primary human-input loop | — Pending |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd-transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `/gsd-complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-07-08 after initialization*
