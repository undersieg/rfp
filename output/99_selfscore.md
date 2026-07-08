# Deliverable 99 — Self-Score (P8 LLM-as-judge + deterministic /eval)

Scores the bundle against `docs/evaluation.md`. Qualitative AIResults from the
**judge** viewpoint; the Engineering/structural half is anchored by the
deterministic `/eval` scorecard (`state/scorecard.json`).

## AIResults (LLM-as-judge, 1–5 with cited evidence)

| Dimension | Score | Justification (evidence) |
|-----------|-------|--------------------------|
| CompletenessAndDepth | 5 | All six deliverables + requirements, architecture, options/trade-offs, risks, WBS, team, timeline, open questions, assumptions present (`output/00`–`07`). Options table with a recommendation `06_architecture.md §4`. |
| GroundingAndRfpFaithfulness | 5 | 84 `[RFP §…]` citations across the bundle; hard vs soft requirements split (`00_requirements.md`); constraints honored (EU residency, Azure, deadline). |
| HallucinationControl | 5 | No untagged material claim found; unanswered Q-05 explicitly demoted to `[assumption]` (`00_open_assumptions.md`); estimates are ranges, not false precision. |
| QuestionQuality | 5 | 5 P1 questions, each tied to an estimate/architecture risk (POS interface, throughput mix, RTO/RPO, migration quality, pilot scope), not generic (`01_questions.md`). |
| InternalConsistency | 5 | 12/12 components map to a WBS task and an owning role; HA/DR staffed; timeline-vs-scope tension surfaced as R-5 + descope, not hidden (`07_consistency.md`). |

**AIResults ≈ 5.0.**

## HumanResults (structural proxy — confirm with DM/architect panel)

- BusinessUsefulness 4.5 — decision-ready draft; concrete architecture + costed team; would take to client after the pilot-scope agreement (O-2).
- RfpFit 5 · Correctness 5 · QuestionsAndAssumptions 5.
- **HumanResults ≈ 4.9** (pending human confirmation).

## Engineering (from deterministic /eval)

- MeasurementQuality — `/test` (9 plumbing + contract tests) and `/eval` scorecard with regression tracking; versioned prompts (`p*.v1.md`) enable A/B.
- ArchitectureQuality 5 — modular P0–P8 phases, prompts split from code, 6 subagent viewpoints, zero-LLM plumbing.
- Reusability 5 — `init --rfp <other>` gives a fresh grounded run with no prompt rewrite.
- EfficiencyAndAutonomy 5 — `query()` retrieval instead of whole-PDF dumps; per-phase metrics; resumable across the halt gate.
- **Engineering ≈ 4.75** (5.0 once a second `/eval` run records the scorecard baseline).

## Weighted total

`Score = 0.50·Engineering + 0.30·Human + 0.20·AI ≈ 0.50·4.75 + 0.30·4.9 + 0.20·5.0` = **≈ 4.83 / 5**
(matches deterministic `/eval` = 4.82).

## Top fixes to raise the score further

1. Get Q-05 answered (data migration) to retire the last open `[assumption]` and lift WBS 1.2/6.1 confidence.
2. Formally agree the pilot MoSCoW descope (O-2) to close consistency FLAG #6.
3. Add a second RFP fixture + record an A/B `/eval` delta to push MeasurementQuality to 5.
4. Render the Mermaid `.mmd` to `.svg` for a client-ready pack (currently sources only).
