"""Correctness tests for the deterministic layer + mutation test of the tripwire detector.

    py -3 test_world.py

1. Case figures: the world model must reproduce every number the case documents publish.
2. Mutation test: inject random readings (incl. exact band boundaries) into copies of the
   raw data and check the detector classifies them against an independently hand-coded
   band table. Reports recall/precision of 'stale tripwire' detection.
"""
from __future__ import annotations

import copy
import datetime as dt
import random

from world import World, brno_feasibility, brno_other_orders, check_instruments, holiday_factor_from_data, lost_on_price_reading, market_growth, \
    price_losses_by_line, rebate_exposure, schedule_brno, tariff_decision_timing, unmonitored_assumptions, \
    us_service_capacity

FAILS: list[str] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    print(f"  {'ok  ' if cond else 'FAIL'} {name} {detail}")
    if not cond:
        FAILS.append(name)


def case_figures(w: World) -> None:
    print("== Case figures (from the PDFs / README)")
    e = w.tariff_exposure()
    check("11 open orders", e["orders"] == 11)
    check("€6.2M open list value", abs(e["list_value"] - 6.2e6) < 1)
    check("margin 31% at 5% duty", round(e["margin_pct_at_5"]) == 31, f"{e['margin_pct_at_5']:.2f}")
    check("margin 18% at 15% duty", round(e["margin_pct_at_15"]) == 18, f"{e['margin_pct_at_15']:.2f}")
    check("4 ask for price protection", e["protection_customers"] == 4)
    check("€620k extra duty", abs(e["extra_duty_if_prices_hold"] - 620_000) < 1)
    inst = {c.instrument_id: c for c in check_instruments(w)}
    check("Brno register says 410", inst["brno-assembly-hours"].recorded_value == 410)
    check("Brno raw latest below 400", inst["brno-assembly-hours"].latest_value < 400)
    check("Brno flagged stale", inst["brno-assembly-hours"].stale)
    check("renewals 84% (Q3)", round(inst["renewals"].latest_value) == 84)
    check("lost-on-price 30% (Oct)", inst["lost-on-price"].latest_value == 30)
    check("tariff 15% from Nov", inst["tariff-rate"].latest_value == 15)
    mg = market_growth(w)
    check("SEA growth in 8-11%", 8 <= mg["Southeast Asia"]["growth_pct"] <= 11)
    check("US growth in 5-6%", 5 <= mg["United States"]["growth_pct"] <= 6)
    check("US adds more € demand than SEA", mg["United States"]["added_demand_eur_m"] > mg["Southeast Asia"]["added_demand_eur_m"])
    # rebate formula reproduces the one non-zero historical rebate (2025-Q2: 5.7% growth -> €32,068)
    hr = {r["month"]: r for r in w.raw["harbor_ridge_monthly"]}
    q = ["2025-04", "2025-05", "2025-06"]
    cur = sum(float(hr[m]["volume_at_constant_prices_eur"]) for m in q)
    prev = sum(float(hr[m]["prior_year_volume_at_constant_prices_eur"]) for m in q)
    check("rebate = 3% of quarterly YoY growth", abs(0.03 * (cur - prev) - 32068) < 2, f"{0.03*(cur-prev):.0f} vs 32068")
    check("rebate zero when no growth", rebate_exposure(w, 0)["rebate_per_year"] == 0)
    s = schedule_brno(w.orders, 368)
    check("no late orders at 368 h/wk without a Christmas dip", all(x["slip_days"] == 0 for x in s))
    check("schedule covers all orders", len(s) == 11)

    print("== Facts added from the team review (Abdo's PLAN.md), verified against the data")
    pl = price_losses_by_line(w)["by_line"]
    check("P17 price losses: 52 dosing / 31 process / 6 separators", (pl.get("Dosing pumps"), pl.get("Process pumps"), pl.get("Separators")) == (52, 31, 6))
    lop = lost_on_price_reading(w)
    check("P6 Oct reading is 3 of 10 deals, trailing 43%", (lop["lost_on_price"], lop["lost_deals"], lop["trailing_12m_pct"]) == (3, 10, 43.0))
    eu = brno_other_orders(w)
    check("P13 European hours at Brno fell >30%", eu["drop_pct"] > 30, f"{eu['drop_pct']:.0f}%")
    um = {u["assumption_id"] for u in unmonitored_assumptions(w) if not u["has_instrument"]}
    check("P11 sea-demand and one-market-focus unmonitored", um == {"sea-demand", "one-market-focus"})
    rn = {o.customer: o.service_renewal_date for o in w.orders if o.protection and o.service_renewal_date}
    check("P7 Brindlemoor renews 2026-12-04, Rushholt 2026-12-20",
          rn.get("Brindlemoor Regional Water Utility") == dt.date(2026, 12, 4) and rn.get("Rushholt Produce Packers") == dt.date(2026, 12, 20))
    t = tariff_decision_timing(w)
    check("P8 first order ships 2026-11-30 to a protection customer", t["first_order_ships"] == "2026-11-30" and t["first_order_asked_protection"])
    sv = us_service_capacity(w)
    check("P14 US field engineers down under hiring freeze", sv["hiring_freeze"] and sv["field_engineers_now"] < sv["field_engineers_peak"])
    f = brno_feasibility(w, holiday_factor=0.5)
    check("P12 on-time needs more than today's 368 h/wk once Christmas is counted (50% dip)", f["min_hours_per_week_on_time"] > 368, f"needs {f['min_hours_per_week_on_time']}")
    f1 = brno_feasibility(w, holiday_factor=1.0)
    check("P12 sanity: without a dip, 368 h/wk is enough", f1["min_hours_per_week_on_time"] <= 368, f"needs {f1['min_hours_per_week_on_time']}")
    hf = holiday_factor_from_data(w)
    check("Christmas dip measured from data (2024, 2025) is 55-60% of a normal week", 0.55 <= hf["factor"] <= 0.60, str(hf["by_year"]))
    from assumptions import DEFAULTS
    check("registry's christmas factor matches the data", abs(DEFAULTS["christmas_capacity_factor"].value - hf["factor"]) < 0.005)
    fd = brno_feasibility(w, holiday_factor=hf["factor"])
    check("borderline: 368 h/wk late, 376 h/wk on time (measured dip)",
          any(r["hours_per_week"] == 368 and r["late_orders"] > 0 for r in fd["by_capacity"])
          and any(r["hours_per_week"] == 376 and r["late_orders"] == 0 for r in fd["by_capacity"]), f"needs {fd['min_hours_per_week_on_time']}")
    hol = schedule_brno(w.orders, 368, holiday_factor=0.0)
    check("holiday shutdown never makes an order earlier", all(a["finish"] >= b["finish"] for a, b in zip(hol, s)))


