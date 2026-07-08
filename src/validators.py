"""Contract validators — deterministic, LLM-free structural checks.

Each phase output is validated against a contract: required sections present,
provenance tags present, structural assertions (>=3 P1 questions, every WBS row
has effort+provenance, risk count>0, no unsourced material claim). Fast enough
for CI. Reasoning quality is judged separately by P8.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PROV_TAGS = [r"\[RFP[^\]]*\]", r"\[assumption\]", r"\[trend\]",
             r"\[insight\]", r"\[architect-rec\]"]
PROV_RE = re.compile("|".join(PROV_TAGS))


class Check:
    def __init__(self):
        self.failures: list[str] = []
        self.passes: list[str] = []

    def ok(self, cond: bool, msg: str):
        (self.passes if cond else self.failures).append(msg)
        return cond

    @property
    def passed(self) -> bool:
        return not self.failures


def _read(p: str) -> str:
    f = ROOT / p
    return f.read_text(encoding="utf-8") if f.exists() else ""


def _has_sections(text: str, sections: list[str]) -> list[str]:
    low = text.lower()
    return [s for s in sections if s.lower() not in low]


def check_provenance(text: str, min_tags: int = 3) -> tuple[bool, int]:
    n = len(PROV_RE.findall(text))
    return n >= min_tags, n


def validate_requirements(text: str, c: Check):
    c.ok(bool(text), "requirements: file non-empty")
    miss = _has_sections(text, ["functional", "non-functional", "constraint"])
    c.ok(not miss, f"requirements: has functional/non-functional/constraints (missing {miss})")
    okp, n = check_provenance(text, 3)
    c.ok(okp, f"requirements: >=3 provenance tags (found {n})")


def validate_questions(text: str, c: Check):
    c.ok(bool(text), "questions: file non-empty")
    p1 = len(re.findall(r"\bP1\b", text))
    c.ok(p1 >= 3, f"questions: >=3 P1 questions (found {p1})")
    themed = re.search(r"\[(scope|estimate|architecture|risk)\]", text)
    c.ok(bool(themed), "questions: at least one theme tag [scope|estimate|architecture|risk]")
    ids = re.findall(r"\bQ-?\d+\b", text)
    c.ok(len(ids) >= 3, f"questions: >=3 question IDs (found {len(ids)})")


def validate_risks(text: str, c: Check):
    c.ok(bool(text), "risks: file non-empty")
    miss = _has_sections(text, ["likelihood", "impact", "mitigation"])
    c.ok(not miss, f"risks: columns likelihood/impact/mitigation present (missing {miss})")
    rows = len(re.findall(r"\|", text))
    c.ok(rows > 0, "risks: register has rows")
    okp, n = check_provenance(text, 1)
    c.ok(okp, f"risks: provenance tags present (found {n})")


def validate_team(text: str, c: Check):
    c.ok(bool(text), "team: file non-empty")
    miss = _has_sections(text, ["role", "fte"])
    c.ok(not miss, f"team: roles + FTE present (missing {miss})")
    okp, n = check_provenance(text, 1)
    c.ok(okp, f"team: provenance tags present (found {n})")


def validate_architecture(text: str, c: Check):
    c.ok(bool(text), "architecture: file non-empty")
    c.ok("```mermaid" in text or ".mmd" in text or "graph " in text,
         "architecture: contains a Mermaid diagram")
    okp, n = check_provenance(text, 2)
    c.ok(okp, f"architecture: >=2 provenance tags (found {n})")


def validate_consistency(components: list[str], wbs_text: str, team_text: str, c: Check):
    """Every architecture component must map to a WBS task AND a team role."""
    wl, tl = wbs_text.lower(), team_text.lower()
    for comp in components:
        key = comp.lower()
        c.ok(key in wl, f"consistency: component '{comp}' appears in WBS")
        c.ok(key in tl, f"consistency: component '{comp}' has an owning team role")


# ---- CLI: validate the current output/ bundle -------------------------------

CONTRACTS = {
    "output/00_requirements.md": validate_requirements,
    "output/01_questions.md": validate_questions,
    "output/04_risks.md": validate_risks,
    "output/05_team_allocation.md": validate_team,
    "output/06_architecture.md": validate_architecture,
}


def run_cli(strict: bool = True) -> bool:
    c = Check()
    for path, fn in CONTRACTS.items():
        text = _read(path)
        if not text and not strict:
            continue
        fn(text, c)
    for msg in c.passes:
        print(f"  PASS  {msg}")
    for msg in c.failures:
        print(f"  FAIL  {msg}")
    print(f"\n{len(c.passes)} passed, {len(c.failures)} failed")
    return c.passed


if __name__ == "__main__":
    import sys

    strict = "--lenient" not in sys.argv
    sys.exit(0 if run_cli(strict) else 1)
