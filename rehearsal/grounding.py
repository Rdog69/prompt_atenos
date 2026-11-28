"""Grounding check: are the numbers an actor *claims* traceable to what it was given?

We check claim fields only (reason, evidence, message, offer, position, recommendation, text). The
"assumptions" field is exempt: that is where guessing is allowed and labelled. Decision fields
(weeks_earlier, hours_per_week, shares...) are choices, not claims.

A claimed number is
  * literal   if it appears in the actor's prompt (unit variants allowed: 0.15 <-> 15%, 6.2M <-> 6200000)
  * derived   if it is ONE arithmetic step from given numbers: g x rate (rate = a given share or a given
              percent / 100), g1 + g2 or g1 - g2. E.g. "10% of €506k = €50.6k" is derived, not invented.
  * ungrounded otherwise.
Years and small integers (<= 12: rounds, weeks, counts) are ignored.
"""
from __future__ import annotations

import bisect
import re

CLAIM_FIELDS = ("reason", "evidence", "message_to_vireon", "offer", "position", "recommendation", "text")
# thousands separators only as ",ddd" groups; never merge numbers across spaces (dates like "25 November 2026")
NUM = re.compile(r"(?<![\w.,])(-?\d{1,3}(?:,\d{3})+(?:\.\d+)?|-?\d+(?:\.\d+)?)\s*(%|k\b|m\b|M\b|million|bn|h\b|pp)?", re.I)


def _numbers(text: str) -> list[float]:
    out = []
    for m in NUM.finditer(text):
        try:
            v = float(m.group(1).replace(",", ""))
        except ValueError:
            continue
        unit = (m.group(2) or "").lower()
        v *= {"k": 1e3, "m": 1e6, "million": 1e6, "bn": 1e9}.get(unit, 1.0)
        out.append(v)
    return out


def _ignorable(v: float) -> bool:
    return (2020 <= v <= 2030 and v == int(v)) or (0 <= v <= 12 and v == int(v))


def _variants(v: float) -> set[float]:
    return {v, v * 100, v / 100, v * 1e3, v / 1e3, v * 1e6, v / 1e6}


def _claims(reply) -> list[str]:
    texts = []
    if isinstance(reply, dict):
        for k, val in reply.items():
            if k in CLAIM_FIELDS and isinstance(val, str):
                texts.append(val)
            elif isinstance(val, (dict, list)):
                texts += _claims(val)
    elif isinstance(reply, list):
        for x in reply:
            texts += _claims(x)
    return texts


class _Index:
    def __init__(self, values, rel_tol):
        self.vals = sorted({v for v in values if v != 0})
        self.tol = rel_tol

    def has(self, x: float) -> bool:
        i = bisect.bisect_left(self.vals, x - abs(x) * self.tol - 1e-9)
        return i < len(self.vals) and self.vals[i] <= x + abs(x) * self.tol + 1e-9


def check(reply, prompt_text: str, rel_tol: float = 0.02) -> dict:
    base = [v for v in _numbers(prompt_text) if v != 0]
    # the actor's own decision values (effort 0.7, share 0.5...) may be restated in its reasoning
    if isinstance(reply, dict):
        base += [float(x) for k, x in reply.items() if k not in CLAIM_FIELDS and isinstance(x, (int, float))
                 and not isinstance(x, bool)]
    lit = _Index([x for g in base for x in _variants(g)], rel_tol)
    literal = derived = claimed = 0
    bad = []
    for text in _claims(reply):
        nums = [v for v in _numbers(text) if not _ignorable(v)]
        # operands: grounded numbers in the SAME claim, so a derivation must be shown, not assumed
        ops = [x for x in _numbers(text) if x != 0 and (lit.has(x) or _ignorable(x))]
        rates = [x for x in ops if 0 < x <= 1] + [x / 100 for x in ops if 0 < x <= 100]
        for v in nums:
            claimed += 1
            if lit.has(v):
                literal += 1
            elif any(abs(v - a * r) <= rel_tol * abs(v) for a in ops for r in rates) or \
                    any(abs(v - (a - b)) <= rel_tol * abs(v) or abs(v - (a + b)) <= rel_tol * abs(v)
                        for a in ops for b in ops if a is not b):
                derived += 1
            else:
                bad.append(v)
    return {"claimed": claimed, "grounded": literal + derived, "literal": literal, "derived": derived,
            "ungrounded": bad}


def rate(results: list[dict]) -> tuple[int, int, float]:
    c = sum(r["claimed"] for r in results)
    g = sum(r["grounded"] for r in results)
    return g, c, (g / c if c else 1.0)
