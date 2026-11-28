"""Measured event priors: how often each actor reaction actually happened in live LLM rehearsals.

Reads run logs (run.py / batch.py JSON), counts per WORLD whether an event happened in any round, under the
condition that matters (incentives aligned or not, customer surcharged or not, SEA budget or not), and how
severe it was. breakplan.py --priors <file> then uses these instead of the labelled guesses.

    python measured.py runs/*.json --out ../out/measured_priors.json
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import statistics as stats
from collections import defaultdict

SEA_PLANS = {"sea", "split", "sea_aligned"}
SURCHARGED_TARIFFS = {"surcharge", "share", "targeted"}


def _f(x, default=None):
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


def load(paths: list[str]) -> list[dict]:
    rows = []
    for p in paths:
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        rows += d if isinstance(d, list) else [d]
    return rows


def measure(rows: list[dict], protection: set[str]) -> dict:
    hits: dict[tuple, int] = defaultdict(int)
    n: dict[tuple, int] = defaultdict(int)
    sev: dict[tuple, list[float]] = defaultdict(list)

    def count(key, happened, severity=None):
        n[key] += 1
        if happened:
            hits[key] += 1
            if severity is not None:
                sev[key].append(severity)

    for r in rows:
        tariff = r["tariff"]
        log = r["log"]
        surcharged = tariff in SURCHARGED_TARIFFS
        tcond = "surcharged" if surcharged else "no_surcharge"
        # --- inside actors: split rounds by whether incentives were aligned at that round
        for aligned_cond in ("aligned", "misaligned"):
            rounds = [rec for rec in log if rec["spearhead"] in SEA_PLANS
                      and ((rec["spearhead"] == "sea_aligned") == (aligned_cond == "aligned"))]
            if not rounds:
                continue
            eff = [_f(rec["replies"].get("sales_director", {}).get("reply", {}).get("sea_effort"), 1.0) for rec in rounds]
            fill = [_f(rec["replies"].get("sea_team", {}).get("reply", {}).get("hire_fill_rate"), 1.0) for rec in rounds]
            count(("sales:sea_effort_cut", aligned_cond), min(eff) < 0.7, min(eff))
            count(("sea_team:hires_fail", aligned_cond), min(fill) < 0.7, min(fill))
        # --- the sales director under-executing the US budget (split: both markets compete for attention)
        us_rounds = [rec for rec in log if rec["spearhead"] in ("us", "split")]
        if us_rounds:
            ue = [_f(rec["replies"].get("sales_director", {}).get("reply", {}).get("us_effort"), 1.0) for rec in us_rounds]
            cond = "split" if us_rounds[0]["spearhead"] == "split" else "us_only"
            count(("sales:us_effort_cut", cond), min(ue) < 0.7, min(ue))
        # --- SEA outside actors (only where the plan spends in SEA)
        if any(rec["spearhead"] in SEA_PLANS for rec in log):
            reg = [rec["replies"].get("sea_regulator", {}).get("reply", {}) for rec in log]
            blocks = [_f(x.get("blocked_share_of_sea_growth"), 0.0) for x in reg if x.get("action") not in (None, "none")]
            count(("sea_regulator:local_content", "sea_budget"), bool(blocks) and max(blocks) > 0, max(blocks) if blocks else None)
            riv = [rec["replies"].get("sea_rival", {}).get("reply", {}).get("action") for rec in log]
            count(("sea_rival:price_cut", "sea_budget"), "price_cut" in riv)
            count(("sea_rival:service_push", "sea_budget"), "service_push" in riv)
        # --- US outside actors, by whether this plan surcharges anyone
        tg = [rec["replies"].get("tallgrass", {}).get("reply", {}).get("action") for rec in log]
        count(("tallgrass:price_cut", tcond), "price_cut" in tg)
        count(("tallgrass:service_push", tcond), any(a in ("target_customers", "lead_time_push", "service_push") for a in tg))
        # Harbor Ridge: condition on US investment, not surcharge (in the measured plans the two coincide:
        # every plan without a surcharge also had no US budget, so this split is confounded; labelled as such)
        hr = [rec["replies"].get("harbor_ridge", {}).get("reply", {}).get("stance") for rec in log]
        count(("harbor:resist", "us_budget" if r["spearhead"] in ("us", "split") else "no_us_budget"), "resist" in hr)
        # --- customers: only the ones this plan actually surcharges (targeted: the 7 without protection)
        for cid_key in {k for rec in log for k in rec["replies"] if k.startswith("customer:")}:
            cid = cid_key.split(":", 1)[1]
            is_surcharged = tariff in ("surcharge", "share") or (tariff == "targeted" and cid not in protection)
            # not surcharged (hold plans, and protection customers under 'targeted'): the base rate
            group = ("protection" if cid in protection else "no_protection") if is_surcharged else "not_surcharged"
            rep = [rec["replies"].get(cid_key, {}).get("reply", {}) for rec in log]
            count(("cancel", group), any(x.get("action") == "cancel" for x in rep))
            count(("service", group), any(bool(x.get("drop_service_contract")) for x in rep))

    out = {}
    for key in sorted(n):
        eid, cond = key
        k, m = hits[key], n[key]
        out.setdefault(eid, {})[cond] = {
            "p": k / m if m else None, "hits": k, "worlds": m,
            "severity_median": stats.median(sev[key]) if sev[key] else None}
    return out


def table(meas: dict, runs: int) -> str:
    L = [f"Measured in {runs} live rehearsals (AI actors). p = share of worlds where it happened at least once.", "",
         "| Event | Condition | p | Worlds | Median severity |", "|---|---|---|---|---|"]
    for eid, conds in meas.items():
        for cond, v in conds.items():
            s = v["severity_median"]
            L.append(f"| `{eid}` | {cond} | {v['p']:.0%} | {v['hits']}/{v['worlds']} | {'' if s is None else f'{s:.2f}'} |")
    return "\n".join(L) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out", default="../out/measured_priors.json")
    ap.add_argument("--source", default="live LLM rehearsals")
    a = ap.parse_args()
    paths = [p for f in a.files for p in glob.glob(f)]
    rows = load(paths)
    from world import World
    protection = {o.customer_id for o in World.load().orders if o.protection}
    meas = measure(rows, protection)
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump({"source": a.source, "runs": len(rows), "events": meas}, f, indent=1)
    md = table(meas, len(rows))
    with open(os.path.splitext(a.out)[0] + ".md", "w", encoding="utf-8") as f:
        f.write(md)
    print(md)
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
