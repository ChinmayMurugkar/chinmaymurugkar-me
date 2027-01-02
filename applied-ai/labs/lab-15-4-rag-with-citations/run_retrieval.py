"""Measure retrieval on the labelled questions. Works offline.

    python lab-15-4-rag-with-citations/run_retrieval.py                 # your starter/rag.py
    LAB_IMPL=solution python lab-15-4-rag-with-citations/run_retrieval.py
    EMBED=voyage python ...   # use Voyage AI embeddings (needs VOYAGE_API_KEY in your shell)

Target: a hybrid configuration whose recall@3 beats the keyword-only baseline on this set.
"""
import importlib.util
import json
import os
import pathlib
import sys

LAB = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rag", LAB / os.environ.get("LAB_IMPL", "starter") / "rag.py")
rag = importlib.util.module_from_spec(spec)
sys.modules["rag"] = rag
spec.loader.exec_module(rag)

embed = rag.hash_embed
if os.environ.get("EMBED") == "voyage":
    import voyageai
    vo = voyageai.Client()
    embed = lambda t: vo.embed([t], model="voyage-4", input_type="document").embeddings[0]  # noqa: E731

chunks = [c for p in sorted((LAB / "docs").glob("*.md")) for c in rag.chunk_by_headings(p.stem, p.read_text())]
bm, vx = rag.BM25(chunks), rag.VectorIndex(chunks, embed=embed)
qs = [json.loads(l) for l in open(LAB / "questions.jsonl")]
configs = {"keyword (BM25)": bm.search, "vector": vx.search,
           "hybrid (RRF)": lambda q: rag.rrf(bm.search(q), vx.search(q))}
print(f"{len(chunks)} chunks, {len(qs)} questions, embedding={os.environ.get('EMBED', 'hash')}")
for name, search in configs.items():
    r1 = sum(rag.recall_at_k(search(q["q"]), set(q["relevant"]), 1) for q in qs) / len(qs)
    r3 = sum(rag.recall_at_k(search(q["q"]), set(q["relevant"]), 3) for q in qs) / len(qs)
    print(f"{name:16} recall@1={r1:.3f}  recall@3={r3:.3f}")
