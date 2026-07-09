# Grounding Discipline (shared by every phase)

Every phase reads this first. It is the anti-hallucination contract the whole
system is graded on (docs/evaluation.md → Correctness, GroundingAndRfpFaithfulness,
HallucinationControl).

## Provenance vocabulary — every material claim carries exactly ONE tag

| Tag | Use for |
|-----|---------|
| `[RFP §<section> p.<n>]` | A fact stated in the RFP. Must cite a real section/page from `state/index.json` (get it from `src.retrieval`). |
| `[assumption]` | Something not in the RFP that we assume to proceed. Must be recorded in `state/run.json` assumptions and surfaced. |
| `[trend]` | A market/industry trend from `input/context/`. |
| `[insight]` | A client/domain insight from `input/context/`. |
| `[architect-rec]` | A recommendation that is our professional judgement, not an RFP fact. |

An unsourced business, technical, or organizational claim is a **defect**.

## Graph audit → provenance

The knowledge graph carries an honest audit trail; let it drive the tag:

- Graph node/edge marked **EXTRACTED** (stated in the source) → RFP-sourced
  `[RFP §… p.…]` — confirm the exact span with `src.retrieval` before citing.
- Graph node/edge marked **INFERRED** or **AMBIGUOUS** → treat as `[assumption]`
  (or flag as uncertain). Never present an INFERRED/AMBIGUOUS graph fact as an
  RFP fact. Quote `source_location` from the graph when citing a specific fact.

## Rules

1. **Ground before you write — graph first, then retrieval.** Start on the
   knowledge graph: `graphify query "<question>"` for what-relates-to-what,
   `graphify path "A" "B"` to trace a connection, `graphify explain "X"` for a
   node — cite the graph's `source_location`. Then pull the exact quotable span
   with `.venv/bin/python -m src.retrieval "<question>"` and cite the returned
   `[RFP §… p.…]`. Do not dump the whole PDF into context — query for what you need.
2. **State missing information explicitly.** If the RFP does not say, write
   "Not specified in RFP" and either raise a clarification question (P3) or make
   an explicit `[assumption]`. Never guess silently.
3. **Separate facts from recommendations.** RFP facts get `[RFP §…]`;
   our proposals get `[architect-rec]`.
4. **Assumptions ledger.** Assumptions live in `state/run.json` (`assumptions[]`)
   and are surfaced in `output/00_open_assumptions.md`. An assumption never
   silently becomes a fact.

## Skeptical self-check (run before showing ANY deliverable)

Before a deliverable is shown to the user, re-read it as the Skeptic:
- Every material claim has a valid provenance tag? (fix or demote to `[assumption]`)
- Any `[RFP §…]` citation that the retrieval evidence does not actually support? (fix)
- Any contradiction with an earlier deliverable? (reconcile or log as open item)
- Any number/estimate presented as certain when the RFP data is missing? (add `[assumption]`)

Only after the self-check passes do you present the deliverable and pause for
approve / revise / redo.

## Traceability

Maintain the chain **requirement → architectural decision → cost / team / timeline**
so any WBS line, risk, or role can be traced back to an RFP clause or a tagged
assumption. The consistency phase (P7) verifies this end-to-end.
