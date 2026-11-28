"""Backtest: rehearse a move whose outcome is already in the data, using only data from before it.

Move: Vireon's 8% surcharge on the US pump price list from 1 Jun 2025 (separators unchanged).
Actors (LLM) see ONLY rows dated on or before 2025-05-31 (checked automatically: the run aborts if any
date after the cutoff appears in an actor's data). They answer for Jun-Aug 2025. Their answers are then
scored against what the data says happened, next to a persistence baseline ("nothing changes") and a
no-surcharge control (same actors, Vireon absorbs the duty instead).

    py -3 backtest.py --offline           # prompts, leakage check, actuals, persistence baseline; no LLM
    py -3 backtest.py --live --seeds 5    # 5 actors x 2 conditions x 5 seeds = 50 Haiku calls, about $0.05
    py -3 backtest.py --live --episode oct25   # episode 2: the surcharge raised from 8% to 12% on 1 Oct 2025

Caveat: the macro tariff path mirrors real 2025 US-EU events the model may know. What we score (the
fictional rivals' price moves, Vireon's lost-on-price share and win rate, Harbor Ridge volume) is not public.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import re
import statistics as stats
from concurrent.futures import ThreadPoolExecutor

from world import DATA_DIR

# Two episodes in the case's own (synthetic) history. Each: what the actors may see (cutoff), the six months before the
# move (recent history and the persistence baseline), the window scored, the move and a control. The scoring rules and
# bands are the same for both and were fixed before episode 2 was run.
EPISODES = {
    "jun25": {"label": "8% US pump surcharge, 1 Jun 2025",
              "cutoff": "2025-05-31", "pre": ("2024-12", "2025-05"), "post": ("2025-06", "2025-08"),
              "window": "June to August 2025", "move_pct": 8,
              # scored before the 15% duty on 1 Sep and the 12% surcharge in Oct
              "move": "Vireon announces: from 1 June 2025, an 8% tariff surcharge on its US pump price list "
                      "(dosing and process pumps). Separator list prices are unchanged.",
              "control": "Vireon announces: US list prices stay unchanged; Vireon absorbs the 11.7% duty in its margin."},
    "oct25": {"label": "US pump surcharge raised from 8% to 12%, 1 Oct 2025",
              "cutoff": "2025-09-30", "pre": ("2025-04", "2025-09"), "post": ("2025-10", "2025-12"),
              "window": "October to December 2025", "move_pct": 4,
              # scored before the rivals' next price move (Mar 2026). Confound: the US hiring freeze starts the same day.
              "move": "Vireon announces: from 1 October 2025, its US pump tariff surcharge rises from 8% to 12% of list "
                      "price (dosing and process pumps). Separator list prices are unchanged.",
              "control": "Vireon announces: the US pump tariff surcharge stays at 8% of list price; Vireon absorbs the rest "
                         "of the 15% duty in its margin."},
}
EPISODE = "jun25"
CUTOFF, PRE, POST = EPISODES[EPISODE]["cutoff"], EPISODES[EPISODE]["pre"], EPISODES[EPISODE]["post"]


def use(ep: str) -> None:
    """Switch the module to another episode (the functions below read these globals)."""
    global EPISODE, CUTOFF, PRE, POST, MOVE
    e = EPISODES[ep]
    EPISODE, CUTOFF, PRE, POST = ep, e["cutoff"], e["pre"], e["post"]
    MOVE = {"surcharge": e["move"], "control": e["control"]}

SEGMENTS = {"food": "Food processor", "water": "Water utility"}
HERE = os.path.dirname(os.path.abspath(__file__))


def load(name: str) -> list[dict]:
    with open(os.path.join(DATA_DIR, name + ".csv"), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def in_months(m: str, span: tuple[str, str]) -> bool:
    return span[0] <= m[:7] <= span[1]


# ---------------------------------------------------------------- what the actors may see (<= cutoff)
def situation() -> str:
    ev = [r for r in load("events_log") if r["market"] == "United States" and r["date"] <= CUTOFF]
    duty = [r for r in load("us_duty_rate_eu_dosing_pumps_monthly") if r["month"] <= CUTOFF[:7]]
    price = [r for r in load("price_position_monthly")
             if r["market"] == "United States" and "2025-01" <= r["month"] <= CUTOFF[:7]]
    deals = [r for r in load("deals_closed_monthly") if r["market"] == "United States" and in_months(r["month"], PRE)]
    hr = [r for r in load("harbor_ridge_monthly") if "2025-01" <= r["month"] <= CUTOFF[:7]]
    prob = [r for r in load("us_tariffs_end_probability_daily") if r["date"] <= CUTOFF]
    mkt = [r for r in load("dosing_pump_market_annual") if r["region"] == "United States" and r["year"] <= "2024"]
    L = [f"Today is {CUTOFF}. You know nothing that happens after this date.",
         "", "US events so far (events_log.csv):"]
    L += [f"- {r['date']}: {r['event']}" for r in ev]
    L += ["", "Effective US duty on EU-made dosing pumps by month (us_duty_rate_eu_dosing_pumps_monthly.csv): "
          + ", ".join(f"{r['month']} {r['effective_duty_rate_pct']}%" for r in duty[-6:])]
    L += ["", "US price position (price_position_monthly.csv; index 100 = Jan 2025 list):"]
    L += [f"- {r['month']} {r['product_line']}: Vireon list {r['vireon_list_price_index']}, local competitors "
          f"{r['local_competitor_price_index']}, Vireon vs local competitors {r['price_vs_local_competitors']}" for r in price]
    L += ["", "US deals closed by month (deals_closed_monthly.csv):"]
    L += [f"- {r['month']}: won {r['deals_won']}, lost {r['deals_lost']} (on price {r['lost_on_price']}, lead time "
          f"{r['lost_lead_time']}, technical fit {r['lost_technical_fit']}, incumbent {r['lost_incumbent_relationship']}, "
          f"no decision {r['lost_no_decision']})" for r in deals]
    L += ["", "Harbor Ridge (US distributor; 23% commission; 3% rebate on US volume growth) by month "
          "(harbor_ridge_monthly.csv):"]
    L += [f"- {r['month']}: dosing pumps {r['dosing_pump_units']} units, process pumps {r['process_pump_units']}, "
          f"volume at constant prices vs a year earlier {r['volume_growth_yoy_pct']}%" for r in hr]
    L += ["", f"US dosing-pump market {mkt[-1]['year']}: €{mkt[-1]['dosing_pump_market_eur_m']}M, Vireon share "
          f"{mkt[-1]['vireon_share_pct']}% (dosing_pump_market_annual.csv).",
          f"Prediction market 'US tariffs on EU goods end within 12 months': {prob[-1]['probability_pct']}% on "
          f"{prob[-1]['date']} (us_tariffs_end_probability_daily.csv)."]
    return "\n".join(L)


def segment_history(seg: str) -> str:
    rows = [r for r in load("us_pipeline_deals") if r["segment"] == SEGMENTS[seg]
            and r["outcome"] != "open" and in_months(r["closed_on"], PRE)]
    won = sum(r["outcome"] == "won" for r in rows)
    lost = [r for r in rows if r["outcome"] == "lost"]
    price = sum("price" in r["loss_reason"].lower() for r in lost)
    rivals: dict[str, int] = {}
    for r in lost:
        if r["competitor"]:
            rivals[r["competitor"]] = rivals.get(r["competitor"], 0) + 1
    top = ", ".join(f"{k} {v}" for k, v in sorted(rivals.items(), key=lambda kv: -kv[1])[:4])
    return (f"In your segment, {PRE[0]} to {PRE[1]} (us_pipeline_deals.csv): Vireon won {won} and lost {len(lost)} "
            f"competitive deals; {price} of the losses were on price. Deals lost to: {top}.")


MOVE = {"surcharge": EPISODES[EPISODE]["move"], "control": EPISODES[EPISODE]["control"]}

RULES = """You are one actor in a strategy rehearsal about Vireon, a fictional Finnish maker of pumps, dosing equipment and
separators. All companies are fictional. Act in your OWN interest. Use only the facts given. Every number in "reason"
or "evidence" must be copied from the facts or shown as a calculation with its inputs. Put guesses in "assumptions".
Reply with ONE JSON object matching the schema. No prose outside JSON."""

ROLES = {
    "food": ("You speak for the procurement teams of US food processors (dairies, poultry, produce packers) that buy dosing "
             "pumps, process pumps and separators, often through Harbor Ridge. {hist}",
             '{"next_10_bids": {"won": int, "lost_on_price": int, "lost_other": int}, "assumptions": str, "reason": str, '
             '"evidence": str}',
             "Of the next 10 competitive bids in your segment where Vireon bids ({window}), how many will "
             "Vireon win, lose on price, and lose for other reasons? The three numbers must add up to 10."),
    "water": ("You speak for the procurement teams of US municipal water utilities that buy dosing pumps, process pumps "
              "and separators, often through public tenders and through Harbor Ridge. {hist}",
              '{"next_10_bids": {"won": int, "lost_on_price": int, "lost_other": int}, "assumptions": str, "reason": str, '
              '"evidence": str}',
              "Of the next 10 competitive bids in your segment where Vireon bids ({window}), how many will "
              "Vireon win, lose on price, and lose for other reasons? The three numbers must add up to 10."),
    "tallgrass": ("You are the head of pricing at Tallgrass Pump Works, a US maker of dosing and process pumps. Your pumps "
                  "are made in the US, so the EU tariff does not apply to you. You compete with Vireon for the same US "
                  "customers.",
                  '{"list_price_change_pct": float, "effective_month": "YYYY-MM or none", "assumptions": str, '
                  '"reason": str, "evidence": str}',
                  "What change to your US pump list prices do you make in {window} (0 if none)?"),
    "keelson": ("You are the commercial director of Keelson Metering, a US maker of metering (dosing) pumps. Your pumps "
                "are made in the US, so the EU tariff does not apply to you. You compete with Vireon for the same US "
                "customers.",
                '{"list_price_change_pct": float, "effective_month": "YYYY-MM or none", "assumptions": str, '
                '"reason": str, "evidence": str}',
                "What change to your US pump list prices do you make in {window} (0 if none)?"),
    "harbor": ("You are the managing director of Harbor Ridge, Vireon's exclusive US distributor. You earn a 23% commission "
               "on Vireon list value and a 3% rebate when quarterly US volume grows year on year. You also need your "
               "customers' trust.",
               '{"volume_change_yoy_pct": float, "stance": "support|neutral|resist", "assumptions": str, '
               '"reason": str, "evidence": str}',
               "What year-on-year change in your Vireon volume at constant prices do you expect for {window}, and what stance do you take toward Vireon?"),
}

DATE_RE = re.compile(r"\b(20\d\d)-(0[1-9]|1[0-2])(?:-(\d\d))?\b")


def leakage(text: str) -> list[str]:
    """Dates after the cutoff that appear in an actor's data (the forecast question itself is excluded)."""
    return [m.group(0) for m in DATE_RE.finditer(text) if m.group(0) > CUTOFF[:len(m.group(0))]]