# Independent band table (hand-coded from instruments.csv; NOT parsed by the code under test)
BANDS = {
    "tariff-rate":             lambda v: "holding" if v < 10 else ("weakened" if v < 15 else "not holding"),
    "brno-assembly-hours":     lambda v: "holding" if v >= 400 else ("weakened" if v >= 300 else "not holding"),
    "renewals":                lambda v: "holding" if v >= 90 else ("weakened" if v >= 80 else "not holding"),
    "us-duty-rate":            lambda v: "holding" if v >= 12 else ("weakened" if v >= 6 else "not holding"),
    "tariffs-end-probability": lambda v: "holding" if v < 40 else ("weakened" if v < 70 else "not holding"),
    "lost-on-price":           lambda v: "holding" if v >= 35 else ("weakened" if v >= 25 else "not holding"),
}
BOUNDARIES = {"tariff-rate": [10, 15], "brno-assembly-hours": [300, 400], "renewals": [80, 90],
              "us-duty-rate": [6, 12], "tariffs-end-probability": [40, 70], "lost-on-price": [25, 35]}
RANGE = {"tariff-rate": (0, 30), "brno-assembly-hours": (150, 600), "renewals": (50, 100),
         "us-duty-rate": (0, 25), "tariffs-end-probability": (0, 100), "lost-on-price": (0, 70)}


def inject(w: World, iid: str, v: float) -> None:
    """Overwrite the raw row the detector should read for this instrument."""
    raw = w.raw
    if iid == "tariff-rate":
        rows = [r for r in raw["tariff_schedule"] if r["product_group"].startswith("Process equipment") and r["effective_from"]]
        max(rows, key=lambda r: r["effective_from"])["tariff_pct"] = str(v)
    elif iid == "brno-assembly-hours":
        [r for r in raw["brno_assembly_hours_weekly"] if r["basis"] == "actual"][-1]["assembly_hours_us_orders"] = str(v)
    elif iid == "renewals":
        [r for r in raw["us_service_renewals_quarterly"] if r["status"] == "complete"][-1]["renewal_rate_pct"] = str(v)
    elif iid == "us-duty-rate":
        raw["us_duty_rate_eu_dosing_pumps_monthly"][-1]["effective_duty_rate_pct"] = str(v)
    elif iid == "tariffs-end-probability":
        raw["us_tariffs_end_probability_daily"][-1]["probability_pct"] = str(v)
    elif iid == "lost-on-price":
        [r for r in raw["us_lost_deals_price_share_monthly"] if r["period_status"] == "closed"][-1]["price_share_pct"] = str(v)


def mutation_test(w: World, trials_per_instrument: int = 300, seed: int = 7) -> None:
    print("== Mutation test: stale-tripwire detection")
    rng = random.Random(seed)
    tp = fp = fn = tn = band_ok = n = 0
    recorded = {c.instrument_id: c.recorded_outcome for c in check_instruments(w)}
    for iid in BANDS:
        values = [b + d for b in BOUNDARIES[iid] for d in (-0.01, 0, 0.01)]
        values += [round(rng.uniform(*RANGE[iid]), 1) for _ in range(trials_per_instrument)]
        for v in values:
            m = copy.deepcopy(w)
            inject(m, iid, v)
            got = {c.instrument_id: c for c in check_instruments(m)}[iid]
            want_band = BANDS[iid](v)
            want_stale = want_band != recorded[iid]
            n += 1
            band_ok += got.latest_outcome == want_band
            if got.stale and want_stale: tp += 1
            elif got.stale and not want_stale: fp += 1
            elif not got.stale and want_stale: fn += 1
            else: tn += 1
    recall = tp / (tp + fn) if tp + fn else 1.0
    precision = tp / (tp + fp) if tp + fp else 1.0
    print(f"  {n} mutated datasets: band accuracy {band_ok/n:.1%}, stale recall {recall:.1%}, precision {precision:.1%}")
    check("band accuracy >= 95%", band_ok / n >= 0.95)
    check("stale recall >= 95%", recall >= 0.95)
    check("stale precision >= 95%", precision >= 0.95)


