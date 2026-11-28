"""Grounding check: are the numbers an actor *claims* traceable to what it was given?

We only check claim fields (reason, evidence, message, offer, position, recommendation,
assumptions text is exempt because it is where invention is allowed and labelled).
Decision fields (weeks_earlier, hours_per_week, shares...) are choices, not claims.

A number counts as grounded if it appears in the actor's prompt (system + situation)
within tolerance, possibly in another unit form (0.15 <-> 15%, 6.2M <-> 6200000,
620k <-> 620000). Years and small ordinal numbers are ignored.
"""
from __future__ import annotations

import re

CLAIM_FIELDS = ("reason", "evidence", "message_to_vireon", "offer", "position", "recommendation", "text")
NUM = re.compile(r"(?<![\w.])(-?\d[\d,\s]*\.?\d*)\s*(%|k\b|m\b|M\b|million|bn|h\b|pp)?", re.I)


def _numbers(text: str) -> list[float]:
    out = []
    for m in NUM.finditer(text):
        raw = m.group(1).replace(",", "").replace(" ", "")
        try:
            v = float(raw)
        except ValueError:
            continue
        unit = (m.group(2) or "").lower()
        if unit == "k":
            v *= 1e3
        elif unit in ("m", "million"):
            v *= 1e6
        elif unit == "bn":
            v *= 1e9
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


def check(reply, prompt_text: str, rel_tol: float = 0.02) -> dict:
    given = [x for x in _numbers(prompt_text)]
    given_all = set()
    for g in given:
        given_all |= _variants(g)
    claimed = [v for t in _claims(reply) for v in _numbers(t) if not _ignorable(v)]

    def grounded(v: float) -> bool:
        return any(abs(v - g) <= rel_tol * max(abs(g), 1e-9) for g in given_all)

    bad = [v for v in claimed if not grounded(v)]
    return {"claimed": len(claimed), "grounded": len(claimed) - len(bad), "ungrounded": bad}


def rate(results: list[dict]) -> tuple[int, int, float]:
    c = sum(r["claimed"] for r in results)
    g = sum(r["grounded"] for r in results)
    return g, c, (g / c if c else 1.0)
