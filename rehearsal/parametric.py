"""A company-agnostic value model: any company is a config, Vireon is one of them.

The engine's maths for Vireon lives in econ.py. This module is the same maths written as generic blocks, so a new
company needs a JSON config, not new code:

- **Order book under a cost shock**: each open order has net revenue, cost and a levy (a tariff, a tax, an FX move)
  charged on a base, part of which can be passed on to the customer.
- **Recurring contracts**: losing one costs its yearly margin over a horizon.
- **Growth bets**: a budget split across markets; each €1M buys share points at a rate, scaled by effectiveness
  factors (sales effort, hiring, rivals, regulation, relationships), and the share becomes revenue at the market's margin.
- **One-off costs**: overtime, set-up, anything else.
- **Events**: an actor's reaction or a surprise, written as changes to those parameters, each with a probability.

    value = order margin - one-off costs - lost contract margin over the horizon + margin from the growth bets

vireon_spec.py expresses Vireon in these blocks, and test_world.py checks that it gives the same value as econ.py,
to the euro, across every plan and event. distance_to_failure() then runs on any config.
"""
from __future__ import annotations

import copy
import itertools
import json
import random
from dataclasses import dataclass, field

# Effectiveness factors a growth bet can carry, and their neutral values
FACTORS = {"effort": 1.0, "hire_fill": 1.0, "rival": 1.0, "block": 0.0, "relationship": 1.0, "gain_multiplier": 1.0}


@dataclass
class Market:
    name: str
    size_m: float                 # market size this year, in millions
    growth_pct: float             # next year's growth
    gross_margin: float
    share_gain_pp_per_m: float    # share points won per 1M of budget at full effectiveness (an assumption)
    team_share: float = 0.0       # share of the budget that buys people (scaled by hire_fill)


@dataclass
class Scenario:
    """Everything that can differ between plans and worlds. Events change these values."""
    option: str
    budget_m: dict[str, float] = field(default_factory=dict)           # per market, after any reserve moves
    budget_drain_m: float = 0.0                                        # paid out of the same budget (e.g. a rebate)
    factors: dict[str, dict[str, float]] = field(default_factory=dict)  # market -> factor -> value
    margin_override: dict[str, float] = field(default_factory=dict)    # market -> gross margin in this world
    orders: dict[str, dict] = field(default_factory=dict)              # order id -> {levy_rate, levy_base, passthrough, extra_cost}
    cancelled: set[str] = field(default_factory=set)                   # order ids
    lost_contracts: set[str] = field(default_factory=set)              # contract ids
    one_off_costs: dict[str, float] = field(default_factory=dict)


@dataclass
class Spec:
    company: str
    currency: str
    markets: dict[str, Market]
    budget_options: dict[str, dict[str, float]]          # budget option -> market -> budget in millions
    orders: dict[str, dict]                              # id -> {customer, net_revenue, cost, list_value, levy_rate}
    contracts: dict[str, dict]                           # id -> {customer, value_per_year, margin}
    horizon_years: float
    events: dict[str, dict] = field(default_factory=dict)  # id -> {label, actor, p, applies_to, effects}
    # plan id -> {budget: option, order_terms: {order id: {...}}, one_off_costs: {...}, label}. A plan is a budget
    # option plus how the order book is handled (e.g. a surcharge passes part of the levy on).
    plans: dict[str, dict] = field(default_factory=dict)
    source: str = ""

    # ------------------------------------------------------------ loading
    @staticmethod
    def from_dict(d: dict) -> "Spec":
        return Spec(company=d["company"], currency=d.get("currency", "EUR"),
                    markets={k: Market(name=k, **v) for k, v in d["markets"].items()},
                    budget_options=d["budget_options"], orders=d.get("orders", {}), contracts=d.get("contracts", {}),
                    horizon_years=float(d.get("horizon_years", 3)), events=d.get("events", {}),
                    plans=d.get("plans", {}), source=d.get("source", ""))

    def to_dict(self) -> dict:
        return {"company": self.company, "currency": self.currency, "source": self.source,
                "markets": {k: {f: getattr(m, f) for f in ("size_m", "growth_pct", "gross_margin", "share_gain_pp_per_m",
                                                           "team_share")} for k, m in self.markets.items()},
                "budget_options": self.budget_options, "plans": self.plans, "orders": self.orders,
                "contracts": self.contracts, "horizon_years": self.horizon_years, "events": self.events}

    @staticmethod
    def load(path: str) -> "Spec":
        with open(path, encoding="utf-8") as f:
            return Spec.from_dict(json.load(f))

    # ------------------------------------------------------------ scenarios
    def base(self, plan: str) -> Scenario:
        """A plan as drafted, before anyone reacts. `plan` is a plan id, or a bare budget option."""
        pl = self.plans.get(plan, {"budget": plan})
        orders = {k: {"levy_rate": o.get("levy_rate", 0.0), "levy_base": o.get("list_value", 0.0),
                      "passthrough": 0.0, "extra_cost": 0.0} for k, o in self.orders.items()}
        for k, terms in pl.get("order_terms", {}).items():
            orders[k].update(terms)
        return Scenario(option=plan, budget_m=dict(self.budget_options[pl["budget"]]),
                        factors={m: dict(FACTORS) for m in self.markets},
                        orders=orders, one_off_costs=dict(pl.get("one_off_costs", {})))


