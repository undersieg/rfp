# Pitfalls Research

**Domain:** Claude-Code-native RFP analysis tool (in-session LLM reasoning + thin Python plumbing for PDF/Excel)
**Researched:** 2026-07-08
**Confidence:** MEDIUM — grounded in official Anthropic Claude Code documentation/issues, openpyxl documentation, and peer-reviewed/industry research on LLM hallucination and estimation bias; some findings (websearch-only, uncorroborated) are LOW confidence and marked as such.

## Critical Pitfalls

### Pitfall 1: Silent invention of client facts ("confident filler")

**What goes wrong:**
When the RFP is silent, ambiguous, or the relevant page wasn't actually read, the model fills the gap with a plausible-sounding but invented detail — a budget figure, a technology preference, a deadline, a team size — stated with the same confidence as real RFP content. This is the single most damaging failure mode for a "client-ready" deliverable: a client reading "the client requires SSO with Okta" that was never in the RFP looks like the vendor didn't read the document, or worse, misrepresents the client back to itself.

**Why it happens:**
LLMs are next-token predictors optimized to produce fluent, complete-sounding text. A summary with a gap reads as unfinished; the model's training strongly rewards closing that gap with something specific rather than an explicit "not stated." This is worse under time/token pressure (long RFP, many deliverables in one session) where the model is more likely to pattern-match from generic RFP conventions ("RFPs like this usually want cloud-native") instead of the actual document.

**How to avoid:**
- Make "RFP-sourced" vs "Assumption" a hardcoded, non-optional tag on every single claim in every deliverable — not a stylistic nicety but a structural output format the command instructions enforce (e.g., every bullet ends in `[RFP p.12]` or `[ASSUMPTION]`).
- Require a literal quote or page/section reference for every RFP-sourced tag; if the model can't produce one, it must downgrade the claim to an assumption or omit it and add it to an explicit "Missing / Not Specified" list instead.
- Build the skeptical self-check (already in PROJECT.md requirements) around a single question per claim: "Can I point to the exact sentence in the RFP that supports this?" If no, flag it before the deliverable is shown.
- Never let the model paraphrase numbers (budgets, dates, headcounts, SLAs) from memory — always re-quote them from the source pass.

**Warning signs:**
- Deliverables contain suspiciously specific numbers or technology names that feel like "typical RFP answers" rather than this-client answers.
- A tag exists but the citation underneath it is vague ("per the RFP") instead of a page/section pointer.
- The clarification-questions deliverable (Deliverable 2) is thin or generic — a sign the model already "decided" it knows the answers instead of flagging real gaps.

**Phase to address:**
Foundational — must be designed into the command's output contract and the self-check step before any deliverable-specific phase is built (i.e., in the phase that defines the shared deliverable format and the self-check routine, before Deliverables 1–6 are implemented).

---

### Pitfall 2: Tagging exists but isn't enforced ("tag theater")

**What goes wrong:**
The command produces RFP-sourced/assumption tags, but they degrade into decoration: assumptions get tagged once and then treated as fact in later deliverables (e.g., an assumed "microservices architecture" in Deliverable 3 becomes an unquestioned premise for Deliverable 4's WBS and Deliverable 6's team plan, with the assumption tag never carried forward or revisited when the user provides clarification answers).

**Why it happens:**
Tagging is applied deliverable-by-deliverable, but assumptions compound across deliverables that depend on earlier ones. Nothing forces the model to re-check, at each new deliverable, whether an earlier assumption was ever converted to fact (e.g., resolved by a clarification answer) or is still just a guess.

**How to avoid:**
- Maintain a single running "Assumptions Ledger" (a section appended to, not recreated by, each deliverable) that every later deliverable must read before writing anything — any assumption used downstream must reference the ledger entry, not restate it as new fact.
- When the clarification-answers pause resolves an assumption, explicitly retire it from the ledger and note which deliverables need to be revisited (this is also a natural trigger for "redo" on earlier work).
- The self-check step (already required) should specifically re-scan for assumptions that silently graduated to unqualified statements.

