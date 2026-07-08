"""Deliverable 4 plumbing: WBS JSON -> styled .xlsx (openpyxl). NO LLM.

Reads a WBS JSON (produced by Claude in-session during P5) and writes a valid,
openable workbook. If input/wbs_example.xlsx is present, mirror ITS header row
(read-only, header row only — never mutate the sample). Otherwise use the
default schema. Built fresh, written atomically.

Usage: python -m src.write_wbs <wbs.json> [-o output/03_wbs.xlsx]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent

DEFAULT_COLUMNS = [
    "WBS ID", "Workstream", "Task", "Description", "Dependencies",
    "Role", "Est. Effort (person-days)", "Confidence (H/M/L)", "Provenance",
]
# map default header -> json key
KEYMAP = {
    "WBS ID": "id", "Workstream": "workstream", "Task": "task",
    "Description": "description", "Dependencies": "dependencies", "Role": "role",
    "Est. Effort (person-days)": "effort", "Confidence (H/M/L)": "confidence",
    "Provenance": "provenance",
}


def sample_headers(xlsx: Path) -> list[str] | None:
    if not xlsx.exists():
        return None
    wb = load_workbook(str(xlsx), read_only=True, data_only=True)
    ws = wb.active
    headers = [str(c.value).strip() for c in next(ws.iter_rows(max_row=1)) if c.value]
    wb.close()
    return headers or None


def _cell_for(header: str, row: dict) -> str:
    # 1) exact header match — P5 keys rows by the sample's real headers when mirroring
    if header in row:
        return row[header]
    # 2) default-schema key map
    key = KEYMAP.get(header)
    if key and key in row:
        return row[key]
    # 3) fuzzy: normalized header text against row keys
    norm = header.lower().split("(")[0].strip()
    for k, v in row.items():
        if k.lower() in norm or norm in k.lower():
            return v
    return ""


def write_wbs(wbs_json: str, out: str = "output/03_wbs.xlsx",
              example: str | None = None) -> str:
    data = json.loads((ROOT / wbs_json).read_text() if not Path(wbs_json).is_absolute()
                      else Path(wbs_json).read_text())
    rows = data["rows"] if isinstance(data, dict) else data

    ex_path = ROOT / (example or "input/wbs_example.xlsx")
    columns = sample_headers(ex_path) or DEFAULT_COLUMNS
    mirrored = columns is not DEFAULT_COLUMNS and sample_headers(ex_path) is not None

    wb = Workbook()
    ws = wb.active
    ws.title = "WBS"
    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(bold=True, color="FFFFFF")
    for j, col in enumerate(columns, start=1):
        cell = ws.cell(row=1, column=j, value=col)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
    for i, row in enumerate(rows, start=2):
        for j, col in enumerate(columns, start=1):
            ws.cell(row=i, column=j, value=_cell_for(col, row))
    ws.freeze_panes = "A2"
    for j, col in enumerate(columns, start=1):
        width = max(12, min(48, max([len(str(col))] +
                    [len(str(_cell_for(col, r))) for r in rows]) + 2))
        ws.column_dimensions[get_column_letter(j)].width = width

    # Rollup sheet: effort per workstream + total
    roll = wb.create_sheet("Rollup")
    roll.cell(row=1, column=1, value="Workstream").font = Font(bold=True)
    roll.cell(row=1, column=2, value="Total Effort (person-days)").font = Font(bold=True)
    totals: dict[str, float] = {}
    for r in rows:
        ws_name = r.get("workstream", "General")
        try:
            eff = float(str(r.get("effort", "0")).split("-")[-1].split()[0])
        except (ValueError, IndexError):
            eff = 0.0
        totals[ws_name] = totals.get(ws_name, 0.0) + eff
    for i, (name, tot) in enumerate(totals.items(), start=2):
        roll.cell(row=i, column=1, value=name)
        roll.cell(row=i, column=2, value=tot)
    last = len(totals) + 2
    roll.cell(row=last, column=1, value="TOTAL").font = Font(bold=True)
    roll.cell(row=last, column=2, value=sum(totals.values())).font = Font(bold=True)
    roll.column_dimensions["A"].width = 28
    roll.column_dimensions["B"].width = 28

    out_path = ROOT / out
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_path.with_suffix(".xlsx.tmp")
    wb.save(str(tmp))
    tmp.replace(out_path)
    print(f"Wrote {out} ({len(rows)} tasks, {len(columns)} cols, "
          f"{'mirrored sample' if mirrored else 'default schema'}).")
    if not mirrored:
        print("NOTE: no input/wbs_example.xlsx — used default WBS schema.")
    return str(out_path)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    src = args[0] if args else "state/wbs.json"
    out = "output/03_wbs.xlsx"
    if "-o" in sys.argv:
        out = sys.argv[sys.argv.index("-o") + 1]
    write_wbs(src, out)