def branch_recognition(w: World) -> None:
    """The watcher must say which rehearsed branch reality is on, and flip when the world picks the other one."""
    import watcher
    print("== Branch recognition (watcher)")
    st = lambda d, feed: {b["id"]: b["status"] for b in watcher.check(w, d, feed)["branches"]}
    now, mid, late = st(None, False), st(dt.date(2027, 1, 20), True), st(dt.date(2027, 2, 15), True)
    check("case date: on 'tariffs stay'", now["tariffs-stay"] == "on this branch", now["tariffs-stay"])
    check("case date: not on 'tariff deal'", now["tariff-deal"] == "not on it", now["tariff-deal"])
    check("case date: Brno squeeze recognised (368 h < 400)", now["brno-squeeze"] == "on this branch")
    check("pay-plan branch flagged as a blind spot (no instrument)", now["incentive-drag"] == "blind spot")
    check("20 Jan: between the two tariff branches", mid["tariffs-stay"] == mid["tariff-deal"] == "partly", str(mid))
    check("15 Feb: flipped to 'tariff deal'", late["tariff-deal"] == "on this branch" and late["tariffs-stay"] == "not on it")


def fx_cushion(w: World) -> None:
    from world import fx_since_order
    print("== FX since order dates (real ECB data)")
    f = fx_since_order(w)
    check("latest ECB EUR/USD 1.1165 on 2026-11-06", f["latest"] == 1.1165 and f["latest_at"] == "2026-11-06")
    check("euro 2-4% cheaper in USD than at every order date (cushion, not amplifier)",
          all(-4.2 < r["usd_cost_change_pct"] < -1.5 for r in f["orders"]), f"avg {f['all_usd_cost_change_pct']:.2f}%")


def audit_fixes(w: World) -> None:
    from assumptions import Assumptions
    from econ import State, duty_rate
    from issues import build_issues
    from world import assumption_conflicts
    print("== Audit fixes (sat pm)")
    A = Assumptions()
    o = min(w.orders, key=lambda o: o.ship_date)
    st = State(spearhead="sea", tariff="hold"); st.revealed.append("tariff-deal")
    check("tariff deal: order shipping before 1 Feb still pays 15%", duty_rate(o, st, A) == 0.15)
    st.delays[o.customer_id] = 10
    check("tariff deal: same order delayed past 1 Feb pays 5% (delays now count)", duty_rate(o, st, A) == A["tariff_deal_duty"])
    conf = assumption_conflicts(w)
    check("register-wide scan finds the opposite tariff bets (tariff-rate <10 vs us-duty-rate >=12)",
          any({c["a"], c["b"]} == {"tariff-rate", "us-duty-rate"} for c in conf), str(conf))
    ids = {i.issue_id for i in build_issues(w)}
    check("20 computed issues incl. register-bets-both-ways and spearhead-reversibility",
          len(ids) == 20 and {"register-bets-both-ways", "spearhead-reversibility"} <= ids)


def leadership_outputs(w: World) -> None:
    import leadership as L
    print("== Brief outputs (decision points, opportunities, pre-reads, register rows)")
    dps = [d for d in L.decision_points(w) if d["date"]]
    check("decision points dated and sorted; first = tariff response by 30 Nov",
          dps == sorted(dps, key=lambda d: d["date"]) and dps[0]["date"] == "2026-11-30")
    check("protection renewals are decision points (Brindlemoor 4 Dec, Rushholt 20 Dec)",
          {"2026-12-04", "2026-12-20"} <= {d["date"] for d in dps})
    pr = L.prereads(w)
    check("one pre-read per executive in people.csv (6), each with a question", len(pr) == 6 and all(r["question"] for r in pr))
    check("sales director's pre-read flags the 3 unowned spearhead assumptions",
          sum("Unowned" in n for r in pr for n in r["notes"]) == 3)
    check("at least 4 opportunities, all with evidence", len(L.opportunities(w)) >= 4)


def regulator_structure(w: World) -> None:
    import leadership as L
    from actors import build_actors
    from assumptions import Assumptions
    from econ import State
    print("== SEA regulator: AI picks the action, code applies the effect")
    A = Assumptions(); reg = build_actors(w)["sea_regulator"]
    st = State(spearhead="sea", tariff="hold")
    reg.apply(st, {"action": "adopt_rule", "blocked_share_of_sea_growth": 0.9}, A, w)
    check("no binding rule without a prior consultation (first 'adopt_rule' opens one)", st.sea_consultation and st.sea_local_content_block == 0)
    reg.apply(st, {"action": "adopt_rule", "blocked_share_of_sea_growth": 0.9}, A, w)
    check("the rule's effect comes from the registry (15%), never from the AI's number", st.sea_local_content_block == A["local_content_block"] == 0.15)
    th = L.local_content_threshold(w)
    check("threshold: a rule alone breaks the realigned SEA plan at 46% of SEA growth blocked", th == 0.46, str(th))


def us_assembly_option(w: World) -> None:
    from assumptions import Assumptions
    from econ import TARIFF_MOVES, State, us_assembly_pnl
    print("== US final assembly (the case's third tariff option)")
    A = Assumptions()
    u = us_assembly_pnl(w, State(spearhead="sea_aligned", tariff="us_assembly"), A)
    fit = w.brno_capacity()["latest_actual"] - A["fitter_loss_hours"]
    check("modelled as a tariff move", "us_assembly" in TARIFF_MOVES)
    check("a cell in ~13 weeks can take the 4 scheduled orders shipping from 26 Feb",
          u["moved"] == ["US-SEP-2608", "US-SEP-2609", "US-SEP-2610", "US-SEP-2611"], str(u["moved"]))
    check("on duty alone it loses money per order (about 28k saved vs 46k extra)",
          27_000 < u["duty_saved_per_order"] < 29_000 and 45_000 < u["extra_cost_per_order"] < 47_000,
          f"{u['duty_saved_per_order']:.0f} vs {u['extra_cost_per_order']:.0f}")
    check("what would have to be true: US value added >= ~49% of customs value", 0.47 < u["va_needed"] < 0.51,
          f"{u['va_needed']:.2f}")
    check("it buys Brno capacity: 0 late orders if a third fitter leaves (vs 3)",
          u["late"][("us_assembly", fit)][0] == 0 and u["late"][("hold", fit)][0] == 3)


