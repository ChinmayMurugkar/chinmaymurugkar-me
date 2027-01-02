"""Compare a candidate prompt against the baseline on the lab 15.2 golden set.

    export ANTHROPIC_API_KEY=...                      # in your shell, never in code
    CANDIDATE=v2 python lab-15-3-prompt-iteration/run_live.py
Prompts are read from ../common/prompts/triage_<version>.txt. Write yours there
(copy v1, change ONE thing). Example versions are in solution/prompts/.

Target: reach pass@1 >= 0.80 and a higher pass^3 than v1 on the golden set, with a "ship" verdict
from compare() (significant gain, cost up no more than 20%), one change per version.
"""
import importlib.util
import json
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
import triage  # noqa: E402


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


h = load(HERE.parent / "lab-15-2-eval-harness" / os.environ.get("HARNESS_IMPL", "solution") / "harness.py", "harness")
cmp = load(HERE / os.environ.get("LAB_IMPL", "starter") / "compare.py", "compare")

cases = [json.loads(l) for l in open(HERE.parent / "common" / "golden_triage.jsonl")]
base_v, cand_v = os.environ.get("BASELINE", "v1"), os.environ.get("CANDIDATE", "v2")
runs = {}
for v in (base_v, cand_v):
    runs[v] = h.run_eval(lambda t, v=v: triage.triage(t, prompt_version=v), cases, k=3)
    print(f"\n== {v} ==\n" + h.render(runs[v]))
result = cmp.compare(runs[base_v].per_case, runs[cand_v].per_case)
print(f"\n{base_v} -> {cand_v}: {json.dumps(result, indent=2)}")
