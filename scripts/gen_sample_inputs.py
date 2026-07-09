"""Stdlib-only text extraction from .docx / .pptx (both are ZIP+OOXML).

No external dependency — docx/pptx are ZIP archives of XML. We pull the text
runs in document order, preserve paragraph/heading/table/slide structure as
Markdown, and emit form-feed (\\f) page breaks so the RFP ingest pipeline
(src/ingest.py) can assign page numbers for citations.

Usage:
    python scripts/extract_office.py <file.docx|file.pptx>   # prints Markdown
"""
from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"


def _clean(text: str) -> str:
    text = text.replace("\xa0", " ")
    return re.sub(r"[ \t]+", " ", text).strip()


# ---------------------------------------------------------------- DOCX --------
def _docx_paragraph(p) -> tuple[str, str]:
    """Return (style, text) for a <w:p>. style is heading level or ''."""
    texts = []
    for t in p.iter(f"{W}t"):
        texts.append(t.text or "")
    for _br in p.iter(f"{W}tab"):
        pass
    txt = _clean("".join(texts))
    style = ""
    pStyle = p.find(f"{W}pPr/{W}pStyle")
    if pStyle is not None:
        val = pStyle.get(f"{W}val", "")
        m = re.search(r"[Hh]eading(\d)", val)
        if m:
            style = "#" * min(int(m.group(1)) + 1, 6)  # Heading1 -> ##
        elif val.lower() in ("title",):
            style = "#"
    return style, txt


def _docx_table(tbl) -> list[str]:
    rows = []
    for tr in tbl.findall(f"{W}tr"):
        cells = []
        for tc in tr.findall(f"{W}tc"):
            parts = []
            for p in tc.findall(f"{W}p"):
                _, t = _docx_paragraph(p)
                if t:
                    parts.append(t)
            cells.append(" ".join(parts).replace("|", "\\|"))
        if any(c.strip() for c in cells):
            rows.append("| " + " | ".join(cells) + " |")
    if rows:
        ncol = rows[0].count("|") - 1
        rows.insert(1, "|" + "|".join([" --- "] * ncol) + "|")
    return rows


def extract_docx(path: Path) -> str:
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml")
    root = ET.fromstring(xml)
    body = root.find(f"{W}body")
    out: list[str] = []
    for el in list(body):
        tag = el.tag
        if tag == f"{W}p":
            # page break?
            if el.find(f".//{W}br[@{W}type='page']") is not None or \
               el.find(f".//{W}lastRenderedPageBreak") is not None:
                out.append("\f")
            style, txt = _docx_paragraph(el)
            if not txt:
                continue
            out.append(f"{style} {txt}" if style else txt)
        elif tag == f"{W}tbl":
            out.extend(_docx_table(el))
            out.append("")
    return "\n\n".join(out)


# ---------------------------------------------------------------- PPTX --------
def _slide_text(xml: bytes) -> str:
    root = ET.fromstring(xml)
    lines: list[str] = []
    # Each shape's text frame -> lines; each <a:p> is a paragraph.
    for sp in root.iter(f"{A}p"):
        runs = [t.text or "" for t in sp.iter(f"{A}t")]
        line = _clean("".join(runs))
        if line:
            lines.append(line)
    return "\n".join(lines)


def extract_pptx(path: Path) -> str:
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist()
                 if re.match(r"ppt/slides/slide\d+\.xml$", n)]
        names.sort(key=lambda n: int(re.search(r"slide(\d+)\.xml", n).group(1)))
        blocks = []
        for i, n in enumerate(names, start=1):
            txt = _slide_text(z.read(n))
            if txt.strip():
                blocks.append(f"### Slide {i}\n\n{txt}")
    return "\n\n\f".join(blocks)  # \f => new page per slide


def extract(path: Path) -> str:
    ext = path.suffix.lower()
    if ext == ".docx":
        return extract_docx(path)
    if ext == ".pptx":
        return extract_pptx(path)
    raise ValueError(f"Unsupported: {ext}")


if __name__ == "__main__":
    p = Path(sys.argv[1])
    sys.stdout.write(extract(p))
