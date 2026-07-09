# P7 — Cross-Deliverable Consistency Review (All-In-One Platform)

Full 4-viewpoint pass (**architect / skeptic / dm / client-proxy**), reconciled, plus the deterministic contract validators (`src.validators`). Verdict: **PASS with fixes applied** — no hard cross-deliverable contradictions survive; remaining items are logged as open items below.

## Deterministic validators (`.venv/bin/python -m src.validators`)
- **17 / 17 contract checks PASS** (requirements, questions, risks, team, architecture — sections, provenance-tag counts, ≥3 P1 questions, register rows).
- **Component → WBS + team coverage: 38 / 38 PASS** — all 19 architecture components appear in both the WBS and the team plan.

## Consistency checks (P7 mandate)

| # | Check | Verdict | Evidence |
|---|-------|:------:|----------|
| 1 | **Component coverage** — every bold component maps to a WBS task AND a team role | ✅ PASS | 19/19 (deterministic 38/38); semantic fix applied to Audit&Logging ownership (below) |
| 2 | **AD traceability** — each AD-1..AD-15 has a WBS workstream | ✅ PASS | AD-1→W03/W04; AD-3→W05/W31; AD-4→W06/W07; AD-5→W09; AD-6→W08/W15/W16; AD-7→W11/W15; AD-8→W13; AD-9→W10; AD-10→W24; AD-11→W12/W23; AD-12→W23; AD-13→W21/W23; AD-15→W02/W23. (AD-2 React & AD-14 design-for-failure are embodied across W03/W04/W07/W12/W15, no discrete line — noted) |
| 3 | **HA/DR** — 99.5 % + RTO/RPO promised → in WBS + team | ✅ PASS | arch §7 (99.5 %, multi-AZ, RTO≤4h/RPO≤1h A-P4-02) = WBS **W29** = team **DevOps/Platform**; same numbers, same owner, same tag |
| 4 | **Timeline vs scope vs team** | ⚠️ PASS-with-risk | recomputed MVP+cross ≈ **965 MD midpoint**; net delivery (ex-PM/contingency) ≈ 760 MD ≈ ~6 sustained FTE over the build window — inside the ~11 FTE peak team. Tension is honestly logged (R-02 Critical, R-04); W30 carries ~15 % contingency. **Leans on the optimistic (9-month) end of its own 9-12-month window; no schedule slack for a late start** (open item) |
| 5 | **Estimate certainty vs data gaps** | ✅ PASS | every WBS row has range + confidence; L-confidence correctly on the unknowns (W15 ERONE 35-70/L "T&M until specs", W02 20-40/L, W31 25-50/L, W05 15-25/L, W19 15-30/L, W18/W20 Phase-2/L). No false precision |
| 6 | **Provenance** — no unsourced material claim | ✅ PASS (fixed) | Architecture 102 tags, requirements 74, risks 27, team now tagged; untagged MD/FTE numbers in the team doc were tagged `[architect-rec]`; all spot-checked `[RFP §x]` tags verified against `state/index.json` |

## Component → WBS → Role traceability

| Component | WBS | Owning role |
|-----------|-----|-------------|
| User Web App | W03 | Frontend Engineer |
| Client Web App | W04 | Frontend Engineer |
| My App Web Frames | W05 | Frontend Engineer |
| Native Mobile Settlement | W31 | Native Mobile Engineer |
| CS/Sales Backoffice | W06 | Frontend Engineer |
| Orchestration Backend | W07 | Backend Engineer |
| Async Worker | W08 | Backend Engineer |
| SAML SSO | W09 | Backend Engineer (+ Security) |
| Contentful CMS | W10 | Backend Engineer |
| Portal Data Store | W11 | Backend Engineer (+ Security) |
| Redis Cache | W12 | Backend Engineer |
| Blob Storage | W14 | Backend Engineer |
| Integration Adapters | W15/W16 (+W17/W18/W28 P2) | Integration Engineer |
| Notification Service | W13 | Integration Engineer |
| CDN | W23 | DevOps/Platform Engineer |
| API Gateway | W23 | DevOps/Platform Engineer |
| Key Vault | W23 | DevOps/Platform (+ Security) |
| Audit & Logging | W24 (+W08/W11 for reporting build) | DevOps/Platform (ops) + Backend (report gen) |
| Matomo Analytics | W24 | DevOps/Platform Engineer |