# ---------------------------------------------------------------- the value function
def order_margin(spec: Spec, sc: Scenario) -> float:
    total = 0.0
    for k, o in spec.orders.items():
        if k in sc.cancelled:
            continue
        x = sc.orders.get(k, {})
        total += (o["net_revenue"] + x.get("passthrough", 0.0) * o.get("list_value", 0.0) - o["cost"]
                  - x.get("extra_cost", 0.0) - x.get("levy_rate", 0.0) * x.get("levy_base", 0.0))
    return total


def lost_contract_margin(spec: Spec, sc: Scenario) -> float:
    return sum(spec.contracts[c]["value_per_year"] * spec.contracts[c]["margin"] * spec.horizon_years
               for c in sc.lost_contracts if c in spec.contracts)


def growth_margin(spec: Spec, sc: Scenario) -> dict:
    """Margin the growth bets earn next year, per market."""
    budget = sum(max(0.0, v) for v in sc.budget_m.values())
    scale = max(0.0, (budget - sc.budget_drain_m) / budget) if budget else 0.0
    out = {}
    for name, m in spec.markets.items():
        f = {**FACTORS, **sc.factors.get(name, {})}
        spend = max(0.0, sc.budget_m.get(name, 0.0)) * scale
        effective = spend * (m.team_share * f["hire_fill"] + (1 - m.team_share)) * f["effort"]
        pp = (effective * m.share_gain_pp_per_m * f["gain_multiplier"] * f["rival"] * (1 - f["block"])
              * f["relationship"])
        revenue = pp / 100 * m.size_m * (1 + m.growth_pct / 100) * 1e6
        out[name] = {"spend_m": spend, "share_gain_pp": pp, "revenue": revenue,
                     "margin": revenue * sc.margin_override.get(name, m.gross_margin)}
    return out


def value(spec: Spec, sc: Scenario) -> float:
    g = growth_margin(spec, sc)
    return (order_margin(spec, sc) - sum(sc.one_off_costs.values()) - lost_contract_margin(spec, sc)
            + sum(x["margin"] for x in g.values()))


# ---------------------------------------------------------------- events: reactions and surprises as parameter changes
def applies(spec: Spec, ev: dict, sc: Scenario) -> bool:
    """An event only happens if the plan provokes it: e.g. a market rival only reacts if the plan spends there."""
    cond = ev.get("applies_to", {})
    if "plans" in cond and sc.option not in cond["plans"]:
        return False
    if "budgets" in cond and spec.plans.get(sc.option, {"budget": sc.option})["budget"] not in cond["budgets"]:
        return False
    if "order" in cond and cond["order"] in sc.cancelled:
        return False
    if "spends_in" in cond and sc.budget_m.get(cond["spends_in"], 0.0) <= 0:
        return False
    return True


def prob(spec: Spec, ev: dict, plan: str) -> float:
    """How likely the event is under this plan: a plan-specific value, else a budget-specific one, else the default."""
    budget = spec.plans.get(plan, {"budget": plan})["budget"]
    return ev.get("p_by_plan", {}).get(plan, ev.get("p_by_budget", {}).get(budget, ev.get("p", 0.0)))


