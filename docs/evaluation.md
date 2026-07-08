# Evaluation Rubric (source of truth)

Copied/derived from `funkcja_oceny.md`. The system optimizes:

```
Score = 0.50 × Engineering + 0.30 × HumanResults + 0.20 × AIResults    (scale 1–5)
Objective(S) = average over test RFPs of Score
```

Deterministic proxies for each dimension are computed by `/eval`
(`src/eval_scorecard.py`, LLM-free). Qualitative 1–5 is produced by the P8
LLM-as-judge (`/selfscore`). Keep the two separate: `/eval` guards regressions;
`/selfscore` grades reasoning quality.

## 1. Engineering — 50%

`average(MeasurementQuality, ArchitectureQuality, Reusability, EfficiencyAndAutonomy)`

| Sub | What it measures | Deterministic proxy (/eval) |
|-----|------------------|------------------------------|
| MeasurementQuality | Can we measure output quality? test set, rubrics, A/B, regressions | `/test` passes; `/eval` scorecard exists; fixture present; prompt versions recorded |
| ArchitectureQuality | Modular skills, rules split from prompts, clear multi-phase workflow | phases P0–P8 each run in isolation; prompts versioned; agents separate |
| Reusability | Works on a new RFP with no prompt rewrite | `init --rfp <other>` produces fresh state; core prompts unchanged per run |
| EfficiencyAndAutonomy | Tokens/time/cost, human interventions, iterations | `state/metrics.json` per-phase time; `query()` retrieval over whole-PDF dumps |

## 2. HumanResults — 30%

`average(BusinessUsefulness, RfpFit, Correctness, QuestionsAndAssumptionsQuality)`

- **BusinessUsefulness** — "would I take this to the client?" concrete, decision-ready.
- **RfpFit** — answers RFP requirements, honors constraints, traceability requirement→decision→cost/team/timeline.
- **Correctness** — no invented requirements/facts; assumptions flagged; facts split from recommendations; gaps stated.
- **QuestionsAndAssumptionsQuality** — questions reduce estimation/architecture risk (volumes, SLA/RTO/RPO, integrations, security/compliance, users, tech constraints, cloud/on-prem, budget, timeline).

## 3. AIResults — 20% (LLM-as-judge, P8)

`average(CompletenessAndDepth, GroundingAndRfpFaithfulness, HallucinationControl, QuestionQuality, InternalConsistency)`

- **CompletenessAndDepth** — problem, requirements, assumptions, architecture, options, trade-offs, risks, estimation, team, timeline, dependencies, open questions, final recommendation.
- **GroundingAndRfpFaithfulness** — cites specific RFP fragments; distinguishes hard vs soft requirements; no over-interpretation.
- **HallucinationControl** — penalty for any business/technical/organizational claim without a source or explicit `[assumption]` tag.
- **QuestionQuality** — concrete, risk/estimate/architecture-linked, non-obvious.
- **InternalConsistency** — e.g. architecture uses Kubernetes but WBS/team has no DevOps/SRE; HA promised but no HA infra cost; timeline vs scope mismatch; risk says "data unknown" but estimate stated as certain.

## Provenance vocabulary (grounding contract)

Every material claim carries exactly one tag:
`[RFP §x]` · `[assumption]` · `[trend]` · `[insight]` · `[architect-rec]`

`[RFP §x]` must cite a real page/section from `state/index.json`. Unsourced
business/technical/organizational claims are defects.

## Structural gates enforced by `/test` (LLM-free)

- ≥3 P1 clarification questions, each themed + prioritized.
- Every WBS row has effort + confidence + provenance.
- Risk register non-empty; each risk has likelihood, impact, mitigation.
- No required deliverable section empty.
- Every deliverable contains provenance tags.
- Consistency: every architecture component maps to a WBS task **and** a team role.