def heldout_sanity() -> None:
    import csv, os
    import heldout
    import world as wm
    from issues import build_issues
    print("== Held-out anomalies (baseline.py)")
    out = heldout.make()
    ev = open(os.path.join(out, "events_log.csv"), encoding="utf-8").read()
    sg = [r for r in csv.DictReader(open(os.path.join(out, "headcount_monthly.csv"), encoding="utf-8"))
          if r["site"] == "Singapore" and r["month"] in ("2026-10", "2026-11")]
    check("H1/H3/H4 injected into the copy", all(k in ev for k in ("domestic-content", "Bramwell Fluid Controls dosing pumps", "fire-safety")))
    check("H2 Singapore 26 -> 22 -> 21", [r["headcount_end_of_month"] for r in sg] == ["22", "21"])
    clean = [(i.title, i.evidence) for i in build_issues(World.load())]
    old = wm.DATA_DIR
    try:
        wm.DATA_DIR = out
        held = [(i.title, i.evidence) for i in build_issues(wm.World.load())]
    finally:
        wm.DATA_DIR = old
    check("injections leave all planted issues unchanged", clean == held)


def backtest_leakage() -> None:
    import backtest
    print("== Backtest (no leakage)")
    P = {c: backtest.prompts(c) for c in backtest.MOVE}  # raises SystemExit on any post-cutoff date
    check("no post-cutoff date in any actor's data", all(not backtest.leakage(v[2]) for p in P.values() for v in p.values()))
    check("leakage detector catches a planted date", backtest.leakage("reading 2025-06-03") == ["2025-06-03"])
    act = backtest.actuals()
    check("actual win rate Jun-Aug 2025 = 44.2%", abs(act["post"]["all"]["win_rate"] - 44.2) < 0.1, f"{act['post']['all']['win_rate']:.1f}")
    check("actual lost-on-price share 18.8% -> 37.9%", abs(act["pre"]["all"]["price_share_of_losses"] - 18.8) < 0.1
          and abs(act["post"]["all"]["price_share_of_losses"] - 37.9) < 0.1)
    check("local rivals +1.5 pts by Aug 2025", abs(act["rival_price_change_pct"] - 1.5) < 1e-9)
    backtest.use("oct25")
    P2 = {c: backtest.prompts(c) for c in backtest.MOVE}
    a2 = backtest.actuals()
    check("episode 2 (8% -> 12%, Oct 2025): no date after 30 Sep 2025 in any actor's data",
          all(not backtest.leakage(v[2]) for p in P2.values() for v in p.values()))
    check("episode 2 actuals: win 47.7% -> 40.7%, lost on price 35.7% -> 45.7%, rivals hold",
          abs(a2["pre"]["all"]["win_rate"] - 47.7) < 0.1 and abs(a2["post"]["all"]["win_rate"] - 40.7) < 0.1
          and abs(a2["post"]["all"]["price_share_of_losses"] - 45.7) < 0.1 and a2["rival_price_change_pct"] == 0)
    backtest.use("jun25")


def time_and_previews(w: World) -> None:
    """Review fixes: production accumulates across rounds; a response's preview equals its executed consequence."""
    import copy, datetime as dt
    from assumptions import Assumptions
    from econ import State, capacity_check, evaluate, shipped_customers
    from engine import response_options, ROUND_DATES
    print("== Time advances production; previews match execution")
    h = w.brno_capacity()["latest_actual"]
    # round 1 ran at full hours; by 1 Mar a fitter has gone. Orders finished before that must not move.
    st = State(spearhead="sea", tariff="hold", brno_hours=h - 40, date=ROUND_DATES[3], capacity_log=[(ROUND_DATES[0], h)])
    full = {s["order"]: s["finish"] for s in capacity_check(w, State(spearhead="sea", tariff="hold", brno_hours=h), Assumptions())["schedule"]}
    late = {s["order"]: s["finish"] for s in capacity_check(w, st, Assumptions())["schedule"]}
    done = [o for o, f in full.items() if f < ROUND_DATES[3]]
    check("a capacity cut on 1 Mar leaves earlier production unchanged", done and all(late[o] == full[o] for o in done),
          f"{len(done)} orders finished before 1 Mar")
    now = State(spearhead="sea", tariff="hold", brno_hours=h - 40)
    moved = {s["order"]: s["finish"] for s in capacity_check(w, now, Assumptions())["schedule"]}
    check("the same cut from today does move production", moved != full)
    check("orders shipped by 1 Mar are recognised", len(shipped_customers(w, st, Assumptions())) > 0)
    check("nothing has shipped on day one", not shipped_customers(w, now, Assumptions()))
    st = State(spearhead="sea", tariff="hold", brno_hours=h, harbor_stance="conditional",
               overtime_cost=Assumptions()["overtime_cost_per_hour"])
    ok = True
    for o in response_options(w, st, Assumptions()):
        t = copy.deepcopy(st); o["apply"](t)
        ok &= abs(evaluate(w, t, Assumptions())["value"] - o["value"]) < 1
    check("every response's preview equals its executed value (Harbor Ridge conditional)", ok)