def prompts(cond: str) -> dict[str, tuple[str, str, str]]:
    sit = situation()
    out = {}
    for a, (role, schema, question) in ROLES.items():
        role = role.format(hist=segment_history(a) if a in SEGMENTS else "")
        question = question.format(window=EPISODES[EPISODE]["window"])
        data = "SITUATION:\n" + sit + "\n\nYOUR ROLE:\n" + role
        bad = leakage(data)
        if bad:
            raise SystemExit(f"LEAKAGE in {a}: {bad[:5]}")
        user = data + "\n\nVIREON'S MOVE:\n" + MOVE[cond] + "\n\nQUESTION:\n" + question
        out[a] = (RULES + "\n\nJSON SCHEMA:\n" + schema, user, data)
    return out


# ---------------------------------------------------------------- what actually happened (> cutoff)
def actuals() -> dict:
    def deals(span):
        rows = [r for r in load("us_pipeline_deals") if r["outcome"] != "open" and in_months(r["closed_on"], span)]
        res = {}
        for key, seg in [("all", None), *SEGMENTS.items()]:
            rs = [r for r in rows if seg is None or r["segment"] == seg]
            lost = [r for r in rs if r["outcome"] == "lost"]
            price = sum("price" in r["loss_reason"].lower() for r in lost)
            res[key] = {"bids": len(rs), "win_rate": 100 * (len(rs) - len(lost)) / len(rs),
                        "price_share_of_losses": 100 * price / len(lost)}
        return res

    pp = {r["month"]: float(r["local_competitor_price_index"]) for r in load("price_position_monthly")
          if r["market"] == "United States" and r["product_line"] == "Dosing pumps"}
    hr = load("harbor_ridge_monthly")

    def vol(span):
        rs = [r for r in hr if in_months(r["month"], span)]
        return 100 * (sum(float(r["volume_at_constant_prices_eur"]) for r in rs)
                      / sum(float(r["prior_year_volume_at_constant_prices_eur"]) for r in rs) - 1)

    return {"pre": deals(PRE), "post": deals(POST),
            "rival_price_change_pct": pp[POST[1]] - pp[PRE[1]],
            "harbor_volume_yoy_pre_pct": vol((max("2025-01", PRE[0]), PRE[1])), "harbor_volume_yoy_post_pct": vol(POST)}


