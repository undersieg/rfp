# Feature Research

**Domain:** Solution-architecture pre-sales RFP response deliverables (6 artifacts produced from a single RFP PDF)
**Researched:** 2026-07-08
**Confidence:** MEDIUM (cross-checked web sources on standard SA/PM practice; no domain-specific proprietary sources available; synthesized against well-established public conventions — IEEE 830/FURPS+ style requirements docs, C4 model, standard WBS/risk-register/staffing-plan formats)

This file is organized by deliverable (matching PROJECT.md's six-deliverable structure) rather than as one flat feature list, because table-stakes/differentiators/anti-features differ materially per deliverable. A cross-cutting section follows covering consistency rules that span all six.

---

## Deliverable 1 — Understanding Summary (FR / NFR / Constraints)

### Table Stakes

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| Clear FR vs NFR split | An SA reviewing this instantly needs to know "what it does" vs "how well it must do it" — NFRs (performance, security, availability, scalability, usability) drive architecture and are commonly missed if lumped in with FRs | LOW | Two headed lists/tables, not prose paragraphs |
| Constraints called out separately from requirements | Constraints (budget ceiling, mandated tech, existing systems to integrate with, regulatory jurisdiction, timeline) are not "requirements" — they're boundaries the solution must operate within. Conflating the two causes SAs to treat a constraint as negotiable | LOW | Separate section: "Constraints" (technical, commercial, regulatory, timeline) |
| Every statement tagged RFP-sourced vs assumption | This is the project's core value proposition (per PROJECT.md) — not optional. A statement with no tag is worse than no statement | LOW–MEDIUM | Simple inline tag e.g. `[RFP]` / `[ASSUMPTION]` per bullet; must be applied consistently, not just at section level |
| Explicit "not stated in RFP" callouts | SAs need to know what's silent, not just what's stated — silence is often the single most useful signal (drives clarification Q's) | LOW | A "Gaps / Not Addressed in RFP" subsection, feeding Deliverable 2 |
| Traceability back to source location | Even a lightweight pointer ("RFP §3.2" or "page 4") lets a human spot-check grounding fast, which matters because trust is the entire value prop | LOW | Doesn't need exact page numbers if PDF Read is chunked — a section/topic reference is enough |
| Plain-language "what the client wants" opener | Before the FR/NFR/constraints breakdown, a 2–4 sentence summary of the ask in business terms — this is what a reader skims first | LOW | This is the "executive summary" layer of the deliverable |

### Differentiators

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| NFRs categorized by quality attribute (performance, security, availability, scalability, usability, compliance, maintainability) rather than a flat bullet list | Lets the architecture and risk deliverables map directly to categories later (e.g., "security NFRs" → risk register security risks) | LOW–MEDIUM | Use a fixed small taxonomy, don't invent new categories per RFP |
| Requirement priority/criticality hints (must/should/nice-to-have) when the RFP itself signals priority language ("shall" vs "should" vs "may") | Mirrors how RFPs themselves are often written (RFC 2119-style modal verbs) and gives the reader a sense of what's negotiable | LOW | Only tag priority when RFP-sourced — inferring priority the RFP didn't state is an assumption and must be tagged as such |
| Constraint-to-requirement conflict flagging (e.g., RFP demands sub-second response time AND mandates an on-prem legacy DB known to be slow) | This is genuinely useful SA judgment, not just extraction — shows the tool "thinks," not just parses | MEDIUM | This is exactly the kind of thing the "skeptical self-check" step should catch; don't over-engineer, a simple flag is enough |
| Short "why this matters to the client" annotation per major requirement, grounded in the RFP's stated business goals | Turns a requirements list into something that reads like an SA actually understood the deal, not just extracted keywords | LOW–MEDIUM | Must stay RFP-sourced (client's own stated goals), not invented business rationale |

### Anti-Features

| Feature | Why Requested | Why Problematic | Alternative |
|---------|---------------|------------------|-------------|
| Inferring unstated NFRs from "industry standard" assumptions and presenting them as if factual | Feels helpful to "fill gaps" for a busy reader | This is exactly the hallucination risk the whole project exists to prevent — invents client facts | Tag as `[ASSUMPTION]` explicitly and list it in "Gaps," or push it into a clarification question |
| Exhaustive line-by-line paraphrase of the entire RFP | Feels "thorough" | Buries the two or three requirements that actually matter; SAs don't want a re-hash of the RFP, they want it structured | Summarize + structure; keep verbatim-heavy content only in the source-trace pointers |
| Rewriting requirements into a bespoke company template's exact voice/formatting rules | Feels "client-ready" | Over-engineering for a 4-hour build; formatting polish is not what makes this deliverable useful | Plain markdown tables are sufficient; polish is a v2 concern |

---

## Deliverable 2 — Clarification Questions

### Table Stakes

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| Each question includes a "why this matters" reason | An unexplained question list looks like a canned checklist; the reason is what proves the SA actually engaged with this specific RFP — this is explicitly called out in PROJECT.md | LOW | One sentence tied to the specific gap/ambiguity found, not generic |
| Questions grounded in an actual gap or ambiguity found in the RFP (Deliverable 1's "Gaps" section) | Sharp questions come from real silence or contradiction, not a generic checklist fired at every RFP regardless of content | LOW–MEDIUM | Deliverable 2 should visibly draw from Deliverable 1's gap list — this is a real feature dependency |
| Coverage across the standard SA question categories: scope/boundaries, integrations, NFRs (perf/security/availability), data (ownership, migration, volume, sensitivity), compliance/regulatory, timeline, budget/commercial | Missing an entire category (e.g., never asking about data migration) is a classic pre-sales miss that causes scoping surprises later | LOW–MEDIUM | Use these 7 categories as a checklist the tool sweeps across; not every RFP will surface a question in every category, and that's fine — just don't skip checking |
| Prioritization (e.g., High/Medium/Low, or "blocking vs nice-to-know") | Clients and internal reviewers don't have time for 40 equal-weight questions — prioritization signals what to ask first if only 3 get answered | LOW | Simple 3-tier scale is enough; don't build a scoring algorithm |
| Questions phrased for the client, not internal notes | The deliverable should be shareable as-is or with light editing — internal shorthand ("check w/ arch team about caching") isn't client-ready | LOW | Full sentences, professional tone, no internal jargon |

### Differentiators

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| Questions that reveal hidden cost/scope risk, not just missing detail (e.g., "The RFP mentions integrating with Salesforce — is this the enterprise or Essentials tier, since API rate limits differ significantly at your stated volume?") | This is the difference between a template checklist and a question a senior SA would actually ask — ties a data point already in the RFP to a consequence | MEDIUM | Requires connecting two facts from the RFP, not just asking about a blank; higher-value but harder to generate reliably |
| Explicit tagging of which questions are "blocking" (can't produce a credible WBS/estimate without an answer) vs "refining" (nice to know, doesn't change the shape of the proposal) | Helps the reader triage under time pressure — mirrors how real SAs manage a limited Q&A window with a prospect | LOW–MEDIUM | Can piggyback on the priority field rather than being a wholly separate dimension |
| Cross-referencing which later deliverable a question would affect ("affects: WBS estimate, team allocation") | Shows the tool understands its own deliverable chain, and helps the user decide what to chase down before later steps run | LOW | Small added column; genuinely useful given the pipeline is sequential with pauses |

### Anti-Features

| Feature | Why Requested | Why Problematic | Alternative |
|---------|---------------|------------------|-------------|
| A large generic RFP-response checklist (e.g., 47-question industry template) fired regardless of the RFP's actual content | Feels comprehensive, "covers everything" | Genuinely low-value — reads as boilerplate, ignores PROJECT.md's explicit ask for "sharp, high-value" questions tied to reasons; also overwhelms the pause-for-answers step | Cap at a reasonable number (e.g., 8–15) actually grounded in this RFP's specific gaps, using the 7 categories as a coverage check not a question mill |
| Yes/no questions with an obvious expected answer | Easy to generate | Low information value — doesn't change scope, estimate, or architecture regardless of answer | Prefer open/quantifying questions ("what volume," "which systems," "what SLA") over closed questions |
| Questions that could have been answered by reading the RFP more carefully | N/A — a generation artifact | Undermines trust in the whole tool immediately — the exact failure mode that "skeptical self-check" is meant to catch | Self-check step should verify each question against Deliverable 1 before showing it |

---

## Deliverable 3 — Diagrams (Mermaid: Context / Data Flow / Deployment)

### Table Stakes

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| Context diagram: the proposed system as one box, plus external actors and systems it touches (users, external APIs, third-party services, existing client systems named in the RFP) | This is the standard C4-model "level 1" view and the minimum any SA presents at pre-sales stage — establishes solution boundary | LOW–MEDIUM | Mermaid `graph`/`flowchart` with the target system as a central node, external actors/systems around it |
| Data flow diagram: how data moves between the major components/systems (ingest → process → store → serve), including at least one label per arrow describing what data moves | Communicates the "how it works" at a level a non-technical stakeholder can still follow, and is the artifact most likely to expose an unaddressed NFR (e.g., where does PII flow) | LOW–MEDIUM | Doesn't need to be a formal DFD notation (no need for strict Level-0/1 DFD symbols) — a labeled flowchart is sufficient and is what Mermaid renders well |
| Deployment diagram: target infrastructure/hosting (cloud provider, on-prem, hybrid), major runtime components (app tier, DB, queue, cache) and how they're grouped (network zones, environments) | Answers "where does this run" — required to make the WBS and team-allocation deliverables (e.g., DevOps role) internally consistent | LOW–MEDIUM | Mermaid `graph` with subgraphs for zones (e.g., `subgraph Cloud VPC`) is sufficient; doesn't need a full C4 deployment notation |
| Every named component/system in a diagram traceable to something RFP-sourced or clearly marked as a proposed/assumed addition | Same grounding rule as the other deliverables — a diagram is just as capable of "hallucinating" an integration or a technology choice as text is | LOW | Legend or footnote distinguishing RFP-sourced boxes from proposed/assumed ones (e.g., dashed border = assumption) |
| Diagrams render correctly as Mermaid (valid syntax) | A broken diagram is worse than no diagram — it's the most visible/skimmable deliverable and errors are obvious | LOW | Should be validated (even a cheap syntax sanity pass) before presenting |

### Differentiators

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| Consistent naming/entities across all three diagrams (the box called "Auth Service" in context also appears as "Auth Service" in data-flow and deployment, not renamed) | Reads as coherent output from one coherent architecture, not three independently-generated pictures — a hallmark of a genuinely competent SA | LOW–MEDIUM | Requires the diagram-generation step to reuse one component list rather than re-deriving names three times |
| Annotating which NFRs a given diagram addresses (e.g., a small note on the deployment diagram: "multi-AZ per availability NFR") | Ties the diagram back to Deliverable 1, reinforcing the grounded-reasoning chain rather than a diagram floating independently | LOW | A caption or small note under the diagram, not baked into the Mermaid syntax itself |
| Keeping diagrams intentionally shallow (context + data flow + deployment only, no container/component/class-level diagrams) | Matches what a pre-sales audience actually needs — going deeper (container/code level, per full C4 model) is delivery-phase work and would be wasted effort in a ~4h build and an early-stage deliverable | LOW | This is a "differentiator" in the sense of correctly judging scope — the differentiation is knowing where to stop |

### Anti-Features

| Feature | Why Requested | Why Problematic | Alternative |
|---------|---------------|------------------|-------------|
| Full C4-model 4-level diagram set (context, container, component, code) | Feels "complete" against a known framework | Container/component/code-level diagrams require implementation detail the RFP stage doesn't have and the client hasn't asked for — over-engineering relative to PROJECT.md's explicit 3-diagram scope | Stick to the three diagrams PROJECT.md specifies: context, data flow, deployment |
| Inventing specific technology brand names (e.g., "AWS RDS PostgreSQL Multi-AZ") not present in the RFP or client notes, presented without an assumption marker | Diagrams look more "finished" and confident with concrete tech choices | Directly violates the grounding constraint — the RFP rarely names specific managed-service SKUs, so most tech choices in a deployment diagram are proposals/assumptions, not facts | Use generic labels for anything not RFP-sourced ("Managed relational DB") or clearly mark it `(proposed)`; concrete vendor picks should be a proposal, tagged as such |
| One giant combined diagram trying to show context + data flow + deployment at once | Feels efficient — "just one diagram" | Overloaded diagrams are illegible and defeat the purpose of separating views for different questions ("what/how/where") | Keep the three diagrams separate, each answering one question |

---

## Deliverable 4 — Work Breakdown Structure (Excel)

### Table Stakes

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| Hierarchical task structure (phase/epic → task, at minimum 2 levels) | A flat list of 40 unstructured tasks is not a WBS — hierarchy is what makes it scannable and estimable | LOW–MEDIUM | Two levels (Phase, Task) is enough for a pre-sales-stage WBS; don't go to 4-5 levels of nesting |
| Standard software-delivery phase categories as the top level: Discovery/Requirements, Design/Architecture, Development (by component), Testing/QA, Deployment/Go-live, Project Management/Governance | This is the near-universal top-level breakdown for software delivery WBS and is what a WBS reviewer expects to see first | LOW | Derive component-level dev tasks (Frontend/Backend/Integration/Data) from Deliverable 3's diagrams, not invented independently |
| Effort estimate per task in a defined unit (person-days most common at this stage; person-hours if company convention prefers) | Without a unit-consistent estimate column, the WBS can't be summed or costed — the whole point of a WBS | LOW | Person-days is the simplest unit and matches "small enough for one person to estimate in 1–10 days" convention |
| Confidence/uncertainty indicator per task or per phase (e.g., High/Medium/Low, or wider variance for later phases) | At pre-sales stage, estimates for early phases (discovery) are more certain than for later phases (deployment) — flagging this manages client expectations and is honest given the grounding principle of the project | LOW–MEDIUM | Simple High/Med/Low tag is sufficient; three-point (optimistic/likely/pessimistic) estimation is a differentiator, not required |
| Match a provided sample WBS's column layout when one is supplied (per PROJECT.md's optional input) | Explicit requirement — client-facing consistency with whatever internal template exists | LOW–MEDIUM | Should be a conditional path: sample present → mirror its columns; absent → sensible default columns below |
| Sensible default columns when no sample is provided: Phase, Task, Description, Effort (days), Confidence, Dependencies, Assumption/RFP-sourced flag | Gives a usable default without forcing the user to supply a template | LOW | The assumption-flag column is what makes this WBS distinct from a generic WBS template — ties back to the grounding principle |

### Differentiators

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| Tasks explicitly traceable to the requirements/features named in Deliverable 1 (e.g., a WBS task exists for every major FR, and every NFR has at least one corresponding task — e.g., a performance NFR implies a load-testing task) | This is what separates a boilerplate "generic SDLC checklist" WBS from one that's actually about this RFP | MEDIUM | Doesn't need a formal traceability matrix column — the discipline of generating tasks *from* Deliverable 1 rather than from a template achieves this |
| A visible per-task assumption flag distinguishing "estimate based on stated scope" vs "estimate based on an assumption because the RFP was silent" | Directly extends the grounding principle into the numeric deliverable, which is easy to overlook (numbers feel objective even when the scope behind them is guessed) | LOW–MEDIUM | Reuse the same RFP-sourced/assumption tagging convention from Deliverable 1 |
| Contingency/buffer line item at the phase or project level, explicitly labeled and justified (e.g., "15% contingency — pre-sales stage, discovery not yet complete") | Realistic pre-sales WBSs never claim false precision; a labeled contingency is standard PM practice and signals maturity | LOW | A single extra row per phase or one project-level row; don't build a formula-driven risk-adjustment engine |

### Anti-Features

| Feature | Why Requested | Why Problematic | Anti-Alternative / Alternative |
|---------|---------------|------------------|-------------|
| False precision (e.g., "37.5 person-days" for a task derived from a one-paragraph RFP mention) | Numbers look more rigorous | Precision the RFP doesn't support is itself a form of fabrication — undermines the grounding principle even though it's numeric, not textual | Round to sensible granularity (half-day or full-day increments) and let the confidence column carry the uncertainty |
| A 4–5 level deeply nested WBS with dozens of leaf tasks per phase | Feels thorough | At pre-sales stage before discovery, this level of granularity is itself an assumption dressed up as detail, and is overkill for a 4-hour build | Two levels (phase/task) with 3–8 tasks per phase is appropriate for this stage |
| Auto-generating cost/pricing (dollar amounts) from effort estimates | Feels like a natural next step from effort | Explicitly out of scope per PROJECT.md ("Later-stage proposal artifacts (pricing models...)") — rate cards and margins are commercial decisions outside this tool's remit | Stop at effort (days) and confidence; leave costing to a separate commercial process |

---

## Deliverable 5 — Risk Register

### Table Stakes

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| Standard field set: Risk ID, Description, Category, Likelihood, Impact, (Risk Score), Mitigation | This is the near-universal risk register shape across PM/PMO practice — deviating from it looks unfamiliar to any reviewer | LOW | Owner and Status are common in ongoing project registers but are less meaningful at pre-sales stage (no assigned team yet) — optional, can default owner to role e.g. "Delivery Lead" rather than a person |
| Likelihood and Impact on a simple, named scale (Low/Medium/High, or 1–5) rather than vague prose | Enables sorting/triage and matches near-universal convention; freeform prose risk severity is unusable for prioritization | LOW | A 3-point scale (Low/Med/High) is simpler to justify from RFP text than a 5-point numeric scale, given limited real data at pre-sales stage |
| A one-line, specific mitigation per risk (not "monitor closely" or "manage carefully") | Vague mitigation is the single most common risk-register failure mode — it signals the risk wasn't actually thought through | LOW–MEDIUM | Mitigation should name a concrete action and, where relevant, a phase/owner-role ("validate integration API limits during discovery phase with client's platform team") |
| Risks grounded in specific RFP content or explicitly-flagged assumptions/gaps (from Deliverable 1/2), not a generic industry risk list | A generic "scope creep," "key person dependency," "budget overrun" list applies to every project ever and provides no signal specific to this RFP | LOW–MEDIUM | Should draw at least half its risks from concrete RFP facts (tight timeline stated, legacy system integration named, compliance requirement stated) |
| Risk categories covering technical, schedule, commercial/scope, and compliance/regulatory (when the RFP touches those areas) | Missing an entire category (e.g., no compliance risk on a healthcare RFP) is a visible, credibility-damaging gap | LOW | Use category as a coverage checklist similar to Deliverable 2's question categories |

### Differentiators

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| Risk Score (Likelihood × Impact) used to sort the register with highest-priority risks first | Shows prioritization discipline, not just an unordered list; near-zero added complexity for meaningful presentation value | LOW | Simple numeric multiply on a 1–3 or 1–5 scale; don't build a weighted/probabilistic risk model |
| Explicit cross-reference from a risk to the clarification question that could resolve/reduce it (e.g., "Risk: integration complexity unknown — see Clarification Q4") | Ties Deliverable 5 back into the pipeline, showing the deliverables aren't independently generated silos | LOW–MEDIUM | A short reference column or note; reinforces cross-deliverable consistency, which the project explicitly cares about |
| A distinct "unknowns/assumption-driven" risk category flagging risks that exist specifically *because* the RFP was silent on something (as opposed to risks inherent to the described work) | Makes the grounding discipline visible even in the risk register — a genuinely differentiating pattern few generic risk-register generators do | LOW–MEDIUM | Reuses the same RFP-sourced/assumption tagging convention as other deliverables |

### Anti-Features

| Feature | Why Requested | Why Problematic | Alternative |
|---------|---------------|------------------|-------------|
| Boilerplate universal risk list (25+ generic risks: "scope creep," "resource unavailability," "requirements churn," copy-pasted regardless of RFP content) | Feels comprehensive/safe | Provides no differentiated value, dilutes the risks that actually matter for this RFP, and contradicts the "grounded, not generic" value proposition | Cap the register at a focused set (e.g., 6–12) of risks actually traceable to this RFP's content or stated gaps |
| False-precision quantitative risk scoring (e.g., Monte Carlo-style probability percentages) | Looks rigorous | Way beyond what pre-sales information supports, and out of scope for a 4-hour build — indistinguishable from guessing dressed up as math | Simple Low/Med/High or 1–3/1–5 qualitative scale is the appropriate fidelity here |
| Assigning named individuals as risk owners | Feels actionable | At pre-sales/RFP-response stage no team is staffed yet — naming individuals is either invented or premature | Assign a role-level owner (e.g., "Delivery Lead," "Solution Architect") consistent with Deliverable 6's role taxonomy |

---

## Deliverable 6 — Team Allocation (Roles, Seniority, FTE)

### Table Stakes

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| Named roles drawn from a standard software-delivery taxonomy: Project/Delivery Manager, Solution/Technical Architect, Business Analyst, Frontend Developer, Backend Developer, QA/Test Engineer, DevOps/Platform Engineer, (Data Engineer, UX/UI Designer, Security Engineer as needed) | This is the common vocabulary any pre-sales reviewer expects — inventing nonstandard role names undermines credibility | LOW | Pick roles from this fixed list based on what the architecture (Deliverable 3) and WBS (Deliverable 4) actually require — don't include a role with nothing for it to do |
| Seniority level per role (e.g., Junior/Mid/Senior, or Junior/Senior/Lead) | Standard convention; also directly affects (informally) effort and cost assumptions even though this project doesn't compute cost | LOW | Keep to 2–3 tiers; don't need a fine-grained career-ladder taxonomy |
| Rough FTE or person-time allocation per role for the engagement | This is literally in PROJECT.md's requirement list ("rough FTE") — the numeric anchor of this deliverable | LOW–MEDIUM | Can be expressed as FTE-for-duration (e.g., "0.5 FTE for 3 months") or total person-days consistent with the WBS's effort unit — should use the same unit convention as Deliverable 4 for consistency |
| Consistency with the WBS: every WBS task category has a corresponding role that could realistically perform it | An unassigned WBS task category (e.g., Testing tasks exist but no QA role listed) is an obvious, embarrassing gap | LOW–MEDIUM | This is a mechanical cross-check the self-check step should run: WBS phase → role mapping table |
| Consistency with the architecture: architecture decisions in Deliverable 3 imply specific roles (e.g., Kubernetes/cloud-native deployment ⇒ DevOps/Platform Engineer; a data pipeline ⇒ Data Engineer; a customer-facing UI redesign ⇒ UX/UI Designer) | Explicitly called out in PROJECT.md as a required consistency check — this is a named example of what NOT to get wrong | LOW–MEDIUM | Build a small fixed mapping table (architecture pattern → implied role) that the self-check step consults |

### Differentiators

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------| -----------|-------|
| A brief one-line justification per role tying it back to a specific WBS phase or architecture element ("DevOps Engineer — required for the container orchestration and CI/CD pipeline described in the deployment diagram") | Turns a bare role/FTE table into a defensible staffing rationale, not just a guess — this is what a senior SA's team-plan slide actually looks like | LOW–MEDIUM | One short sentence per row; reuses content already generated in Deliverables 3/4, no new invention needed |
| Explicit assumption flag for any role/FTE number derived because the RFP gave no scale signal (team size assumptions are always partly inferred; they should be marked as such rather than presented as precise fact) | Extends grounding discipline to the numeric people-planning deliverable, same as Deliverable 4's effort estimates | LOW | Reuse RFP-sourced/assumption tag convention |
| A simple total headcount / blended FTE summary line at the bottom | Gives the reader (often a manager scanning quickly) the one number they actually want without reading every row | LOW | A single sum row; trivial to add, meaningfully improves skimmability |

### Anti-Features

| Feature | Why Requested | Why Problematic | Alternative |
|---------|---------------|------------------|-------------|
| Naming specific real individuals or resourcing from an actual bench/roster | Feels like a "real" staffing plan | This tool has no access to actual company staffing data and PROJECT.md explicitly scopes this as "rough FTE" by role — inventing named people is fabrication, and staffing systems integration is out of scope | Role + seniority + FTE only, no named individuals |
| An elaborate RACI matrix across every task in the WBS | Feels rigorous/complete | Massive complexity for a 4-hour build with little added client value at pre-sales stage — RACI matrices matter more once a project is actually staffed and running | Skip RACI; a simple role list with FTE and brief rationale is sufficient for this stage |
| Fine-grained weekly/sprint-level staffing ramp curves | Feels sophisticated | Requires a level of schedule detail (start dates, sprint cadence) the RFP stage doesn't have and the WBS doesn't provide — an assumption stacked on an assumption | Keep to one rough FTE-for-engagement-duration number per role |

---

## Cross-Deliverable Consistency Requirements (Explicit — Not Optional)

These span all six deliverables and are called out in PROJECT.md as a correctness requirement, not a nice-to-have. They should be enforced primarily by the "skeptical self-check" step before each deliverable is shown.

1. **Requirements → Diagrams:** Every major component or integration named in the context/data-flow/deployment diagrams should trace back to a requirement, constraint, or explicit assumption from Deliverable 1. No diagram box should appear out of nowhere.
2. **Architecture → WBS:** Every architecture element implies delivery work. If the deployment diagram shows containerization/cloud infra, the WBS must include corresponding setup/CI-CD tasks. If it shows a data pipeline, the WBS must include data-engineering tasks.
3. **Architecture → Team Allocation:** The named example in PROJECT.md — propose Kubernetes ⇒ must include a DevOps/Platform role. Generalize: every non-trivial infra/tooling decision in Deliverable 3 must have a corresponding role in Deliverable 6.
4. **WBS → Team Allocation:** Every WBS phase/category must map to at least one role capable of performing it (Testing phase ⇒ QA role exists; Design phase ⇒ Architect/BA role exists).
5. **Requirements/NFRs → Risk Register:** Every NFR category present in Deliverable 1 (especially compliance, security, performance) should have at least a consideration in the risk register — silence on a stated NFR is itself a risk-register gap.
6. **Clarification Questions → Risk Register:** An unresolved ambiguity flagged as a clarification question is a reasonable candidate for a corresponding risk entry (uncertainty is itself risk) — this connection should be visible, not coincidental.
7. **Tagging convention is shared, not deliverable-specific:** The RFP-sourced/assumption tag should use the same visual/textual convention across all six deliverables (e.g., always `[RFP]` / `[ASSUMPTION]`), so a reviewer learns the convention once and reads all six deliverables against it.
8. **Terminology/naming consistency:** A system, integration, or role named in one deliverable should be named identically in every other deliverable it appears in (e.g., "Payment Gateway" should not become "Payments API" three deliverables later).

**Enforcement approach for a 4-hour build:** Don't build a formal cross-reference/traceability database. Instead, keep a lightweight running "facts and entities" scratch list in-session (components, roles, NFR categories, RFP-sourced vs assumption tags already used) that each deliverable-generation step and the self-check step both reference before finalizing output. This is cheap (in-session state, no persistence layer) and directly satisfies the consistency requirement without adding infrastructure — consistent with the "no DB, no heavy deps" constraint in PROJECT.md.

---

## MVP Definition (Feature-Complexity Triage for a ~4h Build)

### Launch With (v1 — must be in the thin end-to-end path)

- [ ] FR/NFR/Constraints split with RFP-sourced/assumption tagging — the core value proposition, cheapest to build (structured prompting, no new tooling)
- [ ] "Gaps / not addressed" callout feeding clarification questions — cheap, high leverage (drives Deliverable 2's quality)
- [ ] Clarification questions with reason + priority, covering the 7 standard categories — core value, moderate complexity (needs Deliverable 1 as input)
- [ ] Three Mermaid diagrams (context, data flow, deployment) with consistent naming and an assumption/RFP-sourced legend — explicitly required, Mermaid syntax is cheap to generate and validate
- [ ] Two-level WBS (phase/task) in Excel via openpyxl, with effort (person-days) and a High/Med/Low confidence column, tasks traceable to Deliverable 1 — required deliverable; complexity is mostly in the openpyxl plumbing, not the content reasoning
- [ ] Risk register with the standard 6-field set (ID, Description, Category, Likelihood, Impact, Mitigation), 6–12 risks grounded in RFP content/gaps — required deliverable, low build complexity
- [ ] Team allocation: role/seniority/FTE table consistent with WBS phases and architecture diagram elements — required deliverable; the consistency check itself is the main complexity driver
- [ ] Shared RFP-sourced/assumption tagging convention applied identically across all six deliverables
- [ ] Lightweight in-session "facts and entities" list used by the self-check step to catch cross-deliverable inconsistency (Kubernetes ⇒ DevOps, etc.)

### Add After Validation (v1.x — only if time remains within the 4h budget or on a second pass)

- [ ] Risk score (Likelihood × Impact) sort/priority column — cheap addition once the base register exists
- [ ] Cross-reference notes between clarification questions and risk register entries
- [ ] One-line rationale per team-allocation role tying back to WBS/architecture
- [ ] Contingency/buffer line item in the WBS with a stated rationale

### Future Consideration (v2+ — explicitly deferred, do not build now)

- [ ] Full C4 model (container/component/code diagrams) — over-scoped for pre-sales stage
- [ ] RACI matrix across WBS tasks — matters post-staffing, not at RFP-response stage
- [ ] Cost/pricing generation from WBS effort — explicitly out of scope per PROJECT.md
- [ ] Formal traceability-matrix database/persistence layer for cross-deliverable consistency — contradicts "no DB" constraint; in-session scratch list is sufficient
- [ ] Weekly/sprint-level staffing ramp curves — requires schedule detail not available at this stage

## Feature Prioritization Matrix

| Feature | User Value | Implementation Cost | Priority |
|---------|------------|----------------------|----------|
| RFP-sourced/assumption tagging (all deliverables) | HIGH | LOW | P1 |
| FR/NFR/Constraints structured split | HIGH | LOW | P1 |
| Clarification questions w/ reason + category coverage | HIGH | MEDIUM | P1 |
| 3 Mermaid diagrams w/ consistent naming | HIGH | MEDIUM | P1 |
| WBS Excel w/ effort + confidence | HIGH | MEDIUM | P1 |
| Risk register (standard 6 fields) | HIGH | LOW | P1 |
| Team allocation consistent w/ WBS + architecture | HIGH | MEDIUM | P1 |
| Cross-deliverable consistency self-check | HIGH | MEDIUM | P1 |
| Risk score sort | MEDIUM | LOW | P2 |
| Contingency/buffer line in WBS | MEDIUM | LOW | P2 |
| Question-to-risk cross-reference | LOW–MEDIUM | LOW | P2 |
| Full C4 4-level diagrams | LOW (for this stage) | HIGH | P3 |
| RACI matrix | LOW (for this stage) | HIGH | P3 |
| Cost/pricing generation | N/A — out of scope | HIGH | P3 (do not build) |

## Sources

- [How to Document Non-Functional Requirements in Solution Architecture](https://www.linkedin.com/advice/1/how-do-you-document-non-functional-requirements-1f) — MEDIUM confidence (web, cross-checked against multiple results)
- [How to Write RFP Requirements for Software Selection — Olive Technologies](https://olive.app/blog/how-to-write-a-good-requirement/) — MEDIUM confidence
- [Functional and Non Functional Requirements — GeeksforGeeks](https://www.geeksforgeeks.org/software-engineering/functional-vs-non-functional-requirements/) — MEDIUM confidence
- [RFP Checklist: Free Template for Issuers & Responders — SiftHub](https://www.sifthub.io/blog/rfp-checklist-pre-submission-guide) — MEDIUM confidence
- [How the RFP Process Works — Responsive](https://www.responsive.io/blog/rfp-process-guide) — MEDIUM confidence
- [The C4 Model for Software Architecture — InfoQ](https://www.infoq.com/articles/C4-architecture-model/) — MEDIUM confidence
- [Diagrams | C4 model (official)](https://c4model.com/diagrams) — MEDIUM–HIGH confidence (primary source for the model itself)
- [Home | C4 model (official)](https://c4model.com/) — MEDIUM–HIGH confidence
- [Create a Work Breakdown Structure: WBS Template & Examples — TeamGantt](https://www.teamgantt.com/blog/how-to-estimate-projects-accurately-using-a-work-breakdown-structure) — MEDIUM confidence
- [Work Breakdown Structure (WBS): The Ultimate Guide — ProjectManager](https://www.projectmanager.com/guides/work-breakdown-structure) — MEDIUM confidence
- [Estimate Better with a Work Breakdown Structure (WBS) — PM Certification](https://projectmanagers.org/management/estimation/work-breakdown-structure-wbs/) — MEDIUM confidence
- [Risk Register: How to Create One — Asana](https://asana.com/resources/risk-register) — MEDIUM confidence
- [10 Components of Project Risk Register Template — PMITOOLS](https://pmitools.net/project-management/project-risk-register-template/) — MEDIUM confidence
- [Software Project Risk Register Template — ClickUp](https://clickup.com/templates/risk-register/software-project) — MEDIUM confidence
- [Is There a Formula for Resource Planning? — Meisterplan](https://meisterplan.com/blog/is-there-a-formula-for-resource-planning/) — MEDIUM confidence
- [What Is FTE? — Wrike Project Management Guide](https://www.wrike.com/project-management-guide/faq/what-is-fte/) — MEDIUM confidence
- [Staffing Management Plan in Project Management — StarAgile](https://staragile.com/blog/staffing-management-plan-in-project-management) — MEDIUM confidence
- Synthesis and prioritization judgment applied on top of these sources reflects general, well-established SA/PM practice (MoSCoW prioritization, IEEE 830/FURPS+ style FR/NFR separation, standard risk-register scoring) rather than a single authoritative citation for the RFP-analyzer domain specifically, since no product in this exact niche (RFP → grounded pre-sales deliverable set) was found during research.

---
*Feature research for: Solution-architecture pre-sales RFP response deliverables*
*Researched: 2026-07-08*
