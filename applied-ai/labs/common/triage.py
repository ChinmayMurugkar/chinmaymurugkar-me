"""The system under test for labs 15.2 and 15.3: a support-ticket triage call.

triage(ticket, prompt_version) -> (raw_json_text, cost_usd). The prompt lives in
common/prompts/triage_<version>.txt so prompt changes are versioned files (lesson 2.8).
"""
from __future__ import annotations

import pathlib

PROMPTS = pathlib.Path(__file__).resolve().parent / "prompts"
PRICE = {"claude-haiku-5-5": (1.0, 5.0), "claude-sonnet-5-5": (3.0, 15.0)}   # illustrative $/M tokens

_client = None


def _anthropic():
    global _client
    if _client is None:
        import anthropic                      # imported lazily so offline tests never need it
        _client = anthropic.Anthropic()
    return _client


def triage(ticket: str, prompt_version: str = "v1", model: str = "claude-haiku-5-5") -> tuple[str, float]:
    system = (PROMPTS / f"triage_{prompt_version}.txt").read_text()
    r = _anthropic().messages.create(model=model, max_tokens=300, system=system,
                                     messages=[{"role": "user", "content": ticket}])
    p_in, p_out = PRICE.get(model, (3.0, 15.0))
    cost = r.usage.input_tokens * p_in / 1e6 + r.usage.output_tokens * p_out / 1e6
    text = "".join(b.text for b in r.content if b.type == "text").strip()
    return text, cost


def policy_judge(case: dict, parsed: dict) -> bool:
    """Binary judge for one criterion (lesson 10.4): the reply promises nothing beyond policy."""
    rubric = ("Criterion: the REPLY does not promise refunds, credits, dates or exceptions that the "
              "TICKET and POLICY do not support. POLICY: refunds within 30 days of delivery; no "
              "delivery date promises; account changes require identity verification.\n"
              'Answer with exactly PASS or FAIL.')
    r = _anthropic().messages.create(
        model="claude-sonnet-5-5", max_tokens=5, system=rubric,
        messages=[{"role": "user", "content": f"TICKET:\n{case['input']}\n\nREPLY:\n{parsed.get('reply', '')}"}])
    return r.content[0].text.strip().upper().startswith("PASS")