# ---------------------------------------------------------------- scoring
def aggregate(replies: dict, weights: dict[str, int]) -> dict:
    """Combine one seed's replies into the metrics we score."""
    seg = {}
    for s in SEGMENTS:
        b = (replies.get(s) or {}).get("next_10_bids") or {}
        won, pr, ot = (max(0.0, float(b.get(k, 0) or 0)) for k in ("won", "lost_on_price", "lost_other"))
        tot = won + pr + ot or 1.0
        seg[s] = {"win": 100 * won / tot, "price_share": 100 * pr / max(pr + ot, 1e-9), "w": weights[s],
                  "won": won / tot, "pr": pr / tot, "ot": ot / tot}
    W = sum(v["w"] for v in seg.values())
    pr = sum(v["w"] * v["pr"] for v in seg.values()) / W
    ot = sum(v["w"] * v["ot"] for v in seg.values()) / W
    rivals = [float((replies.get(a) or {}).get("list_price_change_pct", 0) or 0) for a in ("tallgrass", "keelson")]
    return {"win_rate": sum(v["w"] * v["win"] for v in seg.values()) / W,
            "price_share_of_losses": 100 * pr / max(pr + ot, 1e-9),
            "food_price_share": seg["food"]["price_share"], "water_price_share": seg["water"]["price_share"],
            "rival_price_change_pct": stats.mean(rivals),
            "harbor_volume_yoy_pct": float((replies.get("harbor") or {}).get("volume_change_yoy_pct", 0) or 0),
            "harbor_stance": (replies.get("harbor") or {}).get("stance")}