def apply(spec: Spec, ev: dict, sc: Scenario) -> None:
    for e in ev.get("effects", []):
        kind = e["type"]
        if kind == "factor":        # {"type": "factor", "market": "SEA", "factor": "effort", "value": 0.33}
            cur = sc.factors.setdefault(e["market"], dict(FACTORS))
            v = e.get("value_by_budget", {}).get(spec.plans.get(sc.option, {"budget": sc.option})["budget"], e.get("value"))
            # a reaction can only make things worse than they already are (two cuts don't undo each other)
            cur[e["factor"]] = max(cur[e["factor"]], v) if e["factor"] == "block" else min(cur[e["factor"]], v)
        elif kind == "factor_add":  # {"type": "factor_add", "market": "SEA", "factor": "hire_fill", "delta": -0.2}
            cur = sc.factors.setdefault(e["market"], dict(FACTORS))
            cur[e["factor"]] = max(0.0, cur[e["factor"]] + e["delta"])
        elif kind == "cancel_order":
            sc.cancelled.add(e["order"])
        elif kind == "lose_contract":
            sc.lost_contracts.add(e["contract"])
        elif kind == "levy":       # {"type": "levy", "rate": 0.05}: the cost shock changes on every open order
            for o in sc.orders.values():
                o["levy_rate"] = e["rate"]
        elif kind == "cost":       # {"type": "cost", "name": "overtime", "amount": 70000}
            sc.one_off_costs[e["name"]] = sc.one_off_costs.get(e["name"], 0.0) + e["amount"]
        elif kind == "margin":     # {"type": "margin", "market": "US", "value": 0.31}
            sc.margin_override[e["market"]] = e["value"]
        else:
            raise ValueError(f"unknown effect type {kind!r}")


def value_with(spec: Spec, option: str, event_ids: tuple[str, ...]) -> float:
    sc = spec.base(option)
    for eid in event_ids:
        ev = spec.events[eid]
        if applies(spec, ev, sc):
            apply(spec, ev, sc)
    return value(spec, sc)


# ---------------------------------------------------------------- distance to failure, on any config
def distance_to_failure(spec: Spec, option: str, loss: float = 0.25, max_k: int = 3, samples: int = 2000,
                        seed: int = 7) -> dict:
    """The fewest events that cut the plan's value by `loss` (robustness, not probability), the smallest breaking
    sets, and the share of sampled worlds broken under the configured probabilities."""
    v0 = value(spec, spec.base(option))
    floor = v0 - loss * abs(v0)
    base = spec.base(option)
    live = [k for k, ev in spec.events.items() if applies(spec, ev, base)]
    breaking: list[tuple[str, ...]] = []
    for k in range(1, max_k + 1):
        for combo in itertools.combinations(live, k):
            if any(set(b) <= set(combo) for b in breaking):
                continue
            if value_with(spec, option, combo) < floor:
                breaking.append(combo)
        if breaking and k >= min(len(b) for b in breaking) + 1:
            break
    rng = random.Random(seed)
    p = {e: prob(spec, spec.events[e], option) for e in live}
    hits = sum(1 for _ in range(samples)
               if value_with(spec, option, tuple(e for e in live if rng.random() < p[e])) < floor)
    dist = min((len(b) for b in breaking), default=None)
    top = sorted(breaking, key=lambda b: (len(b), value_with(spec, option, b)))[:3]
    return {"option": option, "value": v0, "floor": floor, "distance_to_failure": dist,
            "top_sets": [{"events": list(b), "labels": [spec.events[e]["label"] for e in b],
                          "drop": v0 - value_with(spec, option, b)} for b in top],
            "share_of_sampled_worlds_broken": hits / samples}


def required_effectiveness_ratio(spec: Spec, a: str, b: str) -> float:
    """How many times more share per 1M market `a` must win than market `b` for a budget in `a` to earn as much
    margin as the same budget in `b` (the 'what would have to be true' test, before any reaction)."""
    ma, mb = spec.markets[a], spec.markets[b]
    pa = ma.size_m * (1 + ma.growth_pct / 100) * ma.gross_margin
    pb = mb.size_m * (1 + mb.growth_pct / 100) * mb.gross_margin
    return pb / pa


def scenario_copy(sc: Scenario) -> Scenario:
    return copy.deepcopy(sc)