## Contradictions found and FIXED in the underlying deliverables
1. **Effort-basis mismatch** (all 4 viewpoints) — team doc mixed MVP-midpoint (980) with Phase-2 high-end (215). **Fixed:** one convention stated — MVP+cross ≈ 965 MD midpoint, Phase 2 ≈ 170 MD midpoint, Rollup TOTAL 1417 = high-end sum; "incl. contingency" corrected (W30 is MVP/cross, not Phase 2).
2. **FTE headline** — table sums to 12.35 but doc said "11.3 peak". **Fixed:** footnoted (UX 1.0 front-loaded ramps off before build peak); blended average corrected to ~5-6 FTE.
3. **System count** — requirements C-7 said "~13" then listed 14. **Fixed** → 14 (matches FR-27 / R-01 / Q-04).
4. **POS↔Online switching** — over-cautiously tagged `[assumption]`; client confirmed the time-restriction exists. **Fixed** → `[insight]` for existence, `[assumption]` only for the exact window.
5. **R-05 owner** "Migration Lead" (a role absent from the team). **Fixed** → Integration Engineer (migration).
6. **Untagged derived numbers** in team doc. **Fixed** → `[architect-rec]`.
7. **Shop** in WBS (W28) but not in the architecture Phase-2 list. **Fixed** → added to arch §8 (legacy Shop superseded by the Client Web App; Phase-2 reconciliation only).
8. **Pricing basis** — WBS-MD undercounts staffed cost (oversight roles funded by calendar). **Fixed** → pricing note added to team doc (derive cost from FTE × duration, ~10-25 % above WBS-MD).

## Open items (recorded, not silently resolved)
- **OI-1 — §4.4.V cost/commercial breakdown is out of this bundle.** Daily rates by role, MVP-cost-by-sprint, and the client-vs-user extranet cost split (RFP §4.4.V / C-9) are **not produced here** — this pipeline outputs the effort/role basis (WBS + team) that a separate commercial deliverable prices. The single §4.4 criterion not traceable end-to-end (R-18). **Also missing: Azure PaaS run-cost/OpEx + Azure↔DXC connectivity recurring cost.**
- **OI-2 — Sprint-0 concentration.** All client-gated dependencies (ERONE API/sandbox, SAML config, Azure↔DXC connectivity, access) sit in one W01 line with `Depends On: W01` fanning out; R-01's mitigation ("each integration a discrete line") and a **schedule buffer** after W01 should be added before commitment (R-01/R-02/R-15).
- **OI-3 — ERONE-as-master at full scale.** ERONE is the small-client system (1-20 employees) yet is the platform-wide domain master; its scalability/data-model for big FMER clients in Phase 2 must be validated (A-P4-01/A-P4-04).
- **OI-4 — Card mastership.** Client's short answer said "ERONE" masters card data; we kept card/bank in CMO/PPS per the glossary (A-P4-04) — confirm with the client.
- **OI-5 — FR-25 delegation** (Hard) vs admin+user roles (client answer) — no delegation build line; needs a delegated client-admin role or explicit deferral (A-P4-03).
- **OI-6 — FR-19 custom reports** de-scoped to Phase 2 (MVP reporting = audit log, per client) — confirm acceptable to launch without client custom reports.
- **OI-7 — <1 s latency scope** (p95? which flows?) and the **W15 bimodal risk** (if fulfillment-through-ERONE A-P4-01 is false, ~80 MD of Phase-2 adapter work moves into MVP, consuming most of the contingency) — both flagged (R-12, W15 note).
- **OI-8 — Volume figures don't internally reconcile** (1000 users × 1 benefit/week ≠ 15 rps avg); sizing uses the conservative 30 rps peak. Confirm real volumes (R-03).

## Reconciliation summary
Architect: SOUND-WITH-FIXES (Audit&Logging ownership, Phase-2 basis). Skeptic: ACCEPT-WITH-FLAGS (no hallucinations; effort basis, tags, ERONE-scale). DM: DELIVERABLE-WITH-RISK (capacity hangs together; Sprint-0/schedule buffer, run-cost, FTE×duration pricing). Client-proxy: NEEDS-WORK→addressed (headline goals served; effort story + card mastership + §4.4.V cost). **All cheap contradictions fixed in-place; the rest are OI-1…OI-8 above.**

_Self-check: deterministic validators green; every component traces to WBS + role; timeline tension and data gaps carried as risks/open items, not hidden; provenance clean across the bundle._