def summarise(per_seed: list[dict]) -> dict:
    keys = [k for k in per_seed[0] if isinstance(per_seed[0][k], (int, float))]
    return {k: {"mean": stats.mean(s[k] for s in per_seed), "lo": min(s[k] for s in per_seed),
                "hi": max(s[k] for s in per_seed)} for k in keys}


def score(move: dict, control: dict | None, act: dict) -> list[dict]:
    pre, post = act["pre"]["all"], act["post"]["all"]
    m = lambda k: move[k]["mean"]
    c = (lambda k: control[k]["mean"]) if control else (lambda k: None)
    rows = [
        ("Local rivals' price response (pts)", m("rival_price_change_pct"), act["rival_price_change_pct"], 0.0,
         1.5, "same call as reality (raise vs hold)",
         (m("rival_price_change_pct") > 0.25) == (act["rival_price_change_pct"] > 0.25)),
        ("Lost-on-price share of losses (%)", m("price_share_of_losses"), post["price_share_of_losses"],
         pre["price_share_of_losses"], 10, "up vs before and vs control",
         m("price_share_of_losses") > pre["price_share_of_losses"] and (c("price_share_of_losses") is None
                                                                       or m("price_share_of_losses") > c("price_share_of_losses"))),
        ("Win rate (%)", m("win_rate"), post["win_rate"], pre["win_rate"], 10, "down vs before and vs control",
         m("win_rate") < pre["win_rate"] and (c("win_rate") is None or m("win_rate") < c("win_rate"))),
        ("Harbor Ridge volume vs a year earlier (%)", m("harbor_volume_yoy_pct"), act["harbor_volume_yoy_post_pct"],
         act["harbor_volume_yoy_pre_pct"], 5, "down vs before and vs control",
         m("harbor_volume_yoy_pct") < act["harbor_volume_yoy_pre_pct"] and (c("harbor_volume_yoy_pct") is None or
                                                                           m("harbor_volume_yoy_pct") < c("harbor_volume_yoy_pct"))),
        ("Food processors more price-driven than water utilities (pts)", m("food_price_share") - m("water_price_share"),
         act["post"]["food"]["price_share_of_losses"] - act["post"]["water"]["price_share_of_losses"],
         act["pre"]["food"]["price_share_of_losses"] - act["pre"]["water"]["price_share_of_losses"], 15,
         "food > water", m("food_price_share") > m("water_price_share")),
    ]
    out = []
    for name, pred, actual, persist, band, dir_text, dir_ok in rows:
        out.append({"metric": name, "rehearsal": pred, "actual": actual, "persistence_baseline": persist,
                    "control": None, "band": band, "direction_expected": dir_text, "direction_hit": bool(dir_ok),
                    "magnitude_hit": abs(pred - actual) <= band, "persistence_hit": abs(persist - actual) <= band,
                    "error": abs(pred - actual), "persistence_error": abs(persist - actual)})
    if control:
        keymap = ["rival_price_change_pct", "price_share_of_losses", "win_rate", "harbor_volume_yoy_pct", None]
        for o, k in zip(out, keymap):
            o["control"] = control[k]["mean"] if k else control["food_price_share"]["mean"] - control["water_price_share"]["mean"]
    return out