**Warning signs:**
- The same assumption appears rephrased as settled fact in a later deliverable.
- User provides a clarification answer, but downstream deliverables (WBS, team plan) don't visibly change.

**Phase to address:**
The phase that implements the clarification Q&A pause and the phase(s) building each downstream deliverable — needs a shared "read the ledger first" convention baked into the command instructions from the start, not bolted on later.

---

### Pitfall 3: Cross-deliverable drift (architecture says one thing, plan says another)

**What goes wrong:**
Deliverable 3 (diagrams) proposes an architecture (e.g., Kubernetes, event streaming, a data lake) that Deliverable 4 (WBS) and Deliverable 6 (team allocation) don't reflect — no DevOps/SRE role, no line item for infra setup, risk register silent on the operational complexity just introduced. This is explicitly called out in PROJECT.md as a top concern, and it's the most likely thing a client-side reviewer will notice and lose confidence over.

**Why it happens:**
Each deliverable is generated as its own pass with the RFP (and prior deliverables) as loose context rather than a hard dependency graph. Without an explicit checklist step, "does the team/plan/risk register match the architecture I just proposed" is easy to skip, especially under the 4h time pressure to just move to the next deliverable.

**How to avoid:**
- Treat the architecture (Deliverable 3) as the single source of truth for anything with an infra/technology implication; every later deliverable's self-check must include an explicit cross-reference step: "for each architecture component/technology named, is there a corresponding WBS task, team role, and (if risky) risk register entry?"
- Keep a short structured "Architecture Decisions" list (technologies + why) extracted at the end of Deliverable 3, reused verbatim as input to Deliverables 4–6 rather than re-derived from the diagrams each time.
- Make the final step before showing Deliverable 6 (team allocation) a consistency pass across all six deliverables, not just deliverable 6 in isolation — cheap to do as a single re-read-and-compare pass, high value.

**Warning signs:**
- A technology name appears in the diagrams but nowhere else in the output.
- Team allocation role list looks generic/boilerplate rather than derived from the specific architecture proposed.
- Risk register has no risk tied to the most architecturally complex/novel piece of the proposed solution.

**Phase to address:**
Needs a dedicated lightweight "cross-deliverable consistency check" step, ideally run after Deliverable 3 (baseline architecture decisions locked) and again as a final pass after Deliverable 6 — this should be its own small piece of the command's phase plan, not assumed to happen implicitly inside each deliverable's self-check.

---

### Pitfall 4: Long/complex RFP PDFs silently under-read

**What goes wrong:**
Claude Code's native `Read` tool caps PDF reading at roughly 20 pages per call (and image-heavy PDFs are also bounded by an overall page/size ceiling, historically around 100 pages / 32MB for vision-based processing). Real RFPs — especially government and enterprise procurement documents — routinely run 40–150+ pages including appendices, compliance matrices, and terms & conditions. If the command only calls `Read` once without chunking, everything past the first ~20 pages is silently missing from context, but the deliverables are produced as if the whole document were read — a severe, hard-to-detect grounding failure.

**Why it happens:**
The native-Read-tool decision (no PDF-parsing dependency) is correct for simplicity, but it trades away automatic whole-document ingestion. Nothing in a naive single-call invocation surfaces "I only saw pages 1–20 of a 95-page document."