def distance_sensitivity(w: World) -> None:
    """The sensitivity stated on the Step 6 page (web.py): keep the text and the code in step."""
    import breakplan as B
    from assumptions import Assumptions
    print("== Distance to failure: sensitivity stated on the page")
    d = {}
    for loss in (0.15, 0.25, 0.35):
        A = Assumptions(); ev = B.build_events(w, A)
        d[loss] = [B.analyse_plan(w, A, ev, s, "hold", loss, 4, 3)["distance_to_failure"] for s in ("sea", "sea_aligned")]
    check("proposal breaks on 1 event at 15/25/35% break lines", [d[l][0] for l in d] == [1, 1, 1], str(d))
    check("realigned plan: 1, 3, >4 events at 15/25/35%", [d[l][1] for l in d] == [1, 3, None], str(d))
    r = B.effort_range(w)
    check("pay-plan claim holds over a wide effort range: breaks the plan alone below ~61%, biggest single risk "
          "below ~74%, measured 33%", 0.59 < r["breaks_alone_below"] < 0.63 and 0.72 < r["biggest_below"] < 0.76
          and r["measured"] < r["breaks_alone_below"], str(r))
    for eff, want in ((0.5, 1), (0.7, 2)):
        A = Assumptions({"sea_effort_misaligned": eff})
        got = B.analyse_plan(w, A, B.build_events(w, A), "sea", "hold", 0.25, 4, 3)["distance_to_failure"]
        check(f"proposal distance {want} when effort falls to {eff:.0%}", got == want, str(got))


def abdo_ports(w: World) -> None:
    """Ported from Abdo: precomputed Step 6, the TKDN consultation trigger, realign timing, --harden."""
    import precompute, priors as PR
    from assumptions import Assumptions
    from econ import State
    from engine import apply_shock, SURPRISES, SHOCK_LIBRARY
    print("== Abdo ports: precomputed Step 6, TKDN trigger, realign timing, harden")
    pre = precompute.load()
    check("precomputed Step 6 file exists", pre is not None)
    check("precomputed Step 6 rows match the model (rerun precompute.py if not)",
          pre is not None and pre["options"] == precompute.options_rows(w))
    st = State(spearhead="sea", tariff="hold")
    apply_shock(st, "sea-local-content-consultation", Assumptions())
    check("TKDN consultation shock opens a consultation", st.sea_consultation)
    check("TKDN shock is public, in the library last", SURPRISES["sea-local-content-consultation"]["public"]
          and list(SHOCK_LIBRARY)[-1] == "sea-local-content-consultation")
    check("never realigning costs ~39% of median value (Abdo, live)", abs(PR.never_realign_cost() - 0.386) < 0.005)
    h = {x["plan"]: x for x in pre["strengthened"]} if pre else {}
    check("harden: realigning is what strengthens the proposal", h.get("sea:hold", {}).get("strengthened", {}).get("levers") == ["realign"])
    check("harden: the US reserve and overtime are never part of the strongest version of a plan",
          all(not set(x["strengthened"]["levers"]) - {"realign"} for x in h.values()))
    check("harden: the US reserve makes every realigned SEA plan more fragile",
          all(x["each_response_alone"]["us_reserve"] < 0 for p, x in h.items() if p.startswith("sea_aligned")))


def duty_from_ship_date(w: World) -> None:
    """Astra #3: duty follows the date an order can actually ship, including Brno's finish date."""
    from assumptions import Assumptions
    from econ import State, duty_rate, effective_ship_date, ship_finish
    print("== Duty follows the feasible ship date")
    A = Assumptions()
    st = State(spearhead="sea", tariff="hold", brno_hours=120.0, revealed=["tariff-deal"])
    fin = ship_finish(w, st, A)
    slips = [o for o in w.orders if o.ship_date < dt.date(2027, 2, 1) <= fin.get(o.order_id, o.ship_date)]
    check("at 120 h/week some orders due before 1 Feb finish after it", bool(slips), str(len(slips)))
    o = slips[0] if slips else w.orders[0]
    check("such an order ships when Brno finishes it", effective_ship_date(o, st, fin) == fin.get(o.order_id))
    check("so it pays the post-deal duty", duty_rate(o, st, A, fin) == A["tariff_deal_duty"])
    check("without the schedule it would pay 15%", duty_rate(o, st, A) == 0.15)


def judge_upgrades(w: World) -> None:
    """What the sales director saw, the decision memo, the price of realigning late."""
    import boundaries as BD, memo
    from assumptions import Assumptions
    from econ import late_realignment_cost
    print("== What the actor saw; decision memo; cost of realigning late")
    c = BD.sales_director_card(w)
    check("the sales director's round-2 prompt contains the drafted pay plan", "60% on US bookings" in c["passage_it_saw"])
    check("it did not see the plan in round 1", not c["saw_plan_in_round_1"])
    check("no outside actor saw the pay plan", not c["outside_saw_plan"] and len(c["outside_never_saw"]) >= 10,
          f"{len(c['outside_never_saw'])} outside actors")
    check("all numbers it cited were in its prompt", c["numbers_cited"] == c["numbers_found_in_prompt"] > 0)
    check("its standing brief doesn't tell it what to do with the plan",
          c["standing_brief_line"].startswith("Your pay follows") and "effort" not in c["standing_brief_line"].lower())
    m = memo.build(w)
    check("memo has the first deadline and the pay-plan decision", "2026-11-30" in m and "Realign (or not) the 2027 incentive plan" in m)
    check("memo recommends holding prices, consistent with the watcher", "Hold US list prices" in m and "Apply the targeted" not in m)
    r = late_realignment_cost(w, Assumptions(), 4)
    check("realigning 4 weeks late costs about €77k of SEA margin (effort only)", 70_000 < r["cost"] < 85_000, f"{r['cost']:.0f}")


