"""Read an annual-report PDF into page-tagged chunks."""
from __future__ import annotations

import re
from dataclasses import dataclass

from pypdf import PdfReader


@dataclass
class Chunk:
    id: int
    page: int
    text: str


def read_pages(path) -> list[str]:
    reader = PdfReader(path)
    return [(p.extract_text() or "") for p in reader.pages]


def clean(text: str) -> str:
    text = re.sub(r"-\n(?=[a-z])", "", text)      # re-join hyphenated line breaks
    text = re.sub(r"[ \t]+", " ", text)
    return re.sub(r"\n{2,}", "\n", text).strip()


def chunk_pages(pages: list[str], size: int = 700, overlap_sentences: int = 1) -> list[Chunk]:
    """Sentence-aligned chunks that never cross a page, so every chunk has one page to cite."""
    chunks, cid = [], 0
    for pno, raw in enumerate(pages, start=1):
        text = clean(raw).replace("\n", " ")
        sents = [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", text) if s.strip()]
        cur: list[str] = []
        for s in sents:
            if cur and sum(len(x) for x in cur) + len(s) > size:
                chunks.append(Chunk(cid, pno, " ".join(cur))); cid += 1
                cur = cur[-overlap_sentences:] if overlap_sentences else []
            cur.append(s)
        if cur:
            chunks.append(Chunk(cid, pno, " ".join(cur))); cid += 1
    return [c for c in chunks if len(c.text) > 40]
