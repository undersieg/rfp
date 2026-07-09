# P8 — Self-Score (LLM-as-judge + deterministic /eval)

Scores the finished bundle against `docs/evaluation.md`
(`Score = 0.50·Engineering + 0.30·HumanResults + 0.20·AIResults`, scale 1–5).
Two independent measures are kept separate per the rubric: the **deterministic `/eval` scorecard** (LLM-free regression guard, `state/scorecard.json`) and the **LLM-as-judge** (qualitative AIResults, demanding grader).

## Headline

| Measure | Score |
|---------|:-----:|
| Deterministic `/eval` total (structural proxies) | **5.00 / 5** |
| **Honest blended total** (Eng 5.0 det · Human ~4.8 tempered · **AI 4.6 judge**) | **≈ 4.9 / 5** |

The deterministic proxies are maxed (all structural gates pass); the blended figure uses the **LLM-judge's qualitative AIResults (4.6)** and a slightly tempered HumanResults for the two honestly-open items, so it is the number to trust.

## 1. AIResults — LLM-as-judge (20%) → **4.6 / 5**

| Dimension | Score | Justification (evidence) |
|-----------|:-----:|--------------------------|
| CompletenessAndDepth | **5** | All 13 rubric elements present & deep: problem (arch §1), requirements (00_requirements FR/NFR/C), assumptions (ledger + A-P4-01..04), architecture + 3 diagrams, options + trade-offs (§2/§5), 19-risk register, 31-row WBS, 11-role team, phasing (§8), dependencies, open items (OI-1..8), final recommendation. |
| GroundingAndRfpFaithfulness | **5** | 10/10 spot-checked `[RFP §…]` citations verified against `state/index.json`; hard/soft split by modal-verb rule; over-interpretation self-labelled (R-12 "SLA is our label", R-07 "PCI not named"). |
| HallucinationControl | **5** | Per-claim provenance in the correct vocabulary; no fabricated client fact; comparative/derived judgement now carries `[architect-rec]`. |
| QuestionQuality | **4** | Core Q-01..Q-18 concrete, themed, prioritized (8 P1), each tied to an RFP gap + a P2 risk. Capped by the user-appended untranslated supplementary block (see note). |
| InternalConsistency | **4** | Numbers reconcile to the unit (MVP 965 / Phase 2 170 / Rollup 1417 high-end); every component → WBS → role; HA/DR consistent. Capped by three logged tensions: FR-25 delegation, ERONE-vs-CMO card mastership, volume figures. |

All three InternalConsistency tensions and the two provenance soft-spots were **addressed after the judge pass** (below); the residual (FR-25 deferral, ERONE-card) require client confirmation and are logged, not hidden.

## 2. HumanResults (30%) — deterministic proxy 5.00; tempered ~4.8

- **BusinessUsefulness 5** — decision-ready; CS single-login and wallet accumulation/cross-sell (the Sachbezug driver) are treated as the point, not box-ticked.
- **RfpFit ~4.5** — answers requirements and honors constraints with end-to-end traceability, **except** the §4.4.V commercial/cost breakdown (daily rates, MVP-cost-by-sprint, extranet split) which is out of this pipeline's scope (OI-1) — the WBS/team give the effort basis a commercial deliverable would price.
- **Correctness 5** — no invented facts; assumptions flagged; facts split from recommendations; gaps stated.
- **QuestionsAndAssumptions 5** — 8 P1 questions across all key risk topics; unanswered-P1 → assumption machinery in place (none triggered — all answered).

## 3. Engineering (50%) — deterministic 5.00

MeasurementQuality 5 (9/9 plumbing tests pass; `/eval` scorecard + fixtures; versioned prompts), ArchitectureQuality 5 (P0–P8 isolated phases; rules split from prompts; 6 subagent viewpoints), Reusability 5 (`init --rfp <other>` produces fresh state; prompts unchanged per run), EfficiencyAndAutonomy 5 (`state/metrics.json` per-phase timing; BM25 `query()` retrieval, no whole-PDF dumps).

## Deterministic `/eval` scorecard (regression guard)
`TOTAL 5.00` — Engineering 5.00 · Human 5.00 · AI 5.00. Signals: 8 deliverables, 249 provenance tags, 160 RFP citations, 15 P1 markers, 11 question topics, 12/12 detected components mapped. No regression vs the prior recorded run.

## Fixes applied after the judge pass (to raise real quality)
1. **Volume reconciliation** (judge fix #3) — architecture §7 now states 15/30 rps is the infra-sizing target, not derived from 1000 users × 1 benefit/week; discrepancy flagged (R-03/OI-8), not ignored.
2. **FR-25 delegation** (judge fix #1) — §8 now explicitly *defers with justification*: MVP admin+user, a delegated client-admin role in Phase 2 (not silently dropped).
3. **Inline provenance** (judge fix #5) — the Angular-vs-React table and FTE↔MD derivations now carry `[architect-rec]`.

## Top remaining fixes (to reach 5.0 qualitative)
1. **ERONE-vs-CMO card mastership** (OI-4) — the client gave conflicting answers; needs client sign-off, not a unilateral pick. **[needs client]**
2. **Commercial/cost deliverable** (OI-1) — add daily-rate card + MVP-cost-by-sprint + Azure run-cost to fully answer RFP §4.4.V. **[out of current pipeline scope]**
3. **Clean up the user-appended question block** in `01_questions.md` ("More questionns from Units", Polish) — translate/tag/dedupe or fold into Q-01..Q-18. **[left intact — user-added content; awaiting user direction]**
4. **Split the Sprint-0 W01 line** into per-dependency items + a schedule buffer (OI-2) so the client-gated critical path is explicit.

_Bundle assembled and scored. Deterministic gate green (5.00); qualitative AIResults 4.6 (judge), blended ≈ 4.9/5. Residual gaps are client-dependent or explicitly out of scope, and all are logged in `07_consistency.md` (OI-1..8)._
