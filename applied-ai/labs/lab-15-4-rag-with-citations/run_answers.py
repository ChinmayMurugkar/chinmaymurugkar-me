"""Answer the labelled questions with Claude Citations over retrieved chunks, and verify every citation.

    export ANTHROPIC_API_KEY=...     # in your shell, never in code
    python lab-15-4-rag-with-citations/run_answers.py

Target: every citation shown is verified (unknown-source and misquote problems: 0), and questions
whose answer is not in the corpus get an honest "not found" rather than an invented answer.
"""
import importlib.util
import json
import os
import pathlib
import sys

import anthropic

LAB = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rag", LAB / os.environ.get("LAB_IMPL", "starter") / "rag.py")
rag = importlib.util.module_from_spec(spec)
sys.modules["rag"] = rag
spec.loader.exec_module(rag)

client = anthropic.Anthropic()
chunks = [c for p in sorted((LAB / "docs").glob("*.md")) for c in rag.chunk_by_headings(p.stem, p.read_text())]
by_id = {c.id: c for c in chunks}
bm, vx = rag.BM25(chunks), rag.VectorIndex(chunks)
questions = [json.loads(l)["q"] for l in open(LAB / "questions.jsonl")] + ["What is your CEO's phone number?"]

total_problems = 0
for q in questions:
    top = [by_id[i] for i in rag.rrf(bm.search(q), vx.search(q))[:3]]
    docs = [{"type": "document", "title": c.id, "citations": {"enabled": True},
             "source": {"type": "text", "media_type": "text/plain", "data": c.text}} for c in top]
    r = client.messages.create(
        model="claude-sonnet-5-5", max_tokens=400,
        system="Answer only from the documents. If they do not contain the answer, say you could not find it.",
        messages=[{"role": "user", "content": docs + [{"type": "text", "text": q}]}])
    claims = [{"text": b.text, "citations": [{"chunk_id": top[c.document_index].id, "quote": c.cited_text}
                                             for c in (b.citations or [])]}
              for b in r.content if b.type == "text"]
    problems = rag.verify_citations(claims, {c.id: c.text for c in top})
    total_problems += len(problems)
    answer = "".join(c["text"] for c in claims).strip().replace("\n", " ")
    print(f"Q: {q}\nA: {answer[:160]}\n   citations={sum(len(c['citations']) for c in claims)} problems={problems}\n")
print(f"citation problems: {total_problems}")