def parametric_model(w: World) -> None:
    """Vireon as one config of the company-agnostic value model: same euros as econ.py, same distances as breakplan."""
    import random
    import breakplan as B, parametric as P, precompute, vireon_spec as V
    from assumptions import Assumptions
    from econ import evaluate
    print("== Generic value model: Vireon is one config")
    A = Assumptions()
    spec = V.build_spec(w, A)
    ev = B.build_events(w, A)
    rng, worst, n = random.Random(1), 0.0, 0
    for plan in spec.plans:
        s_, t_ = plan.split(":")
        for c in [()] + [(e,) for e in ev] + [tuple(rng.sample(ev, rng.randint(2, 4))) for _ in range(5)]:
            st = B.base_state(w, s_, t_, A)
            for e in c:
                if e.applies(w, st, A):
                    e.apply(w, st, A)
            worst = max(worst, abs(evaluate(w, st, A)["value"] - P.value(spec, V.scenario_from_state(w, st, A, spec))))
            n += 1
    check(f"generic model = econ.py to the cent on {n} states (every plan, every event, random combinations)",
          worst < 0.01, f"max diff {worst:.4f}")
    J = P.Spec.load(V.OUT)
    check("companies/vireon.json alone reproduces all 20 plans' values (rerun vireon_spec.py if not)",
          all(abs(P.value(J, J.base(p)) - evaluate(w, B.base_state(w, *p.split(":"), A), A)["value"]) < 0.01 for p in J.plans))
    pre = {r["plan"]: r for r in precompute.load()["options"]}
    same = [p for p in pre if P.distance_to_failure(J, p)["distance_to_failure"] == pre[p]["distance_to_failure"]]
    check("the generic distance to failure matches breakplan on every Step 6 plan", len(same) == len(pre), f"{len(same)}/{len(pre)}")


def timing_locks(w: World) -> None:
    """Astra's review: a later switch must not reprice shipped orders, and a late US-assembly decision ramps up late."""
    import copy
    import econ as E
    from assumptions import Assumptions
    print("== Timing: terms lock at shipment; US assembly ramps from the decision date")
    A = Assumptions()
    st = E.State(spearhead="sea", tariff="hold", brno_hours=w.brno_capacity()["latest_actual"])
    st.capacity_log.append((E.TODAY, st.brno_hours))
    st.date = dt.date(2026, 12, 15)
    fin = E.ship_finish(w, st, A)
    shipped = [o for o in w.orders if E.effective_ship_date(o, st, fin) < st.date]
    sw = copy.deepcopy(st)
    sw.set_tariff("surcharge")
    check("15 Dec: two orders have shipped (US-SEP-2601, 2602)", sorted(o.order_id for o in shipped) == ["US-SEP-2601", "US-SEP-2602"])
    check("switching to a surcharge on 15 Dec adds nothing to orders already shipped (was €111,200)",
          sum(E.surcharge_for(o, sw, A, fin) * o.list_value for o in shipped) == 0)
    check("... and does surcharge the orders still to ship",
          all(E.surcharge_for(o, sw, A, fin) > 0 for o in w.orders if o not in shipped))
    late = E.State(spearhead="sea", tariff="hold", brno_hours=st.brno_hours)
    late.date = dt.date(2027, 1, 20)
    late.set_tariff("us_assembly")
    early = E.State(spearhead="sea", tariff="us_assembly", brno_hours=st.brno_hours)
    check("US assembly from the case date takes the 4 scheduled orders shipping from 26 Feb", len(E.us_movable(w, early, A)) == 4)
    check("US assembly chosen on 20 Jan opens too late for any open order (was the same 4)", not E.us_movable(w, late, A))
    mid = E.State(spearhead="sea", tariff="hold", brno_hours=st.brno_hours)
    mid.date = dt.date(2026, 12, 15)
    mid.set_tariff("us_assembly")
    check("chosen on 15 Dec it opens mid-March and takes only the last orders",
          0 < len(E.us_movable(w, mid, A)) < 4, str(sorted(E.us_movable(w, mid, A))))
    check("a policy set at the start applies to every order (no change for the drafted plans)",
          E.tariff_at(early, dt.date(2026, 11, 30)) == "us_assembly" and E.tariff_at(sw, dt.date(2026, 12, 11)) == "hold")


