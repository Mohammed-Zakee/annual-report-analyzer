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


def _mark_headings(text: str) -> str:
    """Turn short title lines ("Outlook", "Risk Management") into their own sentence.

    PDF text has no punctuation after headings, so without this the heading is glued
    onto the first sentence of the section ("Outlook Management expects ...").
    """
    out, prev_ended = [], True
    for line in text.split("\n"):
        s = line.strip()
        words = s.split()
        is_heading = (prev_ended and 0 < len(words) <= 8 and s[0].isupper()
                      and not re.search(r"[.!?:;,]$", s))
        out.append(s + "." if is_heading else s)
        prev_ended = bool(re.search(r"[.!?:]$", out[-1])) or is_heading
    return "\n".join(out)


def chunk_pages(pages: list[str], size: int = 700, overlap_sentences: int = 1) -> list[Chunk]:
    """Sentence-aligned chunks that never cross a page, so every chunk has one page to cite."""
    chunks, cid = [], 0
    for pno, raw in enumerate(pages, start=1):
        text = _mark_headings(clean(raw)).replace("\n", " ")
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
