"""P0 plumbing: extract RFP text, chunk it, tag each chunk with page+section.

Zero LLM. Accepts .pdf (via pypdf), .md, or .txt. Writes state/index.json —
a queryable index consumed by retrieval.query() so later phases pull grounded
snippets instead of re-reading the whole document.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX_JSON = ROOT / "state" / "index.json"

# Top-level heading: "3. Functional Requirements", "## Title", "SECTION 3 ...",
# or a short ALL-CAPS line. These set the current section (not emitted as body).
_HEADING = re.compile(
    r"^\s*(?:#{1,6}\s+.+"
    r"|(?:SECTION\s+)?\d+\.\s+[A-Z].{0,80}"
    r"|[A-Z][A-Z0-9 /&,\-]{4,80})\s*$"
)
# An item/sub-clause that should start its own chunk: "FR-1 ...", "NFR-2 ...",
# "5.1 ...", "2.7 ...", "Q-03 ...". Gives fine-grained, citable snippets.
_ITEM = re.compile(r"^\s*(?:(?:FR|NFR)-\d+|\d+\.\d+\b|Q-?\d+|A-\d+)")
_CTRL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f•▪●]")  # bullets/control chars


def _pages_from_pdf(path: Path) -> list[str]:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    return [(pg.extract_text() or "") for pg in reader.pages]


def _pages_from_text(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    # split on form-feed if present, else treat whole doc as one logical page
    return text.split("\f") if "\f" in text else [text]


def read_pages(path: Path) -> list[str]:
    ext = path.suffix.lower()
    if ext == ".pdf":
        return _pages_from_pdf(path)
    if ext in (".md", ".txt"):
        return _pages_from_text(path)
    raise ValueError(f"Unsupported RFP format: {ext} (use .pdf/.md/.txt)")


def _is_heading(line: str) -> bool:
    s = line.strip()
    if not s or len(s.split()) > 14 or _ITEM.match(s):
        return False
    return bool(_HEADING.match(s))


def build_chunks(pages: list[str]) -> list[dict]:
    """Chunk flat text on heading + requirement-ID boundaries.

    Works on single-newline PDF extractions (no blank-line paragraphs). Section
    persists ACROSS pages (headings often sit at a page boundary). Each FR/NFR/
    sub-clause item becomes its own citable chunk; wrapped lines rejoin.
    """
    chunks: list[dict] = []
    section = "(preamble)"
    cid = 0
    buf: list[str] = []
    buf_page = 1

    def flush(page):
        nonlocal cid, buf
        text = " ".join(buf).strip()
        buf = []
        if len(text) < 3:
            return
        chunks.append({"id": cid, "page": page, "section": section, "text": text})
        cid += 1

    for pno, page in enumerate(pages, start=1):
        for raw in page.splitlines():
            line = _CTRL.sub("", raw).strip()
            if not line:
                continue
            if _is_heading(line):
                flush(buf_page)
                section = re.sub(r"^#{1,6}\s+", "", line).strip()
                buf_page = pno
                continue
            if _ITEM.match(line):
                flush(buf_page)
                buf_page = pno
                buf = [line]
            else:
                if not buf:
                    buf_page = pno
                buf.append(line)
            # cap runaway paragraphs
            if sum(len(x) for x in buf) > 700:
                flush(buf_page)
        # keep buffer across page break unless it's already large
    flush(buf_page)
    return chunks


def scanned_warning(pages: list[str]) -> bool:
    chars = sum(len(p.strip()) for p in pages)
    return chars < 40 * max(1, len(pages))  # <40 chars/page ⇒ likely image-only


def ingest(rfp_path: str) -> dict:
    path = Path(rfp_path)
    if not path.is_absolute():
        path = ROOT / rfp_path
    if not path.exists():
        raise FileNotFoundError(f"RFP not found: {rfp_path}")
    pages = read_pages(path)
    chunks = build_chunks(pages)
    index = {
        "source": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
        "total_pages": len(pages),
        "pages_read": len(pages),
        "n_chunks": len(chunks),
        "scanned_warning": scanned_warning(pages),
        "sections": sorted({c["section"] for c in chunks}),
        "chunks": chunks,
    }
    INDEX_JSON.parent.mkdir(exist_ok=True)
    INDEX_JSON.write_text(json.dumps(index, indent=2, ensure_ascii=False))
    return index


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "input/rfp.pdf"
    idx = ingest(src)
    print(f"Ingested {idx['source']}: pages {idx['pages_read']}/{idx['total_pages']}, "
          f"{idx['n_chunks']} chunks, {len(idx['sections'])} sections.")
    if idx["scanned_warning"]:
        print("WARNING: PDF appears scanned/image-only (little extractable text).")
