"""Okapi BM25 retrieval, written out in full rather than imported.

BM25 is still a strong baseline for documents full of exact terms such as
"net interest income" or "Tier 1 capital ratio", where embeddings sometimes
blur the precise words that matter.
"""
from __future__ import annotations

import math
import re
from collections import Counter

STOP = set("""a an and are as at be by for from has have in is it its of on or that the this to was were will with
which their our we us than these those been not but also into over per""".split())


def _stem(t: str) -> str:
    """Very light stemming so "expects"/"expect" and "risks"/"risk" match. Numbers are left alone."""
    if t[0].isdigit() or len(t) <= 3:
        return t
    if t.endswith("ies") and len(t) > 4:
        return t[:-3] + "y"
    if t.endswith("s") and not t.endswith(("ss", "us", "is")):
        return t[:-1]
    return t


def tokenize(text: str) -> list[str]:
    return [_stem(t) for t in re.findall(r"[a-z0-9]+(?:\.[0-9]+)?", text.lower()) if t not in STOP]


# Question phrasings that rarely appear verbatim in reports, mapped to words that do.
EXPANSIONS = {
    "next year": "outlook expect guidance",
    "outlook": "expect guidance",
    "guidance": "outlook expect",
    "net income": "net profit",
    "earnings": "profit",
    "payout": "dividend",
    "main ": "principal key",
    "biggest": "principal key",
}


def expand_query(query: str) -> str:
    q = query.lower()
    extra = [v for k, v in EXPANSIONS.items() if k in q]
    return " ".join([query, *extra])


class BM25:
    def __init__(self, docs: list[str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.tf = [Counter(tokenize(d)) for d in docs]
        self.len = [sum(t.values()) for t in self.tf]
        self.avg = sum(self.len) / max(len(self.len), 1)
        df = Counter(term for t in self.tf for term in t)
        n = len(docs)
        self.idf = {term: math.log(1 + (n - f + 0.5) / (f + 0.5)) for term, f in df.items()}

    def scores(self, query: str) -> list[float]:
        q = tokenize(expand_query(query))
        out = []
        for tf, length in zip(self.tf, self.len):
            s = 0.0
            for term in q:
                if term in tf:
                    f = tf[term]
                    s += self.idf[term] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * length / self.avg))
            out.append(s)
        return out

    def top(self, query: str, k: int = 5) -> list[tuple[int, float]]:
        sc = self.scores(query)
        order = sorted(range(len(sc)), key=lambda i: -sc[i])[:k]
        return [(i, sc[i]) for i in order if sc[i] > 0]
