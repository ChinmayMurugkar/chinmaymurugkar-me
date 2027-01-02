"""Offline tests for lab 15.4 (starter by default; LAB_IMPL=solution for the reference)."""
import importlib.util
import json
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
LAB = HERE.parent
impl = os.environ.get("LAB_IMPL", "starter")
spec = importlib.util.spec_from_file_location("rag", LAB / impl / "rag.py")
rag = importlib.util.module_from_spec(spec)
sys.modules["rag"] = rag
spec.loader.exec_module(rag)


def corpus():
    chunks = []
    for p in sorted((LAB / "docs").glob("*.md")):
        chunks += rag.chunk_by_headings(p.stem, p.read_text())
    return chunks


def test_chunks_follow_headings_and_keep_context():
    chunks = rag.chunk_by_headings("refunds", (LAB / "docs" / "refunds.md").read_text())
    assert [c.id for c in chunks] == ["refunds#refund-window", "refunds#damaged-items", "refunds#refund-method"]
    assert chunks[1].text.startswith("Refund policy > Damaged items")
    assert "60 days" in chunks[1].text and "30 days" not in chunks[1].text


def test_bm25_finds_exact_identifier_first():
    bm = rag.BM25(corpus())
    assert bm.search("E-4417")[0] == "billing#error-e-4417"
    assert bm.search("zzz-not-a-word") == []


def test_rrf_rewards_agreement():
    fused = rag.rrf(["a", "b", "c"], ["c", "a", "d"])
    assert fused[:2] == ["a", "c"] and set(fused) == {"a", "b", "c", "d"}


def test_hybrid_recall_on_question_set():
    chunks = corpus()
    bm, vx = rag.BM25(chunks), rag.VectorIndex(chunks)
    qs = [json.loads(l) for l in open(LAB / "questions.jsonl")]
    hybrid = sum(rag.recall_at_k(rag.rrf(bm.search(q["q"]), vx.search(q["q"])), set(q["relevant"]), 3) for q in qs) / len(qs)
    assert hybrid >= 0.75          # the pure-Python baseline clears this; real embeddings do better


def test_verify_citations_catches_fakes_and_misquotes():
    supplied = {"refunds#refund-window": "Refunds are available within 30 days of delivery."}
    good = [{"text": "30 days.", "citations": [{"chunk_id": "refunds#refund-window", "quote": "within 30 days of delivery"}]}]
    assert rag.verify_citations(good, supplied) == []
    fake = [{"text": "x", "citations": [{"chunk_id": "refunds#made-up", "quote": "anything"}]}]
    misquote = [{"text": "x", "citations": [{"chunk_id": "refunds#refund-window", "quote": "within 90 days"}]}]
    assert rag.verify_citations(fake, supplied) == ["unknown source 'refunds#made-up'"]
    assert rag.verify_citations(misquote, supplied) == ["quote not found in refunds#refund-window"]