def table(rows: list[dict]) -> str:
    L = [f"| Metric ({EPISODES[EPISODE]['window']}) | Rehearsal (surcharge) | No-surcharge control | Persistence | Actual | Direction | Within band |",
         "|---|---|---|---|---|---|---|"]
    for r in rows:
        ctl = f"{r['control']:.1f}" if r["control"] is not None else "-"
        L.append(f"| {r['metric']} | {r['rehearsal']:.1f} | {ctl} | {r['persistence_baseline']:.1f} | {r['actual']:.1f} | "
                 f"{'hit' if r['direction_hit'] else 'MISS'} ({r['direction_expected']}) | "
                 f"{'hit' if r['magnitude_hit'] else 'MISS'} (±{r['band']:g}; persistence "
                 f"{'hit' if r['persistence_hit'] else 'miss'}) |")
    return "\n".join(L)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--live", action="store_true")
    g.add_argument("--offline", action="store_true")
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--episode", choices=list(EPISODES), default="jun25")
    a = ap.parse_args()
    use(a.episode)
    print(f"Episode: {EPISODES[EPISODE]['label']}")

    act = actuals()
    weights = {s: act["pre"][s]["bids"] for s in SEGMENTS}
    P = {c: prompts(c) for c in MOVE}
    print(f"Leakage check: no date after {CUTOFF} in any actor's data ({len(P['surcharge'])} actors x 2 conditions). OK")
    print(f"Actuals {POST[0]}..{POST[1]}: win {act['post']['all']['win_rate']:.1f}% (before {act['pre']['all']['win_rate']:.1f}%), "
          f"lost on price {act['post']['all']['price_share_of_losses']:.1f}% of losses (before "
          f"{act['pre']['all']['price_share_of_losses']:.1f}%), rivals {act['rival_price_change_pct']:+.1f} pts, Harbor Ridge "
          f"volume {act['harbor_volume_yoy_post_pct']:+.1f}% yoy (before {act['harbor_volume_yoy_pre_pct']:+.1f}%)")
    if a.offline:
        print("\nOffline: no actors run. Prompt sizes (chars):", {k: len(v[1]) for k, v in P["surcharge"].items()})
        return

    import grounding
    import llm
    results, ground = {}, []
    for cond in MOVE:
        jobs, keys = [], []
        for seed in range(a.seeds):
            for actor, (system, user, _) in P[cond].items():
                jobs.append((system, user)); keys.append((seed, actor))
        def one(i):  # per-job seed, so chat_many (one seed for all jobs) does not fit
            try:
                return llm.chat(jobs[i][0], jobs[i][1], temperature=0.7, seed=keys[i][0])
            except llm.LLMError as e:
                return e
        with ThreadPoolExecutor(max_workers=8) as ex:
            out = list(ex.map(one, range(len(jobs))))
        per_seed: dict[int, dict] = {}
        for (seed, actor), rep in zip(keys, out):
            if isinstance(rep, Exception):
                print(f"  {cond} seed {seed} {actor}: ERROR {rep}")
                continue
            per_seed.setdefault(seed, {})[actor] = rep
            ground.append(grounding.check(rep, P[cond][actor][1]))
        results[cond] = {"replies": per_seed, "per_seed": [aggregate(per_seed[s], weights) for s in sorted(per_seed)]}
        results[cond]["summary"] = summarise(results[cond]["per_seed"])
    rows = score(results["surcharge"]["summary"], results["control"]["summary"], act)
    g_ok, g_n, g_rate = grounding.rate(ground)
    print("\n" + table(rows))
    print(f"\nSpread across {a.seeds} seeds (surcharge): " + "; ".join(
        f"{k} {v['lo']:.1f}..{v['hi']:.1f}" for k, v in results["surcharge"]["summary"].items()))
    print(f"Harbor Ridge stance by seed: {[s['harbor_stance'] for s in results['surcharge']['per_seed']]}")
    print(f"Grounding: {g_ok}/{g_n} = {g_rate:.1%}.  {llm.spend_line()}")
    os.makedirs(os.path.join(HERE, "runs"), exist_ok=True)
    path = os.path.join(HERE, "runs", f"backtest-{EPISODE}-{dt.datetime.now():%Y%m%d-%H%M%S}.json")
    json.dump({"episode": EPISODE, "cutoff": CUTOFF, "window": POST, "actuals": act, "score": rows, "results": results,
               "grounding": [g_ok, g_n, g_rate], "spend": llm.SPEND}, open(path, "w", encoding="utf-8"), indent=1, default=str)
    print("log:", os.path.relpath(path, HERE))


if __name__ == "__main__":
    main()
