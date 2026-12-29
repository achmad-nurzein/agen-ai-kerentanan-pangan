"""Perolehan pengetahuan: pencarian kata kunci sederhana pada berkas pengetahuan, hasilnya disuntikkan ke prompt."""
import re
from pathlib import Path

DIR = Path(__file__).parent / "knowledge"


def _tokens(s: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]{3,}", s.lower()))


def chunks() -> list[dict]:
    out = []
    for p in sorted(DIR.glob("*.md")):
        for i, line in enumerate(l for l in p.read_text().splitlines() if l.strip() and not l.startswith("#")):
            out.append({"source": f"{p.name}#{i + 1}", "text": line})
    return out


def retrieve(query: str, k: int = 5) -> list[dict]:
    q = _tokens(query)
    scored = [(len(q & _tokens(c["text"])), c) for c in chunks()]
    return [c for s, c in sorted(scored, key=lambda x: -x[0])[:k] if s > 0]
