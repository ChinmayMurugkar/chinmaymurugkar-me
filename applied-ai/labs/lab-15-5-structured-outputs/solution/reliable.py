"""Lab 15.5 reference solution: structured outputs that are always valid, tools that are safe to
retry, and retries that do not make things worse.
"""
from __future__ import annotations

import json
import random
import re
import time
from datetime import date
from typing import Callable

from pydantic import BaseModel, Field, ValidationError, field_validator


class Invoice(BaseModel):
    vendor: str = Field(min_length=1)
    invoice_number: str = Field(min_length=1)
    issue_date: date
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    total: float = Field(gt=0)

    @field_validator("currency", mode="before")
    @classmethod
    def upper(cls, v):
        return v.upper() if isinstance(v, str) else v


FENCE = re.compile(r"^```(?:json)?\s*|\s*```$", re.MULTILINE)


def parse_json(raw: str) -> dict:
    """Accept bare JSON or JSON inside a code fence or surrounded by a little prose."""
    text = FENCE.sub("", raw.strip())
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("no JSON object found")
    return json.loads(text[start:end + 1])


class ExtractionFailed(Exception):
    pass


def extract_with_repair(call: Callable[[list[dict]], str], document: str, max_repairs: int = 2) -> tuple[Invoice, int]:
    """call(messages) -> raw text. Returns (invoice, repairs_used). Each failure is sent back once
    with the exact validation error, up to max_repairs times."""
    messages = [{"role": "user", "content": f"Extract the invoice fields as JSON:\n{document}"}]
    for attempt in range(max_repairs + 1):
        raw = call(messages)
        try:
            return Invoice.model_validate(parse_json(raw)), attempt
        except (ValueError, ValidationError) as e:
            if attempt == max_repairs:
                raise ExtractionFailed(str(e)) from e
            messages += [{"role": "assistant", "content": raw},
                         {"role": "user", "content": f"That output was invalid: {e}. Return only the corrected JSON object."}]
    raise ExtractionFailed("unreachable")


class ConflictError(Exception):
    pass


class RefundService:
    """A write tool made idempotent: the same key always returns the first result."""

    def __init__(self):
        self.by_key: dict[str, dict] = {}
        self.refunds: list[dict] = []          # what actually happened (the money moved)

    def refund(self, order_id: str, amount: float, idempotency_key: str) -> dict:
        if idempotency_key in self.by_key:
            prior = self.by_key[idempotency_key]
            if (prior["order_id"], prior["amount"]) != (order_id, amount):
                raise ConflictError("idempotency key reused with different parameters")
            return prior
        result = {"refund_id": f"R{len(self.refunds) + 1}", "order_id": order_id, "amount": amount}
        self.refunds.append(result)
        self.by_key[idempotency_key] = result
        return result


class RetryableError(Exception):
    pass


def retry(fn: Callable[[], object], max_attempts: int = 4, base_delay: float = 0.5,
          sleep: Callable[[float], None] = time.sleep, rng: random.Random | None = None):
    """Retry only RetryableError, with exponential backoff and full jitter."""
    rng = rng or random.Random()
    for attempt in range(1, max_attempts + 1):
        try:
            return fn()
        except RetryableError:
            if attempt == max_attempts:
                raise
            sleep(rng.uniform(0, base_delay * 2 ** (attempt - 1)))
