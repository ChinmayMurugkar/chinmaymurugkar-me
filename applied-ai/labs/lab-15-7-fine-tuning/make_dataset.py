"""Builds tickets.jsonl: about 400 labelled training tickets from templates (offline, deterministic).

Templates are a cheap way to bootstrap; replace or mix with real, reviewed tickets as soon as you
have them (lessons 10.5 and 10.12). The golden set in ../common is kept out of training by prep.py.
"""
import itertools
import json
import pathlib
import random

LAB = pathlib.Path(__file__).resolve().parent
rng = random.Random(7)
ORDER = lambda: str(rng.randint(40000, 59999))  # noqa: E731
T = {
    ("billing", "urgent"): ["someone is using my card on your site, {n} orders I didn't make",
                            "fraud alert: charges from you I never authorised, order {o}",
                            "my card was charged {n} times in an hour, I didn't buy anything"],
    ("billing", "normal"): ["I was charged twice for order {o}", "refund for order {o} please, it arrived broken",
                            "my discount code didn't apply to order {o}", "the total on order {o} is wrong"],
    ("billing", "low"): ["can I get an invoice for order {o} with my VAT number", "what payment methods do you accept",
                         "do you charge tax on international orders"],
    ("shipping", "urgent"): ["tracking says order {o} was delivered but it never arrived",
                             "parcel {o} marked delivered, nothing here, it was a gift"],
    ("shipping", "normal"): ["where is order {o}, it's {n} days late", "can I change the address for order {o}",
                             "order {o} arrived damaged, the box was crushed"],
    ("shipping", "low"): ["do you ship to {c}", "how long does standard delivery take", "how much is express shipping"],
    ("account", "urgent"): ["someone changed my password and email, I'm locked out", "my account was hacked, there are orders I didn't place"],
    ("account", "normal"): ["delete my account and all my data", "the password reset email never arrives",
                            "why is my account suspended", "change my account email to new@example.com"],
    ("account", "low"): ["how do I turn on two-factor authentication", "how do I change my email address", "where do I see my order history"],
    ("other", "normal"): ["I want to complain about a rude delivery driver", "your site charged me in the wrong currency and support ignored me"],
    ("other", "low"): ["do you sell gift cards", "is the {p} back in stock", "your website is slow today", "hello", "thanks!"],
}
PREFIX = ["", "hi, ", "hello team, ", "URGENT: ", "quick question: ", ""]
SUFFIX = ["", " thanks", " please help", "!!", " asap", ""]
rows = []
for (cat, pri), templates in T.items():
    for t, pre, suf in itertools.product(templates, PREFIX, SUFFIX):
        if rng.random() < 0.35:
            text = pre + t.format(o=ORDER(), n=rng.randint(2, 6), c=rng.choice(["Iceland", "Japan", "Brazil"]),
                                  p=rng.choice(["blue kettle", "oak desk"])) + suf
            rows.append({"input": text, "expected": {"category": cat, "priority": pri}})
rng.shuffle(rows)
(LAB / "tickets.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
print(f"tickets.jsonl: {len(rows)} rows")
