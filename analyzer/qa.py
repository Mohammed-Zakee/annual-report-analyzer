"""Answer questions about a report with page citations.

With an Anthropic API key, Claude writes the answer from the retrieved
passages only and cites pages like [p. 4]. Without a key, an extractive
fallback returns the best-matching sentences, still with page citations, so
the tool is useful (and testable) offline.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

from .ingest import Chunk, chunk_pages, read_pages
from .retrieve import BM25, expand_query, tokenize

SYSTEM = """You are a financial analyst assistant answering questions about one company's annual report.
Answer ONLY from the passages provided. Cite the page for every fact like [p. 7].
If the passages do not contain the answer, say "The report excerpts I retrieved don't say."
Show calculations when you derive a number (e.g. growth rates, margins). Keep answers under 150 words."""


@dataclass
class Answer:
    text: str
    sources: list[Chunk] = field(default_factory=list)
    mode: str = "extractive"

    @property
    def pages(self):
        return sorted({int(p) for p in re.findall(r"\[p\. ?(\d+)\]", self.text)})


class ReportQA:
    def __init__(self, chunks: list[Chunk], model: str | None = None, use_llm: bool | None = None):
        self.chunks = chunks
        self.index = BM25([c.text for c in chunks])
        self.model = model or os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5-5")
        self.use_llm = bool(os.environ.get("ANTHROPIC_API_KEY")) if use_llm is None else use_llm

    @classmethod
    def from_pdf(cls, path, **kw):
        return cls(chunk_pages(read_pages(path)), **kw)

    def retrieve(self, question: str, k: int = 5) -> list[Chunk]:
        return [self.chunks[i] for i, _ in self.index.top(question, k)]

    def ask(self, question: str, k: int = 5) -> Answer:
        ctx = self.retrieve(question, k)
        if not ctx:
            return Answer("The report excerpts I retrieved don't say.", [], "none")
        if self.use_llm:
            return Answer(self._llm(question, ctx), ctx, "claude")
        return Answer(self._extractive(question, ctx), ctx, "extractive")

    def _llm(self, question, ctx):
        import anthropic
        passages = "\n\n".join(f"[p. {c.page}] {c.text}" for c in ctx)
        msg = anthropic.Anthropic().messages.create(
            model=self.model, max_tokens=600, system=SYSTEM,
            messages=[{"role": "user", "content": f"PASSAGES\n{passages}\n\nQUESTION\n{question}"}])
        return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text").strip()

    @staticmethod
    def _extractive(question, ctx, n=2):
        q = set(tokenize(expand_query(question)))
        scored = []
        for c in ctx:
            for s in re.split(r"(?<=[.!?])\s+", c.text):
                if len(s.split()) < 4:  # skip headings and fragments
                    continue
                overlap = len(q & set(tokenize(s)))
                if overlap:
                    scored.append((overlap + 0.5 * bool(re.search(r"\d", s)), s.strip(), c.page))
        scored.sort(key=lambda x: -x[0])
        seen, lines = set(), []
        best = scored[0][0] if scored else 0
        for score, s, p in scored:
            if score < 0.75 * best:  # only add a second sentence if it is nearly as relevant
                break
            if s not in seen:
                seen.add(s); lines.append(f"{s} [p. {p}]")
            if len(lines) == n:
                break
        return " ".join(lines) or "The report excerpts I retrieved don't say."


KEY_QUESTIONS = [
    "What was total revenue this year and how did it change?",
    "What was net profit or net income?",
    "What are the main risks the company highlights?",
    "What is the dividend per share?",
    "What does management expect for next year?",
]


def summary(qa: ReportQA) -> list[tuple[str, Answer]]:
    """One-click briefing: answers to the questions an analyst asks first."""
    return [(q, qa.ask(q)) for q in KEY_QUESTIONS]
