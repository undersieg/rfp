"""Generate the sample/demo inputs: rfp.pdf, wbs_example.xlsx, answers template.

Run once: python scripts/gen_sample_inputs.py
Keeps binary demo inputs reproducible from source. No LLM.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from src.md_to_pdf import md_to_pdf

# 1) RFP markdown -> PDF (demonstrates the real PDF ingestion path)
md_to_pdf(str(ROOT / "input" / "rfp.md"), str(ROOT / "input" / "rfp.pdf"))
print("rfp.pdf written")

# 2) Sample WBS with NON-default columns to prove column mirroring works
wb = Workbook()
ws = wb.active
ws.title = "WBS"
cols = ["ID", "Phase", "Activity", "Detail", "Depends On",
        "Owner Role", "Effort (MD)", "Confidence", "Source"]
for j, c in enumerate(cols, 1):
    cell = ws.cell(1, j, c)
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="404040")
ws.cell(2, 1, "1.1")
ws.cell(2, 2, "Discovery")
ws.cell(2, 3, "Requirements workshop")
ws.cell(2, 4, "Confirm scope with client")
ws.cell(2, 6, "Business Analyst")
ws.cell(2, 7, "5")
ws.cell(2, 8, "M")
wb.save(str(ROOT / "input" / "wbs_example.xlsx"))
print("wbs_example.xlsx written (custom columns)")

# 3) Answers template (blank — the human fills it at the gate)
ans = ROOT / "input" / "answers" / "answers.md"
ans.parent.mkdir(parents=True, exist_ok=True)
if not ans.exists():
    ans.write_text("# Answers to clarification questions\n\n"
                   "Write each answer beneath its question ID (e.g. `Q-01: ...`).\n"
                   "Then run /resume in the Claude Code session.\n")
    print("answers.md template written")
else:
    print("answers.md already exists — left unchanged")