def stress_test() -> None:
    """Astra's four-step demonstration (stress.py): the saved story matches the model, and each step's finding holds."""
    import json
    import llm
    import stress as S
    import web
    from assumptions import Assumptions
    print("== Stress test: recommendation, what breaks it, the response, the judge's challenge, both models")
    s = S.story()
    saved = S.load()
    check("demo/stress.json is in step with the model (rerun 'py -3 stress.py --write' if not)",
          saved["rec"] == s["rec"] and saved["alt"] == s["alt"]
          and all(abs(saved["sim"]["plans"][k]["ev"] - s["sim"]["plans"][k]["ev"]) < 1 for k in s["sim"]["plans"]),
          f"{saved['rec']} vs {s['rec']}")
    p = s["sim"]["plans"]
    check("step 1: before reactions SEA realigned leads by ~€30k; with reactions the US + hold plan is best most often",
          s["rec"] == "us:hold" and 25_000 < p["sea_aligned:hold"]["v0"] - p["us:hold"]["v0"] < 35_000
          and p["us:hold"]["best_share"] > 0.6, str({k: round(v["ev"]) for k, v in p.items()}))
    check("step 1: the US plan still leads without a tariff deal", p["us:hold"]["ev_no_deal"] > p["sea_aligned:hold"]["ev_no_deal"])
    check("step 2: every smallest breaking set of the US plan involves Harbor Ridge; granting it leaves none within 3",
          s["via_partner"] == s["n_sets"] > 0 and not s["sets_granted"])
    pr = s["price"]["plans"]
    check("step 3: holding prices forgoes €620k if nobody reacts but beats a full surcharge with reactions",
          abs(pr["us:surcharge"]["v0"] - pr["us:hold"]["v0"] - 620_000) < 1 and pr["us:hold"]["ev"] > pr["us:surcharge"]["ev"]
          and pr["us:hold"]["short_share"] < pr["us:surcharge"]["short_share"])
    check("step 3: the €1M US reserve lets 2 reactions break the realigned SEA plan instead of 3, and costs €250k if tariffs stay",
          len(s["trap_without"][0]["events"]) == 3 and len(s["trap_with"][0]["events"]) == 2
          and abs(s["hedge_cost_no_deal"] - 250_000) < 1_000 and s["reserve_worth"] < 0)
    import breakplan as BP
    A0 = Assumptions()
    v_with = BP.value_with(S._w(), "sea_aligned", "hold", A0, (), ("us_reserve",))
    floor = 0.75 * BP.value_with(S._w(), "sea_aligned", "hold", A0, ())
    check("step 3: neither reaction in the hedge-trap pair breaks the plan alone (with the reserve held)",
          all(all(v_with - v >= floor for v in x["alone"].values()) for x in s["trap_with"]),
          str([(x["events"], [round(v_with - v) for v in x["alone"].values()]) for x in s["trap_with"]]) + f" floor {floor:.0f}")
    hv = s["hedge_variants"]
    check("fair challenge: with option value the hedge can pay on average, but in every variant it makes the plan fall "
          "short more often (the fragility finding survives)",
          all(h["short_with"] > h["short_without"] for h in hv) and any(h["ev_change"] > 0 for h in hv)
          and next(h for h in hv if h["late_release"] == 0 and h["deal_p"] == 0.27)["ev_change"] < 0)
    check("step 4: survives 0% deal odds; flips if the SEA share rate is 0.3", 
          S.challenge({"tariff_deal_p": ["0"]})["verdict"]["verdict"] == "survives"
          and S.challenge({"share_gain_pp_per_m_sea": ["0.3"]})["verdict"]["verdict"] == "flips")
    check("step 4: tipping points sit far from our numbers (SEA rate +50% or more, US rate -30% or more)",
          s["tip_sea"] > 1.5 * Assumptions()["share_gain_pp_per_m_sea"] and s["tip_us"] < 0.7 * Assumptions()["share_gain_pp_per_m_us"])
    anc = S.share_anchor(s)
    check("step 4: the share-gain ratio is anchored in the deal record (US ~2x SEA per opportunity; flips only past ~2.3x cost)",
          1.9 < anc["data_ratio"] < 2.3 and anc["cost_to_flip"] > 2.0 and anc["cost_assumed"] < anc["cost_to_flip"]
          and abs(anc["flip_ratio"] - (s["tip_us"] / s["share_us"]) * anc["model_ratio"]) < 0.02, str(round(anc["cost_to_flip"], 2)))
    check("step 4: bad input is clamped, not a crash", S.challenge({"share_gain_pp_per_m_sea": ["nan"], "tariff_deal_p": ["500"]}) is not None)
    m = {x["claim"][:30]: x["holds"] for x in S.models()}
    check("both models: the pay-plan effect and US + hold robustness hold on both; realigning alone is Qwen only",
          list(m.values())[:3] == ["both", "both", "Qwen only"], str(m))
    calls = []
    real = llm._post
    llm._post = lambda payload: calls.append(payload) or (_ for _ in ()).throw(llm.LLMError("no calls"))
    try:
        html = web.stress_page({}).decode("utf-8")
    finally:
        llm._post = real
    check("the stress page calls no LLM and shows all four steps", not calls and all(f"Step {i}" in html for i in (1, 2, 3, 4)))
    out = {path: web.api(path, {}) for path in web.API if "<" not in path and path != "/api/stress/challenge"}
    out["/api/company/vireon"] = web.api("/api/company/vireon", {})
    check("every JSON endpoint answers and serialises (for Abdo's frontend)",
          all(v is not None for v in out.values()) and all(json.dumps(v, default=str) for v in out.values()),
          str([k for k, v in out.items() if v is None]))
    check("the API carries the same stress numbers as the page", out["/api/stress"]["rec"] == saved["rec"]
          and web.api("/api/company/nobody", {}) is None)
    check("no page or advice still tells the team to hold a €1M US reserve",
          "release the €1M US reserve" not in json.dumps(out["/api/decision-points"]).lower()
          and "release the €1m us reserve" not in out["/api/memo"]["markdown"].lower())


