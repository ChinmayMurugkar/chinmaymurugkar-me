# Lab 15.3: Iterating on prompts against evals

Companion code for lesson 15.3 of *The Applied AI Book*.

**Target:** all 5 offline tests pass; then, one change per prompt version, reach pass@1 >= 0.80
with a higher pass^3 than v1 on the golden set, and a "ship" verdict from `compare()`
(a significant gain, with cost up no more than 20%).

## Steps
1. Fill in the TODOs in `starter/compare.py`; run `pytest lab-15-3-prompt-iteration/tests -q`.
2. Copy `../common/prompts/triage_v1.txt` to `triage_v2.txt` and change ONE thing, chosen from your
   lab 15.2 failure notes.
3. `CANDIDATE=v2 python lab-15-3-prompt-iteration/run_live.py`. Record the verdict and numbers.
4. Repeat with v3 (baseline v2), and so on. Keep a log: version, change, pass@1, pass^3, cost, verdict.
5. Compare your versions with `solution/prompts/` last.
