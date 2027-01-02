"""Lab 15.4 reference solution: RAG with structure-aware chunks, hybrid search, fusion and
citations verified in code. Pure Python for retrieval so the lab runs anywhere; swap in a real
embedding model and search engine (lesson 5.2) for production.
"""
from __future__ import annotations

import hashlib
import math
import re
from collections import Counter
from dataclasses import dataclass

TOKEN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def tokens(text: str) -> list[str]:
    return TOKEN.findall(text.lower())


@dataclass
class Chunk:
    id: str            # stable: "<doc>#<section-slug>"
    doc: str
    title: str
    text: str


def chunk_by_headings(doc_name: str, markdown: str) -> list[Chunk]:
    """One chunk per '## ' section, each starting with the document and section title."""
    chunks, title, lines = [], None, []
    doc_title = markdown.splitlines()[0].lstrip("# ").strip()

    def flush():
        if title and lines:
            slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
            body = "\n".join(lines).strip()
            chunks.append(Chunk(f"{doc_name}#{slug}", doc_name, title, f"{doc_title} > {title}\n{body}"))

    for line in markdown.splitlines()[1:]:
        if line.startswith("## "):
            flush()
            title, lines = line[3:].strip(), []
        else:
            lines.append(line)
    flush()
    return chunks


class BM25:
    def __init__(self, chunks: list[Chunk], k1: float = 1.5, b: float = 0.75):
        self.chunks, self.k1, self.b = chunks, k1, b
        self.tf = [Counter(tokens(c.text)) for c in chunks]
        self.len = [sum(t.values()) for t in self.tf]
        self.avg = sum(self.len) / len(self.len)
        df = Counter(w for t in self.tf for w in t)
        n = len(chunks)
        self.idf = {w: math.log(1 + (n - d + 0.5) / (d + 0.5)) for w, d in df.items()}

    def search(self, query: str, k: int = 20) -> list[str]:
        q = tokens(query)
        scores = []
        for i, tf in enumerate(self.tf):
            s = 0.0
            for w in q:
                if w in tf:
                    f = tf[w]
                    s += self.idf[w] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * self.len[i] / self.avg))
            scores.append((s, i))
        return [self.chunks[i].id for s, i in sorted(scores, reverse=True)[:k] if s > 0]


def hash_embed(text: str, dims: int = 256) -> list[float]:
    """A stand-in embedding (feature hashing of words and word pairs). Replace with a real model."""
    v = [0.0] * dims
    toks = tokens(text)
    for t in toks + [a + "_" + b for a, b in zip(toks, toks[1:])]:
        h = int(hashlib.md5(t.encode()).hexdigest(), 16)
        v[h % dims] += 1.0 if (h >> 8) % 2 else -1.0
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


class VectorIndex:
    def __init__(self, chunks: list[Chunk], embed=hash_embed):
        self.chunks, self.embed = chunks, embed
        self.vecs = [embed(c.text) for c in chunks]

    def search(self, query: str, k: int = 20) -> list[str]:
        q = self.embed(query)
        sims = sorted(((sum(a * b for a, b in zip(q, v)), i) for i, v in enumerate(self.vecs)), reverse=True)
        return [self.chunks[i].id for s, i in sims[:k]]


def rrf(*ranked_lists: list[str], k: int = 60) -> list[str]:
    scores: dict[str, float] = {}
    for ranked in ranked_lists:
        for rank, cid in enumerate(ranked, start=1):
            scores[cid] = scores.get(cid, 0.0) + 1.0 / (k + rank)
    return sorted(scores, key=lambda c: (-scores[c], c))


def recall_at_k(results: list[str], relevant: set[str], k: int) -> float:
    return 1.0 if any(r in relevant for r in results[:k]) else 0.0


def verify_citations(claims: list[dict], supplied: dict[str, str]) -> list[str]:
    """claims: [{"text": ..., "citations": [{"chunk_id": ..., "quote": ...}]}]
    supplied: chunk_id -> chunk text actually given to the model.
    Returns problems; an empty list means every citation is real and quoted exactly."""
    problems = []
    for c in claims:
        for cite in c.get("citations", []):
            cid, quote = cite.get("chunk_id"), cite.get("quote", "")
            if cid not in supplied:
                problems.append(f"unknown source {cid!r}")
            elif quote.strip() and quote.strip() not in supplied[cid]:
                problems.append(f"quote not found in {cid}")
    return problems