def game_branches() -> None:
    """The game's round-2 choice (branches.py): every option can be forced, files are complete and consistent."""
    import json
    import os
    import branches as BR
    from econ import State
    from engine import response_options
    from assumptions import Assumptions
    print("== Game branches: the player's round-2 choice")
    w, A = World.load(), Assumptions()
    st = State(spearhead="sea", tariff="hold", brno_hours=w.brno_capacity()["latest_actual"])
    st.harbor_demand = {"type": "cost_share", "customer_ids": [o.customer_id for o in w.orders if o.protection]}
    check("no 'waive the surcharge' option when prices are held (nothing to waive)",
          not any("waive" in o["label"] for o in response_options(w, st, A)))
    st.tariff = "surcharge"
    check("... and it is offered when there is a surcharge", any("waive" in o["label"] for o in response_options(w, st, A)))
    d = BR.record("sea:hold", "offline")
    labels = [o["label"] for o in d["round2"]["options"]]
    check("offline: every round-2 option can be forced and played to the end",
          [b["choice"] for b in d["branches"]] == labels and len(labels) >= 5)
    check("offline: exactly one branch is the AI CEO's own choice", sum(b["ai_ceo_choice"] for b in d["branches"]) == 1)
    files = [m for m in BR.MOVES if os.path.exists(os.path.join(BR.OUT, m.replace(":", "_") + ".json"))]
    check(f"recorded live branches exist for all {len(BR.MOVES)} moves", len(files) == len(BR.MOVES), f"{len(files)} found")
    ok = True
    for m in files:
        x = json.load(open(os.path.join(BR.OUT, m.replace(":", "_") + ".json"), encoding="utf-8"))
        ok &= (x["mode"] == "live" and sum(b["ai_ceo_choice"] for b in x["branches"]) == 1
               and [b["choice"] for b in x["branches"]] == [o["label"] for o in x["round2"]["options"]]
               and all(b["falls_short"] == (b["final_value"] < x["floor"]) for b in x["branches"]))
    check("every recorded move: live, one AI CEO choice, a branch per option, 'falls short' matches the floor", ok)
    import storypage
    import web
    html = storypage.build(w, web.headline(), web._quotes()).decode("utf-8")
    check("the story has its 10 chapters, the playable round-2 call and the challenge form",
          all(f"id='s{i}'" in html for i in range(1, 11)) and "class='choice'" in html and 'id="try"' in html)


def company_reports() -> None:
    """Every company in the registry gets the same board report from generic code, with no LLM call."""
    import json
    import os
    import llm
    import registry as REG
    import report as R
    import web
    print("== Board reports: one per company, same sections")
    calls = []
    real = llm._post
    llm._post = lambda payload: calls.append(payload) or (_ for _ in ()).throw(llm.LLMError("no calls on page build"))
    try:
        pages = {s: web.company_page(s).decode("utf-8") for s in REG.COMPANIES}
        cmp_page = web.companies_page().decode("utf-8")
    finally:
        llm._post = real
    check("building every report and the comparison page calls no LLM", not calls)
    anchors = [a for a, _ in R.SECTIONS]
    check("every company's report has every section", all(f"id='{a}'" in pg for pg in pages.values() for a in anchors))
    check("every report shows the company's logo, description and economy",
          all(f"aria-label='{c.name}'" in pages[s] and R.esc(c.description) in pages[s] and "How the money works" in pages[s]
              for s, c in REG.COMPANIES.items()))
    check("the switcher lists every company on every page",
          all(all(f"href='{c.report_url}'" in pg for c in REG.COMPANIES.values()) for pg in list(pages.values()) + [cmp_page]))
    check("unknown company: no page", web.company_page("nobody") is None)
    lq = R.analyse("linden-quay")
    kinds = {r["check"] for r in lq["rules"]}
    check("Linden Quay: the rules find the blind-test problems (double-booked pool, fired tripwire, gate before its "
          "prerequisite, unmonitored deletion, stale status, overdue handbook)",
          {"shared capacity over-committed", "tripwire met, still armed", "gate before its prerequisite", "unmonitored",
           "register not updated", "overdue follow-up"} <= kinds, str(sorted(kinds)))
    fe = json.load(open(REG.get("linden-quay").fresh_eyes, encoding="utf-8"))
    check("Linden Quay: the saved AI read has the definition change the rules can't see (support resolution)",
          any("definition" in f["title"].lower() and "support" in f["title"].lower() for f in fe["findings"]))
    check("Linden Quay: most robust plan is home growth, 2 reactions to break; the surcharge plan breaks most often",
          lq["plans"][0]["plan"] == "home-hold" and lq["plans"][0]["distance_to_failure"] == 2
          and lq["plans"][-1]["plan"] == "balanced-pass", str([p["plan"] for p in lq["plans"]]))
    check("Linden Quay: Nordics must win 1.61x the UK's share points (blind-test finding E3)",
          round(lq["wwhtbt"]["ratio"], 2) == 1.61 and lq["wwhtbt"]["a"] == "Nordics")
    v = R.analyse("vireon")
    check("Vireon: the generic report agrees with the overview: US + hold breaks least often", v["plans"][0]["plan"] == "us:hold")
    check("Vireon: what would have to be true is 2.45x, the same number as the case engine", round(v["wwhtbt"]["ratio"], 2) == 2.45)
    check("Vireon: the generic rules see the unmonitored sea-demand and one-market-focus",
          {"sea-demand", "one-market-focus"} <= {x["a"]["assumption_id"] for x in v["assumptions"] if x["band"] == "unwatched"})
    e = v["economy"]
    check("Vireon economy: 11 open orders worth €6.2M, 15% levy, margin 18% with it (the case's figure)",
          e["orders"] == 11 and abs(e["order_list"] - 6.2e6) < 1 and e["levy_rates"] == [0.15]
          and round(e["order_margin_after"] * 100) == 18)
    check("comparison page has a column per company", all(f"aria-label='{c.name}'" in cmp_page for c in REG.COMPANIES.values()))


if __name__ == "__main__":
    world = World.load()
    case_figures(world)
    mutation_test(world)
    branch_recognition(world)
    fx_cushion(world)
    backtest_leakage()
    heldout_sanity()
    audit_fixes(world)
    leadership_outputs(world)
    regulator_structure(world)
    us_assembly_option(world)
    time_and_previews(world)
    distance_sensitivity(world)
    abdo_ports(world)
    duty_from_ship_date(world)
    judge_upgrades(world)
    parametric_model(world)
    timing_locks(world)
    company_reports()
    stress_test()
    game_branches()
    print(f"\n{'ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED: ' + ', '.join(FAILS)}")