**How to avoid:**
- Always determine total page count first (a trivial, cheap first Read call or a lightweight Python plumbing helper that reads the PDF's page count without extracting content) before deciding a read strategy.
- If the document exceeds one Read call's page window, explicitly chunk: read in fixed page ranges (e.g., 1–20, 21–40, …) and require the model to note, per chunk, what section/heading range it covered, so gaps are visible rather than silent.
- Build a simple running "Document Map" (headings + page ranges seen) as a byproduct of ingestion — cheap, and it doubles as citation infrastructure for the RFP-sourced tags in Pitfall 1.
- Treat "did I read every page of the RFP" as an explicit, stated fact in the understanding summary's self-check (e.g., "Pages read: 1–96 of 96") so a silent partial read is visible to the user, not just to the model.

**Warning signs:**
- Deliverable 1 (understanding summary) is generated suspiciously fast for a large PDF.
- Later sections/appendices of the RFP (evaluation criteria, compliance matrices, T&Cs) are never referenced anywhere in the six deliverables.
- No explicit statement anywhere of "pages read" or "sections covered."

**Phase to address:**
The PDF-ingestion phase (first phase, before any deliverable generation) — must define the chunked-read strategy and the page-tracking convention used by every later deliverable.

---

### Pitfall 5: Tables, columns, and compliance matrices garbled on read

**What goes wrong:**
RFPs frequently encode their most decision-critical content in structured tables — a requirements traceability matrix, a scoring rubric, a multi-column technical specification table. PDF text is stored as positioned objects rather than reading order, so multi-column layouts and complex tables can interleave incorrectly when read as flowing text: a requirement ID gets paired with the wrong description, a "mandatory" flag from one row bleeds into the next. Because Claude Code's Read tool rasterizes and OCRs/extracts per page, tables generally render reasonably for vision-based reading, but dense multi-column tables spanning a page break, or requirement matrices with merged cells, are still a known weak spot.

**Why it happens:**
There's no dedicated table-structure parser in this project (by design — no PDF-parsing dependency). The model is relying on layout-aware reading of a rasterized page image, which is good but not guaranteed for dense/complex tables, especially split across pages.

**How to avoid:**
- When the understanding-summary or clarification-questions pass encounters an obvious table (requirements matrix, evaluation criteria, technical specs), explicitly re-read and re-verify the specific table region rather than trusting a single first-pass read of the whole page.
- Prefer under-claiming: if a table row's meaning is ambiguous due to layout, surface it as a clarification question ("RFP appears to require X per section 4.2's table, but the row structure was ambiguous — please confirm") rather than guessing.
- Do not extract numeric scoring weights or mandatory/optional flags from tables without a second confirming pass — these are exactly the details a client will notice if wrong.

**Warning signs:**
- Understanding summary states a requirement is "mandatory" or "optional" with no corroborating quote from the row/column context.
- A scoring/evaluation criteria table's weights don't sum to 100% or otherwise look internally inconsistent when reconstructed.

**Phase to address:**
Same ingestion phase as Pitfall 4, plus specifically the clarification-questions deliverable (Deliverable 2), which is the natural place to surface table-reading ambiguity as a question instead of a guess.

---

### Pitfall 6: Scanned / image-only RFP PDFs degrade grounding without warning

**What goes wrong:**
Some RFPs (especially older government procurement documents, or ones distributed as scanned/faxed originals) are image-only PDFs with no text layer. Claude Code's Read tool falls back to OCR via its vision pipeline, but OCR quality on skewed, noisy, or low-resolution scans is unpredictable, and error rates aren't surfaced to the user — the deliverables just get built on whatever OCR guessed.

**Why it happens:**
There's no dependency-free way inside this project's stack (native Read only, no OCR library) to independently verify OCR confidence or flag low-quality scans.

**How to avoid:**
- As part of the initial ingestion pass, explicitly instruct the model to flag if the PDF appears to be image-only/scanned (no selectable text feel, garbled fragments, inconsistent spacing typical of OCR) and surface that as a visible caveat at the top of Deliverable 1 rather than silently proceeding.
- When OCR quality seems poor, prefer stating "unable to reliably read section X — recommend the user provide a clean/text-based copy" over guessing.
- This is a cheap, single up-front check — not a feature to build, just an instruction to add to the ingestion step.

**Warning signs:**
- Understanding summary contains oddly fragmented phrases, repeated characters, or nonsensical word breaks — classic OCR artifacts.
- Very short or hedged output for pages that should contain dense content.

**Phase to address:**
PDF-ingestion phase — one explicit self-check instruction, no separate feature needed to respect the 4h/simplicity budget.

---

### Pitfall 7: openpyxl silently corrupts or mis-formats the WBS Excel file

**What goes wrong:**
openpyxl never evaluates formulas — reading a file with `data_only=True` only returns the last cached value Excel wrote, and returns `None` if that cache is absent (which happens whenever a file was touched by a non-Excel tool). More seriously, when a *sample WBS spreadsheet* is provided and the plumbing tries to open and modify it directly to "match its column layout," openpyxl can silently strip or corrupt macros, complex conditional formatting, named ranges, charts, and pivot tables in that source file — this is a documented, currently-open problem with Anthropic's own `xlsx` skill (GitHub issue anthropics/claude-code#22044), where a user's complex financial workbooks were corrupted (50+ files) with no error raised, only Excel's own "we found a problem, attempt recovery?" dialog on open.

**Why it happens:**
openpyxl's file model doesn't fully round-trip every advanced Excel feature; "load an existing complex workbook, tweak it, save it back" is the exact operation the linked issue documents as unsafe. The instinct to open the sample WBS directly (to "match its layout") is the highest-risk path.

**How to avoid:**
- Never open and re-save the user's sample WBS file. Instead, *read* it (with openpyxl in read-only mode, or even just visually via Read) purely to learn the column names/order, then build a **brand-new** `openpyxl.Workbook()` from scratch with matching headers — this sidesteps the entire corruption class because nothing complex is ever round-tripped.
- Write only static values (task name, effort, confidence, etc.) — no formulas — since openpyxl doesn't evaluate them anyway and a formula with no cached value will show blank/zero in some readers.
- Save via a temp file + atomic rename (`os.replace`) so a failed write never leaves a half-written/corrupt file where the output was expected.
- Keep formatting minimal (column widths, header bold, maybe a header fill) — avoid replicating merged cells, conditional formatting, or complex styles from a sample file; those are exactly the openpyxl-fragile features and add no value to a client deliverable that just needs to be readable.

**Warning signs:**
- The command's plumbing code opens the *user-provided* sample WBS file in write mode, or overwrites it in place.
- The output Excel uses formulas rather than pre-computed values.
- The output file has merged cells, pivot tables, or copied conditional formatting from a sample.

**Phase to address:**
The WBS/Excel-generation phase (Deliverable 4) — this is a code-correctness issue, not a reasoning one, so it should be locked down with a simple, explicit implementation rule (new workbook, static values, temp-file-then-rename) rather than left to be "figured out" during that phase's build.

---

### Pitfall 8: False-precision, anchored effort/FTE estimates

**What goes wrong:**
The WBS (Deliverable 4) and team allocation (Deliverable 6) ask for effort estimates and FTE numbers. LLMs exhibit strong anchoring bias — in one study, model outputs shifted toward an arbitrary anchor value roughly 88% of the time — and tend to produce specific-looking numbers ("14.5 person-days," "0.75 FTE for 6 weeks") that convey false confidence for what is, at this stage of an RFP response, an inherently rough estimate. A client-facing WBS full of decimal-precision estimates with no stated confidence looks either naive or dishonest once actual delivery reveals the real effort.

**Why it happens:**
LLMs pattern-match on how estimates "look" in training data (spreadsheets full of confident numbers) rather than reasoning probabilistically; there's no explicit instruction in a naive prompt to express uncertainty, and PROJECT.md's own WBS requirement ("tasks, effort estimates, and confidence") already anticipates this by asking for a confidence field — that field must actually be used honestly, not populated pro forma.
- If a sample WBS is provided, whatever precision/format it used can anchor all new estimates toward its style even when unwarranted.

**How to avoid:**
- Use ranges or T-shirt-size-derived ranges (e.g., "3–5 days") rather than single decimal numbers, and make the confidence column mean something concrete (e.g., "Low confidence — RFP does not specify data volume, assumed small-to-medium") rather than a generic High/Med/Low with no rationale.
- Instruct the model explicitly to generate its own estimate reasoning (what assumptions drive the number) *before* looking at any sample WBS's existing numbers, to avoid anchoring on the sample's precision or scale.
- Cross-check WBS total effort against the team allocation's FTE × timeline — if they don't roughly agree, that's a concrete, checkable consistency signal (ties back to Pitfall 3).

**Warning signs:**
- Every task has an oddly precise, non-round effort number.
- Confidence column is present but uniformly "Medium" with no accompanying rationale.
- WBS total effort and team-allocation total capacity don't reconcile.

**Phase to address:**
WBS phase (Deliverable 4) and team-allocation phase (Deliverable 6) — needs an explicit "state your assumption behind each estimate" instruction and the cross-check mentioned in Pitfall 3.

---

### Pitfall 9: Checkpoint/state loss across the approve-revise-redo pauses

**What goes wrong:**
The workflow requires pausing after each of six deliverables (and a special pause for clarification answers), with approve/revise/redo. If the six-deliverable run spans a long session, context compaction, or is resumed later (or interrupted), a naive design that keeps all prior state only in the conversation's live context risks losing earlier deliverables' content, the assumptions ledger (Pitfall 2), or the clarification answers when the model needs to reference them for a later deliverable or a "redo."

**Why it happens:**
The project deliberately avoids a database (per Out of Scope) and reasoning is in-session, so persistence naturally wants to live in conversation context — which is exactly the resource most likely to be compacted, truncated, or reset between a long multi-hour or multi-day session.

**How to avoid:**
- Persist every approved deliverable to disk immediately after approval (as PROJECT.md already implies with "per-run output folder") — not just held in conversation memory. On redo/resume, the command should re-read the on-disk approved deliverables plus the RFP, rather than relying on conversation memory to still contain them.
- Persist the clarification Q&A and the assumptions ledger as their own small files in the output folder too — they're the primary cross-deliverable dependency and must survive a session restart.
- Make the command idempotent: re-running `/analyze-rfp` against an output folder that already has some approved deliverables should resume from the next un-approved one, not restart from scratch or silently redo earlier work.

**Warning signs:**
- A "redo" of Deliverable 5 doesn't reflect a clarification answer given three deliverables earlier.
- Resuming a session after a break produces deliverables that contradict earlier approved ones.
- No on-disk artifact exists until the very end of the whole run (a sign state lives only in-memory).

**Phase to address:**
The command/orchestration phase (should be one of the earliest phases, since every deliverable phase depends on this persistence contract existing first).

---

### Pitfall 10: Over-engineering the checkpoint/orchestration layer past the 4h budget

**What goes wrong:**
It's tempting to build a general-purpose "workflow engine" — a state machine, a plugin system for deliverables, a configurable pipeline — to elegantly solve checkpointing, reusability, and the rubric-grading fallback all at once. Given the explicit ~4h build budget and "simplicity outranks sophistication" constraint, this is the most likely way to blow the timeline without adding client-facing value.

**Why it happens:**
Six deliverables with pauses and revise/redo naturally look like a state machine, which invites building one properly rather than hardcoding a simple linear sequence with a small number of states (pending/approved/needs-revision).

**How to avoid:**
- Hardcode the six-deliverable sequence and the three checkpoint actions (approve/revise/redo) directly in the command's instructions/plumbing rather than building a generic, configurable engine — there are exactly six deliverables and they're fixed by the domain (SA response workflow), so generality buys nothing here.
- Let "reusable for the next RFP" mean *parameterized by RFP path and output folder*, not *architecturally abstracted*. Reusability here is about not hardcoding this RFP's client name/content into the command, not about building a plugin framework.
- Resist adding configuration options (custom deliverable sets, alternate orchestration modes) unless a requirement explicitly asks for them.

**Warning signs:**
- Time spent designing an abstract "Deliverable" interface/class before any actual deliverable content logic exists.
- Config files or flags for behavior nothing in PROJECT.md's Active requirements asked for.

**Phase to address:**
Command/orchestration phase — should be scoped explicitly as "linear six-step script with three checkpoint actions," not as a framework, in the phase plan itself.

---

### Pitfall 11: Rubric-grading fallback becomes a second hallucination surface

**What goes wrong:**
PROJECT.md requires grading each deliverable against an evaluation rubric file when present, falling back to grounding + consistency checks when absent. If the self-check step invents a plausible-sounding rubric score/rationale without genuinely re-deriving it from the rubric's actual criteria text, the grading becomes theater — confident-looking scores that don't reflect real compliance, which is the same hallucination failure mode as Pitfall 1, just applied to the QA step itself.

**Why it happens:**
Grading against a rubric is itself a generation task, and if the rubric file is long or the self-check step is rushed (same time-pressure dynamic as Pitfall 1), the model can produce a scorecard that looks rigorous without actually re-checking each criterion against the deliverable content.

**How to avoid:**
- Require the self-check to walk the rubric criterion-by-criterion (not holistically) and cite which part of the deliverable satisfies each one — same discipline as Pitfall 1's citation requirement, applied to grading.
- When no rubric is present, explicitly fall back to a fixed, small checklist (grounding: every claim tagged; consistency: cross-deliverable check from Pitfall 3) rather than an ad hoc "does this look good" judgment.

**Warning signs:**
- Rubric-graded output gives uniformly high scores regardless of rubric content.
- Grading rationale is generic ("meets requirements well") rather than tied to specific rubric line items.

**Phase to address:**
The self-check/QA mechanism, built once and reused by every deliverable phase — should be designed alongside Pitfall 1's tagging contract, not as an afterthought once deliverables already exist.

---

## Technical Debt Patterns

| Shortcut | Immediate Benefit | Long-term Cost | When Acceptable |
|----------|--------------------|-----------------|------------------|
| Opening and re-saving the user's sample WBS file directly instead of building a fresh workbook | Saves ~10 minutes of plumbing code | Risk of silently corrupting the user's original file (openpyxl round-trip corruption) | Never |
| Holding all deliverable state only in conversation context, no on-disk persistence until the end | Faster to build initially | Loses everything on compaction/interruption; breaks resume/redo | Never — persistence is cheap and required by "reusable, checkpointed" requirements |
| Single un-chunked `Read` call on the whole RFP PDF | Simple, one line | Silently truncates any RFP over ~20 pages, breaking grounding | Only acceptable if you've confirmed the RFP is short (check page count first, cheaply) |
| Generic Low/Med/High confidence on estimates with no stated rationale | Fast to fill in every WBS/risk row | Reads as arbitrary/untrustworthy to a client reviewer | Only as an MVP placeholder if immediately followed by the rationale-per-estimate pass |
| Building a generic "deliverable pipeline" abstraction | Feels more "properly engineered" | Blows the 4h budget for zero client-facing value | Never for this project's fixed six-deliverable scope |

## Integration Gotchas

| Integration | Common Mistake | Correct Approach |
|-------------|-----------------|-------------------|
| Claude Code native `Read` tool + PDF | Single call assumed to cover the whole document | Get page count first, chunk reads (~20 pages/call), track which pages/sections were actually covered |
| openpyxl + sample WBS spreadsheet | Open the sample file directly and modify/save it | Read the sample only to learn column layout; build a brand-new workbook with matching headers |
| openpyxl + formulas | Writing Excel formulas expecting them to "just work" when reopened by downstream tooling | Write static computed values; if a formula is wanted for the client, add it but also populate the cached value, and never rely on openpyxl to have computed it |
| Optional client-notes / rubric files | Assuming they exist and hard-failing or hallucinating content if absent | Explicit presence check with a graceful, documented fallback path (already specified in PROJECT.md — must actually be implemented that way) |

## Performance Traps

| Trap | Symptoms | Prevention | When It Breaks |
|------|----------|------------|-----------------|
| Whole-RFP-in-context for every deliverable pass | Slow, expensive turns; risk of context crowding out the assumptions ledger/prior deliverables | Keep a compact "Document Map" + extracted requirements list as the reusable artifact, re-reading raw PDF pages only when a specific citation is needed | RFPs beyond ~30–40 pages, or once several deliverables' worth of context has accumulated |
| Re-deriving architecture decisions from scratch in each downstream deliverable | Drift between deliverables (Pitfall 3) and repeated token cost | Extract a short "Architecture Decisions" list once after Deliverable 3 and reuse it verbatim | As soon as more than 2 downstream deliverables depend on the architecture |

## Security Mistakes

| Mistake | Risk | Prevention |
|---------|------|------------|
| Client-notes file or RFP content containing sensitive/confidential procurement data written into a shared or version-controlled location by default | Leaking a client's confidential RFP/bid data | Default output folder should be clearly local/git-ignored by convention; don't assume it's safe to commit outputs, and say so in the command's own guidance |
| Excel output embedding any macro or external link inadvertently copied from a sample file | Executable content smuggled into a client deliverable | Building a fresh workbook (per Pitfall 7) avoids this entirely — never copy macros/external references from a sample |

## UX Pitfalls

| Pitfall | User Impact | Better Approach |
|---------|-------------|-------------------|
| Silent partial PDF read (Pitfall 4) | User believes the whole RFP was analyzed when it wasn't | Always state "pages read: X of Y" visibly in Deliverable 1 |
| Vague revise requests with no structured re-entry point | User has to re-explain context every time they ask for a revision | Let "revise" accept freeform feedback but always re-show the specific deliverable section being changed, sourced against the same ledger/citations |
| Clarification questions that are generic/checklist-like rather than RFP-specific | User feels the tool didn't really read their document, loses trust before the main value (grounded deliverables) is delivered | Every clarification question must reference the specific RFP section/ambiguity that prompted it, not a generic "what is your budget?" |
| Excel output that doesn't match a provided sample's column order/naming | User has to manually reformat before sending to their own template-consuming process | Explicitly diff the sample's header row against the generated file's header row as a self-check before presenting Deliverable 4 |

## "Looks Done But Isn't" Checklist

- [ ] **RFP-sourced tagging:** Often "looks" complete because every line has a tag, but verify: does every RFP-sourced tag have an actual page/section citation, not just the tag itself?
- [ ] **Full-document coverage:** Often missing pages beyond the first Read call — verify the deliverable states total pages read vs total pages in the PDF, and they match.
- [ ] **Cross-deliverable consistency:** Often looks fine deliverable-by-deliverable but drifts in aggregate — verify every architecture component named in Deliverable 3 has a corresponding line in the WBS (4), risk register (5), and team plan (6).
- [ ] **WBS Excel integrity:** Often opens fine right after generation but verify: open the actual output file (not just inspect the generation code) and confirm no formula-shows-as-zero issues, no corrupted-file warning, and the sample's column layout (if provided) is matched.
- [ ] **Estimate honesty:** Often has a confidence column populated but empty of meaning — verify each Low/Medium confidence estimate has an accompanying one-line rationale, not just a label.
- [ ] **Resumability:** Often works in a single unbroken session but verify: kill the session mid-run after 2–3 approved deliverables, restart, and confirm it resumes correctly rather than restarting or losing the assumptions ledger.
- [ ] **Reusability:** Often only tested against the one RFP used during development — verify a second, structurally different RFP (different length, different section headings) runs end-to-end with no code changes.

## Recovery Strategies

| Pitfall | Recovery Cost | Recovery Steps |
|---------|----------------|-----------------|
| Hallucinated/unsourced claim discovered post-approval | LOW | Re-run the self-check specifically against the flagged claim, correct or convert to assumption/missing-info, regenerate just that section, re-approve |
| openpyxl-corrupted Excel output | LOW | Since the workbook is always built fresh (per Pitfall 7 prevention), simply regenerate it from the persisted WBS data — no user file was ever at risk if the prevention rule was followed |
| Cross-deliverable inconsistency found late (e.g., after Deliverable 6) | MEDIUM | Run the consistency pass, identify every deliverable touched by the mismatch, regenerate only the affected sections referencing the now-corrected Architecture Decisions list, re-approve each |
| Discovered mid-run that the RFP was only partially read (long PDF) | MEDIUM | Re-run ingestion with proper chunking for the remaining pages, update the Document Map, re-run the self-check on already-approved deliverables to see if new pages contradict or add to them, flag any that need revising |
| Session interrupted mid-deliverable with no persisted partial state | LOW (if Pitfall 9 prevention followed) | Re-invoke the command; it detects the last fully-approved deliverable on disk and resumes from the next one |

## Pitfall-to-Phase Mapping

| Pitfall | Prevention Phase | Verification |
|---------|--------------------|----------------|
| Silent invented client facts (1) | Shared deliverable-format + self-check design phase (before any deliverable content phase) | Spot-check a sample deliverable: every RFP-sourced tag has a real, correct citation |
| Tag theater / stale assumptions (2) | Clarification Q&A phase + each downstream deliverable phase | After a clarification answer is given, confirm the relevant downstream deliverable actually changed |
| Cross-deliverable drift (3) | Dedicated consistency-check step, run after architecture (Deliverable 3) and again after team allocation (Deliverable 6) | Every technology/component in the diagrams traces to a WBS task, a role, and (if risky) a risk entry |
| Long-RFP silent under-read (4) | PDF ingestion phase (first phase) | Deliverable 1 states "pages read: X of Y" and X equals the PDF's actual page count |
| Table/column garbling (5) | Ingestion phase + clarification-questions phase | Ambiguous table reads surface as clarification questions, not silent guesses |
| Scanned/image PDF degradation (6) | Ingestion phase | A visible caveat appears if OCR-quality issues are detected |
| openpyxl corruption (7) | WBS/Excel-generation phase (Deliverable 4) | Output workbook opens cleanly in Excel with no repair dialog; sample file untouched on disk |
| False-precision estimates (8) | WBS phase (4) + team-allocation phase (6) | Every estimate has a one-line rationale; WBS effort total reconciles with team FTE × timeline |
| Checkpoint/state loss (9) | Command/orchestration phase (earliest phase) | Kill-and-resume test passes; assumptions ledger and clarification answers survive a restart |
| Over-engineered orchestration (10) | Command/orchestration phase (earliest phase) | Orchestration code/instructions stay a short linear sequence, no abstraction layer with zero current requirement backing it |
| Rubric-grading theater (11) | Self-check/QA design phase | Rubric-graded scorecards cite specific rubric line items, not generic praise |

## Sources

- [GitHub Issue #22044 — anthropics/claude-code: "xlsx skill should warn about openpyxl corrupting complex Excel files"](https://github.com/anthropics/claude-code/issues/22044) — MEDIUM confidence (official Anthropic repo, first-party bug report with reproduction detail)
- [openpyxl official docs — Simple Formulae](https://openpyxl.readthedocs.io/en/3.1/simple_formulae.html) — MEDIUM confidence (official library documentation)
- [PyTutorial — Python openpyxl Troubleshooting Guide](https://pytutorial.com/python-openpyxl-troubleshooting-guide/) — LOW confidence (uncorroborated web source, consistent with official docs)
- [Claude Platform Docs — PDF support](https://platform.claude.com/docs/en/build-with-claude/pdf-support) — MEDIUM confidence (official Anthropic documentation)
- [AgentPatch — Claude Code Read PDF: What Works, What Doesn't](https://agentpatch.ai/blog/claude-code-read-pdf/) — LOW confidence (third-party blog, used to corroborate page-limit behavior described in official docs)
- [GitHub Issue #13518 — anthropics/claude-code: "PDF too large" error](https://github.com/anthropics/claude-code/issues/13518) — MEDIUM confidence (official Anthropic repo, corroborates page/size limits)
- [GitHub Issue #30546 — anthropics/claude-code: Context-aware PDF/image handling proposal](https://github.com/anthropics/claude-code/issues/30546) — MEDIUM confidence (official Anthropic repo, corroborates current Read-tool limitations being an open, known gap)
- Docling project — [Issue #2067: Multi-column layout extraction fails](https://github.com/docling-project/docling/issues/2067) — LOW confidence (third-party project, general corroboration of multi-column PDF extraction difficulty)
- Academic/industry sources on anchoring bias in LLM-generated estimates and software effort estimation (arXiv papers on LLM cognitive bias, effort estimation anchoring) — LOW confidence, uncorroborated by official source but consistent across multiple independent studies
- General web sources on LLM hallucination taxonomy and RAG/grounding mitigation (Atlan, Tetrate, Airbyte explainer articles) — LOW confidence, used only for the general taxonomy framing in Pitfall 1, not for domain-specific claims

---
*Pitfalls research for: Claude-Code-native RFP Analyzer (greenfield milestone)*
*Researched: 2026-07-08*
