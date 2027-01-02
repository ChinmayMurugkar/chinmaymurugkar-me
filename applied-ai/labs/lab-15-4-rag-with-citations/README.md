# Lab 15.4: RAG end to end with verified citations

Companion code for lesson 15.4 of *The Applied AI Book*.

**Target:** all 5 offline tests pass; a hybrid configuration whose recall@3 beats the keyword-only
baseline on the 16 labelled questions (`run_retrieval.py`, offline); and, live, zero citation
problems plus an honest "not found" for the question the corpus cannot answer (`run_answers.py`).

## Steps
1. Fill in TODO 1 to TODO 5 in `starter/rag.py`; run `pytest lab-15-4-rag-with-citations/tests -q`.
2. `python lab-15-4-rag-with-citations/run_retrieval.py` and record recall@1 and recall@3 per configuration.
3. Improve retrieval one change at a time (a real embedding model with `EMBED=voyage`, contextual
   notes in chunks, RRF weights) and re-measure after each.
4. With `ANTHROPIC_API_KEY` set: `python lab-15-4-rag-with-citations/run_answers.py`.
5. Compare with `solution/rag.py` last.
