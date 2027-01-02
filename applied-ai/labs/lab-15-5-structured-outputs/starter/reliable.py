"""Lab 15.5 starter: structured outputs that are always valid, tools that are safe to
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
    # TODO 1: strip code fences, take the text from the first '{' to the last '}', json.loads it;
    #         raise ValueError if there is no object
    raise NotImplementedError


class ExtractionFailed(Exception):
    pass


def extract_with_repair(call: Callable[[list[dict]], str], document: str, max_repairs: int = 2) -> tuple[Invoice, int]:
    """call(messages) -> raw text. Returns (invoice, repairs_used). Each failure is sent back once
    with the exact validation error, up to max_repairs times."""
    # TODO 2: call the model; parse_json + Invoice.model_validate; on ValueError/ValidationError
    #         append the bad output and a user message quoting the exact error, and try again;
    #         after max_repairs failed repairs raise ExtractionFailed. Return (invoice, repairs_used).
    raise NotImplementedError


class ConflictError(Exception):
    pass


class RefundService:
    """A write tool made idempotent: the same key always returns the first result."""

    def __init__(self):
        self.by_key: dict[str, dict] = {}
        self.refunds: list[dict] = []          # what actually happened (the money moved)

    def refund(self, order_id: str, amount: float, idempotency_key: str) -> dict:
        # TODO 3: same key + same params -> return the stored result (no new refund);
        #         same key + different params -> raise ConflictError; new key -> record and return
        raise NotImplementedError


class RetryableError(Exception):
    pass


def retry(fn: Callable[[], object], max_attempts: int = 4, base_delay: float = 0.5,
          sleep: Callable[[float], None] = time.sleep, rng: random.Random | None = None):
    """Retry only RetryableError, with exponential backoff and full jitter."""
    rng = rng or random.Random()
    # TODO 4: call fn; on RetryableError sleep rng.uniform(0, base_delay * 2 ** (attempt - 1)) and retry,
    #         up to max_attempts calls in total; re-raise on the last attempt; never retry other exceptions
    raise NotImplementedError
