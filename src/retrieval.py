"""Local lexical retrieval over the RFP index — the one grounding interface.

BM25 (Okapi) in stdlib only. Pure local, zero network, zero LLM. Each returned
snippet carries its source span (page + section) for provenance.

    query("what are the SLA requirements?", k=5)
      -> [{chunk_id, page, section, score, text}, ...]

Ship this query() first; a smarter backend (e.g. a relationship graph) is a
stretch goal, not a blocker.  # ponytail: stdlib BM25, swap rank_bm25 if it matters
"""
from __future__ import annotations

import json
import math
import re
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX_JSON = ROOT / "state" / "index.json"

_WORD = re.compile(r"[a-z0-9]+")
_STOP = set("the a an and or of to in for on with is are be as by at from this that "
            "it its will shall must can may should would we you they he she".split())


def _tok(text: str) -> list[str]:
    return [w for w in _WORD.findall(text.lower()) if w not in _STOP and len(w) > 1]


@lru_cache(maxsize=1)
def _load():
    if not INDEX_JSON.exists():
        raise FileNotFoundError("state/index.json missing — run ingest (P0) first.")
    index = json.loads(INDEX_JSON.read_text())
    chunks = index["chunks"]
    docs = [_tok(c["text"] + " " + c.get("section", "")) for c in chunks]
    N = len(docs) or 1
    avgdl = sum(len(d) for d in docs) / N
    df = Counter()
    for d in docs:
        for term in set(d):
            df[term] += 1
    idf = {t: math.log(1 + (N - n + 0.5) / (n + 0.5)) for t, n in df.items()}
    tf = [Counter(d) for d in docs]
    return chunks, tf, idf, avgdl


def query(question: str, k: int = 5) -> list[dict]:
    """Return the top-k grounded snippets with citations."""
    chunks, tf, idf, avgdl = _load()
    q = _tok(question)
    k1, b = 1.5, 0.75
    scored = []
    for i, counts in enumerate(tf):
        dl = sum(counts.values()) or 1
        s = 0.0
        for term in q:
            if term not in counts:
                continue
            f = counts[term]
            s += idf.get(term, 0.0) * (f * (k1 + 1)) / (f + k1 * (1 - b + b * dl / avgdl))
        if s > 0:
            scored.append((s, i))
    scored.sort(reverse=True)
    out = []
    for s, i in scored[:k]:
        c = chunks[i]
        out.append({"chunk_id": c["id"], "page": c["page"], "section": c["section"],
                    "score": round(s, 3), "text": c["text"]})
    return out


def citation(hit: dict) -> str:
    return f"[RFP §{hit['section']} p.{hit['page']}]"


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "requirements"
    for h in query(q, k=5):
        print(f"{citation(h)} (score {h['score']})")
        print("   " + h["text"][:160].replace("\n", " "))
