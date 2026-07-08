"""/eval — deterministic, LLM-free rubric-mapped scorecard + regression guard.

Computes structural PROXIES for the evaluation rubric (docs/evaluation.md) from
the current output/ bundle and state, prints a scorecard on the 1–5 scale, and
saves state/scorecard.json. If a previous scorecard exists, prints the delta so
regressions surface (A/B of prompt versions). This never calls an LLM — the
qualitative judgement is P8 /selfscore.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from . import validators as V

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
SCORECARD = ROOT / "state" / "scorecard.json"

DELIVERABLES = {
    "requirements": "00_requirements.md",
    "questions": "01_questions.md",
    "diagrams": "02_diagrams",
    "wbs": "03_wbs.xlsx",
    "risks": "04_risks.md",
    "team": "05_team_allocation.md",
    "architecture": "06_architecture.md",
    "selfscore": "99_selfscore.md",
}
KEY_QUESTION_TOPICS = ["sla", "rto", "rpo", "integration", "security", "complian",
                       "budget", "timeline", "volume", "user", "cloud", "on-prem"]


def _read(name: str) -> str:
    p = OUT / name
    return p.read_text(encoding="utf-8") if p.exists() else ""


def _clamp(x: float) -> float:
    return round(max(1.0, min(5.0, x)), 2)


def score() -> dict:
    present = {k: (OUT / v).exists() for k, v in DELIVERABLES.items()}
    req, ques, risks = _read("00_requirements.md"), _read("01_questions.md"), _read("04_risks.md")
    team, arch = _read("05_team_allocation.md"), _read("06_architecture.md")

    # --- AIResults proxies ---
    completeness = _clamp(1 + 4 * sum(present.values()) / len(present))
    all_text = req + ques + risks + team + arch
    tag_count = len(V.PROV_RE.findall(all_text))
    rfp_cites = len(re.findall(r"\[RFP[^\]]*\]", all_text))
    grounding = _clamp(1 + min(4, tag_count / 8) * 0.6 + min(4, rfp_cites / 6) * 0.4)
    open_assumptions = (OUT / "00_open_assumptions.md").exists()
    hallucination = _clamp(2 + (1.5 if rfp_cites > 0 else 0) +
                           (1 if open_assumptions else 0) +
                           (0.5 if "[assumption]" in all_text else 0))
    p1 = len(re.findall(r"\bP1\b", ques))
    topic_cov = sum(1 for t in KEY_QUESTION_TOPICS if t in ques.lower())
    q_quality = _clamp(1 + min(2, p1 / 3) + min(2, topic_cov / 4))
    components = _architecture_components(arch)
    haystack = (team + " " + risks).lower()
    mapped = sum(1 for comp in components if comp.lower() in haystack)
    consistency = _clamp(1 + 4 * (mapped / len(components)) if components else 3)

    ai = _avg([completeness, grounding, hallucination, q_quality, consistency])

    # --- HumanResults proxies (structural stand-ins for the human panel) ---
    traceability = _clamp(1 + (2 if rfp_cites > 0 else 0) + 1 +
                          (1 if consistency >= 3 else 0))
    rfp_fit = _clamp((grounding + consistency + traceability) / 3)
    correctness = hallucination
    q_assum = q_quality
    business = _clamp(1 + 4 * sum(present.values()) / len(present))
    human = _avg([business, rfp_fit, correctness, q_assum])

    # --- Engineering proxies ---
    measurement = _clamp(2 + (1 if (ROOT / "tests").exists() else 0) +
                         (1 if SCORECARD.exists() else 0) +
                         (1 if _prompt_versions() else 0))
    architecture_q = _clamp(2 + (1.5 if _phases_modular() else 0) +
                           (1.5 if (ROOT / ".claude" / "agents").exists() else 0))
    reusability = _clamp(3 + (1 if _params_per_run() else 0) +
                        (1 if _prompt_versions() else 0))
    metrics = json.loads((ROOT / "state" / "metrics.json").read_text()) \
        if (ROOT / "state" / "metrics.json").exists() else {}
    efficiency = _clamp(3 + (1 if metrics else 0) +
                       (1 if (ROOT / "state" / "index.json").exists() else 0))
    engineering = _avg([measurement, architecture_q, reusability, efficiency])

    total = round(0.50 * engineering + 0.30 * human + 0.20 * ai, 3)
    return {
        "total": total,
        "engineering": {"score": engineering, "MeasurementQuality": measurement,
                        "ArchitectureQuality": architecture_q, "Reusability": reusability,
                        "EfficiencyAndAutonomy": efficiency},
        "human": {"score": human, "BusinessUsefulness": business, "RfpFit": rfp_fit,
                  "Correctness": correctness, "QuestionsAndAssumptions": q_assum},
        "ai": {"score": ai, "CompletenessAndDepth": completeness,
               "GroundingAndRfpFaithfulness": grounding,
               "HallucinationControl": hallucination, "QuestionQuality": q_quality,
               "InternalConsistency": consistency},
        "signals": {"deliverables_present": sum(present.values()), "provenance_tags": tag_count,
                    "rfp_citations": rfp_cites, "p1_questions": p1,
                    "question_topics": topic_cov, "arch_components": len(components),
                    "components_mapped": mapped},
    }


def _architecture_components(text: str) -> list[str]:
    comps = re.findall(r"\*\*([A-Z][A-Za-z0-9 /\-]{2,30})\*\*", text)
    return list(dict.fromkeys(c.strip() for c in comps))[:12]


def _avg(xs):
    return _clamp(sum(xs) / len(xs))


def _prompt_versions():
    d = ROOT / "prompts"
    return d.exists() and any(re.search(r"\.v\d+\.md$", f.name) for f in d.glob("*.md"))


def _phases_modular():
    d = ROOT / "prompts"
    return d.exists() and len(list(d.glob("p*.md"))) >= 6


def _params_per_run():
    return (ROOT / "state" / "run.json").exists()


def main():
    sc = score()
    prev = json.loads(SCORECARD.read_text()) if SCORECARD.exists() else None
    print("=" * 58)
    print("  RFP ANALYZER — EVALUATION SCORECARD (deterministic /eval)")
    print("=" * 58)
    print(f"  TOTAL  {sc['total']:.2f} / 5"
          f"   (0.50·Eng + 0.30·Human + 0.20·AI)")
    for cat in ("engineering", "human", "ai"):
        block = sc[cat]
        print(f"\n  {cat.upper():<12} {block['score']:.2f}")
        for k, v in block.items():
            if k == "score":
                continue
            print(f"      {k:<28} {v:.2f}")
    print("\n  Signals:", json.dumps(sc["signals"]))
    if prev:
        d = round(sc["total"] - prev["total"], 3)
        flag = "REGRESSION" if d < 0 else ("improved" if d > 0 else "no change")
        print(f"\n  vs previous total {prev['total']:.2f}  ->  {d:+.3f} ({flag})")
    SCORECARD.write_text(json.dumps(sc, indent=2))
    print("=" * 58)
    return sc


if __name__ == "__main__":
    main()
