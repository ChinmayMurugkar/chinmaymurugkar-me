"""Run your harness on the real triage system and print the report.

    export ANTHROPIC_API_KEY=...            # in your shell, never in code
    python lab-15-2-eval-harness/run_live.py                 # your starter/harness.py
    LAB_IMPL=solution python lab-15-2-eval-harness/run_live.py
    JUDGE=1 python lab-15-2-eval-harness/run_live.py         # also run the policy judge

Target: a report with pass@1, pass^3, cost and the top three failure reasons, overall and for each
of the four slices, for the baseline prompt (v1). Save it: lab 15.3 improves on these numbers.
"""
import importlib.util
import json
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
import triage  # noqa: E402

impl = os.environ.get("LAB_IMPL", "starter")
spec = importlib.util.spec_from_file_location("harness", HERE / impl / "harness.py")
h = importlib.util.module_from_spec(spec)
sys.modules["harness"] = h
spec.loader.exec_module(h)

version = os.environ.get("PROMPT", "v1")
cases = [json.loads(l) for l in open(HERE.parent / "common" / "golden_triage.jsonl")]
judge = triage.policy_judge if os.environ.get("JUDGE") else None
report = h.run_eval(lambda t: triage.triage(t, prompt_version=version), cases, k=3, judge=judge)
print(f"prompt={version}\n" + h.render(report))
out = HERE / f"report_{version}.json"
out.write_text(json.dumps({"overall": report.overall, "by_slice": report.by_slice,
                           "top_failures": report.top_failures}, indent=2))
print(f"\nsaved {out.name}")
