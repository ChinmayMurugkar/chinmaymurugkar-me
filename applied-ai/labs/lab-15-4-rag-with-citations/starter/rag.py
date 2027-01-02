"""Lab 15.4 starter: RAG with structure-aware chunks, hybrid search, fusion and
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
    # TODO 1: one Chunk per '## ' section; id = f"{doc_name}#{slug}"; text starts with
    #         f"{doc_title} > {section_title}" so every chunk keeps its context.
    #         doc_title is the first line without "# "; slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    raise NotImplementedError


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
        # TODO 2: score every chunk with the BM25 formula using self.tf, self.len, self.avg, self.idf,
        #         return the top k chunk ids with score > 0, best first
        raise NotImplementedError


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
    # TODO 3: reciprocal rank fusion: score(id) = sum over lists of 1 / (k + rank), rank from 1;
    #         return ids by score, best first (ties broken by id)
    raise NotImplementedError


def recall_at_k(results: list[str], relevant: set[str], k: int) -> float:
    # TODO 4: 1.0 if any of the top k results is relevant, else 0.0
    raise NotImplementedError


def verify_citations(claims: list[dict], supplied: dict[str, str]) -> list[str]:
    """claims: [{"text": ..., "citations": [{"chunk_id": ..., "quote": ...}]}]
    supplied: chunk_id -> chunk text actually given to the model.
    Returns problems; an empty list means every citation is real and quoted exactly."""
    # TODO 5: report unknown chunk ids and quotes that do not appear verbatim in the supplied text
    raise NotImplementedError
