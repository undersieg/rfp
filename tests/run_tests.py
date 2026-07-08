#!/usr/bin/env python
"""LLM-free contract + plumbing test harness. Runs in seconds. No frameworks.

  .venv/bin/python tests/run_tests.py            # plumbing + fixture + output contracts
  .venv/bin/python tests/run_tests.py --plumbing # skip output/ contract checks

Every test is a `test_*` function using asserts (also importable by pytest if it
ever gets installed). The __main__ runner needs no dependencies.
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import ingest, retrieval, validators, write_wbs  # noqa: E402
from src import eval_scorecard  # noqa: E402

FIXTURE = ROOT / "tests" / "fixtures" / "tiny_rfp.md"


# ---- Plumbing tests (always run) --------------------------------------------

def test_ingest_chunks_and_sections():
    pages = ingest.read_pages(FIXTURE)
    chunks = ingest.build_chunks(pages)
    assert len(chunks) >= 6, f"expected >=6 chunks, got {len(chunks)}"
    sections = {c["section"] for c in chunks}
    assert any("Functional" in s for s in sections), sections
    assert any("Integration" in s for s in sections), sections
    # every chunk carries a page + section span (provenance)
    assert all(c["page"] >= 1 and c["section"] for c in chunks)


def test_ingest_writes_index_and_query():
    ingest.ingest(str(FIXTURE))
    retrieval._load.cache_clear()
    hits = retrieval.query("LDAP authentication directory", k=3)
    assert hits, "no retrieval hits"
    assert "Integration" in hits[0]["section"], hits[0]
    assert retrieval.citation(hits[0]).startswith("[RFP §")


def test_scanned_warning_flags_empty():
    assert ingest.scanned_warning(["", "  "]) is True
    assert ingest.scanned_warning(["x" * 500]) is False


def test_write_wbs_default_and_mirrored():
    rows = {"rows": [
        {"id": "1.1", "workstream": "Build", "task": "Login",
         "description": "d", "dependencies": "-", "role": "Dev",
         "effort": "3-5", "confidence": "M", "provenance": "[RFP §3]"},
    ]}
    with tempfile.TemporaryDirectory() as d:
        j = Path(d) / "w.json"
        j.write_text(json.dumps(rows))
        out = Path(d) / "w.xlsx"
        write_wbs.write_wbs(str(j), out=str(out), example="does-not-exist.xlsx")
        from openpyxl import load_workbook
        wb = load_workbook(str(out))
        assert wb.sheetnames == ["WBS", "Rollup"]
        headers = [c.value for c in wb["WBS"][1]]
        assert headers == write_wbs.DEFAULT_COLUMNS
        assert wb["WBS"]["A2"].value == "1.1"


def test_wbs_mirrors_sample_headers_when_present():
    sample = ROOT / "input" / "wbs_example.xlsx"
    if not sample.exists():
        return  # sample optional
    headers = write_wbs.sample_headers(sample)
    assert headers and "ID" in headers[0].upper() or headers  # non-empty


def test_provenance_regex():
    ok, n = validators.check_provenance(
        "The client needs HA [RFP §4]. We assume Azure [assumption].", 2)
    assert ok and n == 2


def test_answers_parsing():
    from src.controller import _parse_answers
    parsed = _parse_answers("Q-01: yes azure\n\nQ-02: 5000 tps\nmore detail")
    assert parsed["Q-01"] == "yes azure"
    assert "5000 tps" in parsed["Q-02"]


def test_eval_scorecard_runs():
    sc = eval_scorecard.score()
    assert 1.0 <= sc["total"] <= 5.0
    for cat in ("engineering", "human", "ai"):
        assert 1.0 <= sc[cat]["score"] <= 5.0


# ---- Output contract tests (skipped if a deliverable is absent) -------------

def test_output_contracts_if_present():
    c = validators.Check()
    checks = {
        "output/00_requirements.md": validators.validate_requirements,
        "output/01_questions.md": validators.validate_questions,
        "output/04_risks.md": validators.validate_risks,
        "output/05_team_allocation.md": validators.validate_team,
        "output/06_architecture.md": validators.validate_architecture,
    }
    ran = 0
    for path, fn in checks.items():
        f = ROOT / path
        if f.exists():
            fn(f.read_text(encoding="utf-8"), c)
            ran += 1
    if ran == 0:
        print("    (no deliverables yet — output contracts skipped)")
        return
    assert c.passed, "output contract failures:\n  " + "\n  ".join(c.failures)


def main():
    only_plumbing = "--plumbing" in sys.argv
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_") and callable(v)]
    if only_plumbing:
        tests = [t for t in tests if "output_contracts" not in t.__name__]
    passed = failed = 0
    for t in tests:
        try:
            t()
            print(f"  PASS  {t.__name__}")
            passed += 1
        except AssertionError as e:
            print(f"  FAIL  {t.__name__}: {e}")
            failed += 1
        except Exception as e:  # noqa: BLE001
            print(f"  ERROR {t.__name__}: {type(e).__name__}: {e}")
            failed += 1
    _restore_project_index()
    print(f"\n{passed} passed, {failed} failed")
    return 1 if failed else 0


def _restore_project_index():
    """Tests ingest the fixture into the shared state/index.json — put the real
    project's index back so /test is non-destructive to a live run."""
    run = ROOT / "state" / "run.json"
    if not run.exists():
        return
    try:
        rfp = json.loads(run.read_text())["inputs"]["rfp"]
        ingest.ingest(rfp)
        retrieval._load.cache_clear()
    except Exception:  # noqa: BLE001
        pass


if __name__ == "__main__":
    sys.exit(main())
