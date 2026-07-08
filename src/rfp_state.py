"""Run state: the single source of truth on disk (state/run.json).

Plumbing only — NO LLM calls. Every phase reads/writes this so the run is
resumable: stop, add input, resume without redoing work.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE_DIR = ROOT / "state"
RUN_JSON = STATE_DIR / "run.json"
METRICS_JSON = STATE_DIR / "metrics.json"
AWAITING = STATE_DIR / "AWAITING_ANSWERS"

PHASES = ["P0", "P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"]
PHASE_NAMES = {
    "P0": "Ingest & Index",
    "P1": "Requirements Extract",
    "P2": "Gap & Risk Detection",
    "P3": "Questions to Client (HALT GATE)",
    "P4": "Architecture Synthesis & Diagrams",
    "P5": "WBS / Estimation",
    "P6": "Team Allocation",
    "P7": "Consistency Review",
    "P8": "Assemble & Self-Score",
}


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _today() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def slugify(text: str) -> str:
    import re

    s = re.sub(r"[^a-zA-Z0-9]+", "-", Path(text).stem.lower()).strip("-")
    return s or "rfp"


def file_hash(path: str | Path) -> str:
    p = Path(path)
    if not p.exists():
        return ""
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16]


def load() -> dict:
    if not RUN_JSON.exists():
        raise FileNotFoundError("No run.json — run `init` first.")
    return json.loads(RUN_JSON.read_text())


def save(state: dict) -> None:
    STATE_DIR.mkdir(exist_ok=True)
    state["updated_at"] = now()
    # atomic write
    tmp = RUN_JSON.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(state, indent=2, ensure_ascii=False))
    tmp.replace(RUN_JSON)


def new_state(rfp: str, context_dir: str = "input/context",
              wbs_example: str | None = None,
              answers: str = "input/answers/answers.md") -> dict:
    if wbs_example is None:
        cand = ROOT / "input" / "wbs_example.xlsx"
        wbs_example = str(cand.relative_to(ROOT)) if cand.exists() else None
    return {
        "run_id": f"rfp-{slugify(rfp)}-{_today()}",
        "created_at": now(),
        "updated_at": now(),
        "inputs": {
            "rfp": rfp,
            "context_dir": context_dir,
            "wbs_example": wbs_example,
            "answers": answers,
        },
        "phases": {p: {"status": "pending", "output": None,
                       "started_at": None, "finished_at": None,
                       "input_hash": None, "prompt_version": None}
                   for p in PHASES},
        "requirements": [],
        "assumptions": [],
        "questions": [],
        "answers": {},
        "gate": {"awaiting_answers": False, "fired_at": None,
                 "answers_hash_at_gate": None},
    }


def phase_start(state: dict, phase: str, prompt_version: str | None = None) -> None:
    ph = state["phases"][phase]
    ph["status"] = "running"
    ph["started_at"] = now()
    if prompt_version:
        ph["prompt_version"] = prompt_version


def phase_done(state: dict, phase: str, output: str | None = None) -> None:
    ph = state["phases"][phase]
    ph["status"] = "done"
    ph["finished_at"] = now()
    if output:
        ph["output"] = output
        ph["input_hash"] = file_hash(state["inputs"]["rfp"])
    _record_metric(state, phase, ph)


def _record_metric(state: dict, phase: str, ph: dict) -> None:
    metrics = {}
    if METRICS_JSON.exists():
        metrics = json.loads(METRICS_JSON.read_text())
    dur = None
    if ph.get("started_at") and ph.get("finished_at"):
        t0 = datetime.fromisoformat(ph["started_at"])
        t1 = datetime.fromisoformat(ph["finished_at"])
        dur = round((t1 - t0).total_seconds(), 1)
    metrics[phase] = {"seconds": dur, "finished_at": ph.get("finished_at")}
    METRICS_JSON.write_text(json.dumps(metrics, indent=2))


def next_phase(state: dict) -> str | None:
    for p in PHASES:
        if state["phases"][p]["status"] != "done":
            return p
    return None
