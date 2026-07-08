"""Utility: render a markdown-ish RFP to a simple multi-page PDF (reportlab).

Lets the project demo the real 'PDF input' path (native Read / pypdf extraction)
from a git-diffable markdown source. NOT part of the reasoning pipeline; no LLM.

Usage: python -m src.md_to_pdf input/rfp.md input/rfp.pdf
"""
from __future__ import annotations

import sys
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


def md_to_pdf(md_path: str, pdf_path: str) -> str:
    text = Path(md_path).read_text(encoding="utf-8")
    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("h1", parent=styles["Heading1"], fontSize=16, spaceAfter=10)
    h2 = ParagraphStyle("h2", parent=styles["Heading2"], fontSize=13, spaceBefore=8)
    body = ParagraphStyle("body", parent=styles["BodyText"], fontSize=10, leading=14)
    flow = []
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line:
            flow.append(Spacer(1, 4))
            continue
        esc = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        esc = esc.replace("**", "")
        if line.startswith("# "):
            flow.append(Paragraph(esc[2:], h1))
        elif line.startswith("## "):
            flow.append(Paragraph(esc[3:], h2))
        elif line.startswith("- "):
            flow.append(Paragraph("• " + esc[2:], body))
        else:
            flow.append(Paragraph(esc, body))
    doc = SimpleDocTemplate(pdf_path, pagesize=A4,
                            leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=2 * cm, bottomMargin=2 * cm)
    doc.build(flow)
    return pdf_path


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "input/rfp.md"
    dst = sys.argv[2] if len(sys.argv) > 2 else "input/rfp.pdf"
    print("Wrote", md_to_pdf(src, dst))
