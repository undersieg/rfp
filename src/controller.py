"""Thin runner: sequences phases and owns state + the HALT GATE. NO LLM.

The reasoning for each phase is performed by Claude Code in-session (the slash
commands). This controller only manages state/run.json, the answers gate, and
idempotency — the plumbing that makes the pipeline resumable and testable.

Verbs:
  init --rfp <path>          create state/run.json
  ingest                     P0: build state/index.json, mark P0 done
  status                     print phase table + assumptions + metrics
  load-questions <json>      register P3 questions into run.json
  gate-fire                  write state/AWAITING_ANSWERS, snapshot answers hash
  resume-check               exit 0 if answers changed since gate, else 1 (blocked)
  record-answers             fold answers.md into state; unanswered P1 -> [assumption]
  phase-done <P> [--output f]
  next                       print next pending phase
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from . import rfp_state as st

ROOT = st.ROOT
OPEN_ASSUMPTIONS = ROOT / "output" / "00_open_assumptions.md"


def cmd_init(args):
    state = st.new_state(args.rfp, wbs_example=args.wbs_example)
    st.save(state)
    print(f"Initialized run '{state['run_id']}' for {args.rfp}.")


def cmd_ingest(args):
    from . import ingest as ing

    state = st.load()
    st.phase_start(state, "P0")
    idx = ing.ingest(state["inputs"]["rfp"])
    st.phase_done(state, "P0", output="state/index.json")
    st.save(state)
    print(f"P0 done: {idx['pages_read']}/{idx['total_pages']} pages, "
          f"{idx['n_chunks']} chunks, {len(idx['sections'])} sections.")
    if idx["scanned_warning"]:
        print("WARNING: RFP looks scanned/image-only.")


def cmd_status(args):
    state = st.load()
    print(f"Run: {state['run_id']}  (updated {state['updated_at']})")
    print(f"RFP: {state['inputs']['rfp']}")
    print("\nPhase              Status")
    for p in st.PHASES:
        ph = state["phases"][p]
        print(f"  {p} {st.PHASE_NAMES[p]:<34} {ph['status']}")
    gate = state["gate"]
    if gate["awaiting_answers"]:
        print("\n*** HALTED at P3 — awaiting answers in input/answers/answers.md ***")
    open_p1 = [a for a in state["assumptions"] if a.get("from_p1")]
    if open_p1:
        print(f"\nOpen P1 assumptions: {len(open_p1)}")
    m = st.METRICS_JSON
    if m.exists():
        met = json.loads(m.read_text())
        tot = sum(v.get("seconds") or 0 for v in met.values())
        print(f"\nTotal recorded phase time: {tot:.1f}s")


def cmd_load_questions(args):
    state = st.load()
    qs = json.loads(Path(args.json).read_text())
    state["questions"] = qs
    st.save(state)
    print(f"Registered {len(qs)} questions "
          f"({sum(1 for q in qs if q.get('priority') == 'P1')} P1).")


def cmd_gate_fire(args):
    state = st.load()
    ans = ROOT / state["inputs"]["answers"]
    ans.parent.mkdir(parents=True, exist_ok=True)
    if not ans.exists():
        ans.write_text("# Answers\n\nAnswer each question below its ID "
                       "(e.g. `Q-01: <answer>`). Then run /resume.\n")
    state["gate"]["awaiting_answers"] = True
    state["gate"]["fired_at"] = st.now()
    state["gate"]["answers_hash_at_gate"] = st.file_hash(ans)
    st.save(state)
    st.AWAITING.write_text(st.now())
    print("HALT GATE fired. Add answers to input/answers/answers.md, then /resume.")


def _parse_answers(text: str) -> dict:
    """Map `Q-01: ...` / `## Q-01` blocks to answers keyed by question ID."""
    answers: dict[str, str] = {}
    cur = None
    buf: list[str] = []
    id_re = re.compile(r"^\s*#*\s*(Q-?\d+)\b[:.)\-\s]*(.*)$", re.I)
    for line in text.splitlines():
        m = id_re.match(line)
        if m:
            if cur:
                answers[cur] = "\n".join(buf).strip()
            cur = m.group(1).upper().replace("Q", "Q-").replace("Q--", "Q-")
            buf = [m.group(2)] if m.group(2).strip() else []
        elif cur:
            buf.append(line)
    if cur:
        answers[cur] = "\n".join(buf).strip()
    return {k: v for k, v in answers.items() if v}


def cmd_resume_check(args):
    state = st.load()
    gate = state["gate"]
    if not gate["awaiting_answers"]:
        print("Not halted — nothing to resume.")
        return
    ans = ROOT / state["inputs"]["answers"]
    if not ans.exists():
        print("BLOCKED: input/answers/answers.md missing. Add answers, then /resume.")
        sys.exit(1)
    if st.file_hash(ans) == gate["answers_hash_at_gate"]:
        print("BLOCKED: answers unchanged since the gate fired. "
              "Fill in answers, then /resume.")
        sys.exit(1)
    print("OK: answers changed — safe to record and resume.")


def cmd_record_answers(args):
    state = st.load()
    ans = ROOT / state["inputs"]["answers"]
    parsed = _parse_answers(ans.read_text()) if ans.exists() else {}
    state["answers"] = parsed
    # unanswered P1 -> explicit assumption + surfaced list
    unanswered_p1 = []
    existing = {a["id"] for a in state["assumptions"]}
    for q in state["questions"]:
        if q.get("priority") == "P1" and q["id"] not in parsed:
            aid = f"A-{q['id']}"
            unanswered_p1.append(q)
            if aid not in existing:
                state["assumptions"].append({
                    "id": aid, "from_p1": True, "question_id": q["id"],
                    "text": f"Unanswered P1: {q['text']} — proceeding on a stated assumption.",
                    "status": "open",
                })
    state["gate"]["awaiting_answers"] = False
    st.phase_done(state, "P3", output="output/01_questions.md")
    st.save(state)
    if st.AWAITING.exists():
        st.AWAITING.unlink()
    _write_open_assumptions(state, unanswered_p1)
    print(f"Recorded {len(parsed)} answers. "
          f"{len(unanswered_p1)} unanswered P1 -> open assumptions.")


def _write_open_assumptions(state, unanswered_p1):
    OPEN_ASSUMPTIONS.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# Open Assumptions (unanswered P1 questions)\n",
             "These P1 questions were not answered at the gate. Downstream phases "
             "proceed on the explicit assumptions below — review before relying on them.\n"]
    if not unanswered_p1:
        lines.append("_None — all P1 questions were answered._\n")
    for q in unanswered_p1:
        lines.append(f"- **{q['id']}** ({q.get('theme','?')}): {q['text']}  \n"
                     f"  → `[assumption]` proceeding without this answer.")
    OPEN_ASSUMPTIONS.write_text("\n".join(lines))


def cmd_phase_done(args):
    state = st.load()
    st.phase_done(state, args.phase, output=args.output)
    st.save(state)
    print(f"{args.phase} marked done.")


def cmd_next(args):
    state = st.load()
    nxt = st.next_phase(state)
    print(nxt or "ALL DONE")


def main(argv=None):
    p = argparse.ArgumentParser(prog="controller")
    sub = p.add_subparsers(dest="cmd", required=True)

    q = sub.add_parser("init"); q.add_argument("--rfp", required=True)
    q.add_argument("--wbs-example", default=None); q.set_defaults(fn=cmd_init)
    sub.add_parser("ingest").set_defaults(fn=cmd_ingest)
    sub.add_parser("status").set_defaults(fn=cmd_status)
    q = sub.add_parser("load-questions"); q.add_argument("json"); q.set_defaults(fn=cmd_load_questions)
    sub.add_parser("gate-fire").set_defaults(fn=cmd_gate_fire)
    sub.add_parser("resume-check").set_defaults(fn=cmd_resume_check)
    sub.add_parser("record-answers").set_defaults(fn=cmd_record_answers)
    q = sub.add_parser("phase-done"); q.add_argument("phase"); q.add_argument("--output", default=None)
    q.set_defaults(fn=cmd_phase_done)
    sub.add_parser("next").set_defaults(fn=cmd_next)

    args = p.parse_args(argv)
    args.fn(args)


if __name__ == "__main__":
    main()
