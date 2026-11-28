"""Actors for the Vireon tariff rehearsal.

Each actor gets a brief grounded in the data (with file citations), sees only
information revealed so far, and must answer with structured JSON. Code then
validates and applies the answer. Every actor also has an offline policy so
the loop runs without an API key.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Callable

from world import World, eur

COMMON_RULES = """You are one actor in a strategy rehearsal for Vireon, a fictional Finnish maker of pumps and separators.
Rules:
- Act in your OWN interest as described. You are not here to help Vireon.
- Use only facts given to you. If you assume something, say so in "assumptions".
- Cite the data behind your choice in "evidence" (file names / figures given to you).
- Reply with ONE JSON object matching the schema. No prose outside JSON."""


@dataclass
class Actor:
    actor_id: str
    name: str
    side: str  # outside | inside
    brief: Callable[[World], str]
    schema: str
    offline: Callable[[dict], dict]


# ---------------------------------------------------------------- customers
def _customers_brief(w: World) -> str:
    lines = []
    for o in w.orders:
        lines.append(f"- {o.customer_id} {o.customer} ({o.segment}): order {o.order_id} {eur(o.list_value)} list, "
                     f"ships {o.ship_date}, status '{o.status}', asked for price protection: {'yes' if o.protection else 'no'}, "
                     f"US service contract {eur(o.service_contract_value)}/yr" if o.service_contract_value else
                     f"- {o.customer_id} {o.customer} ({o.segment}): order {o.order_id} {eur(o.list_value)} list, "
                     f"ships {o.ship_date}, status '{o.status}', asked for price protection: {'yes' if o.protection else 'no'}, no service contract")
    return ("You play the 11 US customers with open Vireon separator orders (us_separator_orders_open.csv). "
            "Each decides independently. Water utilities have fixed budgets and procurement rules; food processors care "
            "about uptime and delivery dates. Switching is harder once an order is in assembly. "
            "A local rival, Tallgrass Pump Works, offers 8-week lead times since May 2026 (events_log.csv).\n" + "\n".join(lines))


CUSTOMERS_SCHEMA = """{"reactions": [{"customer_id": "C0045", "action": "accept|share|delay|cancel",
  "share_of_surcharge_paid": 0.0-1.0 (only for share), "delay_weeks": int (only for delay),
  "drop_service_contract": bool, "reason": "...", "evidence": "..."}], "assumptions": "..."}"""


def _customers_offline(ctx: dict) -> dict:
    out = []
    targets = set(ctx.get("rival_targets", []))
    for o in ctx["orders"]:
        s = ctx["surcharges"][o["customer_id"]]
        if s == 0:
            a = {"action": "accept", "reason": "no surcharge"}
        elif o["protection"] and o["status"] == "scheduled" and o["customer_id"] in targets:
            a = {"action": "cancel", "drop_service_contract": True, "reason": "asked for protection, rival offered 8 weeks"}
        elif o["protection"]:
            a = {"action": "share", "share_of_surcharge_paid": 0.5, "reason": "asked for protection; order already in assembly"}
        elif o["customer_id"] in targets:
            a = {"action": "delay", "delay_weeks": 4, "reason": "comparing with rival quote"}
        else:
            a = {"action": "accept", "reason": "surcharge within budget tolerance"}
        out.append({"customer_id": o["customer_id"], **a, "evidence": "offline policy"})
    return {"reactions": out, "assumptions": "offline rule-based policy"}


# ---------------------------------------------------------------- Harbor Ridge
def _harbor_brief(w: World) -> str:
    return ("You play Harbor Ridge, Vireon's US distributor. You earn a 23% commission on list value "
            "(company_profile.csv) and a 3% rebate on year-on-year US volume growth, paid quarterly "
            "(harbor_ridge_monthly.csv); US volume has fallen since the tariffs, so the rebate has mostly been zero. "
            "A tariff surcharge does not earn you commission, but it risks your customer relationships and volume. "
            "Four of the eleven open separator customers asked YOU for price protection (events_log.csv, 2026-10-22). "
            "You may support Vireon's move, resist it, or make it conditional on something you want, "
            "for example earlier delivery for your key accounts, Vireon sharing the cost, or marketing support.")


HARBOR_SCHEMA = """{"stance": "support|conditional|resist",
 "demand": {"type": "none|expedite|cost_share|other", "customer_ids": ["C0045"], "weeks_earlier": int,
            "vireon_share_of_concession": 0.0-1.0, "text": "..."},
 "message_to_vireon": "...", "reason": "...", "evidence": "...", "assumptions": "..."}"""


def _harbor_offline(ctx: dict) -> dict:
    prot = [o["customer_id"] for o in ctx["orders"] if o["protection"] and o["status"] == "scheduled"]
    if ctx["move"] in ("surcharge", "targeted", "share"):
        return {"stance": "conditional",
                "demand": {"type": "expedite", "customer_ids": prot + [o["customer_id"] for o in ctx["orders"]
                                                                       if o["status"] == "scheduled"][:2],
                           "weeks_earlier": 3, "text": "Ship my key accounts 3 weeks earlier and I'll sell the surcharge."},
                "message_to_vireon": "I can carry the surcharge if delivery beats Tallgrass.",
                "reason": "protect volume and rebate", "evidence": "offline policy", "assumptions": ""}
    return {"stance": "support", "demand": {"type": "none"}, "message_to_vireon": "Holding prices protects volume.",
            "reason": "volume", "evidence": "offline policy", "assumptions": ""}


# ---------------------------------------------------------------- Tallgrass
def _rival_brief(w: World) -> str:
    return ("You play Tallgrass Pump Works, a US manufacturer competing with Vireon. You opened a second US plant in "
            "May 2026 and offer 8-week lead times (events_log.csv). You pay no EU import tariff. Local US makers raised "
            "list prices about 1.5% (Jul 2025) and 2% (Mar 2026). You hear through the market which Vireon customers are "
            "unhappy. Choose where to attack, or hold.")


RIVAL_SCHEMA = """{"action": "hold|target_customers|price_cut|lead_time_push", "customer_ids": ["C0045"],
 "offer": "...", "reason": "...", "evidence": "...", "assumptions": "..."}"""


def _rival_offline(ctx: dict) -> dict:
    if ctx["move"] == "hold":
        return {"action": "hold", "customer_ids": [], "offer": "", "reason": "Vireon absorbed the tariff",
                "evidence": "offline policy", "assumptions": ""}
    unhappy = [r["customer_id"] for r in ctx.get("last_reactions", []) if r["action"] in ("share", "delay", "cancel")]
    unhappy = unhappy or [o["customer_id"] for o in ctx["orders"] if o["protection"]]
    return {"action": "target_customers", "customer_ids": unhappy, "offer": "8-week delivery at list, no tariff",
            "reason": "customers resisting the surcharge", "evidence": "offline policy", "assumptions": ""}


# ---------------------------------------------------------------- Brno (operations, inside)
def _brno_brief(w: World) -> str:
    cap = w.brno_capacity()
    return (f"You play Aino Niemi, COO, speaking for the Brno plant. Brno assembles all US separator orders. "
            f"Latest actual: {cap['latest_actual']:.0f} assembly hours a week for US orders (week {cap['latest_actual_week']}), "
            f"plan {cap['current_plan']:.0f}, after two fitters left in November (brno_assembly_hours_weekly.csv). "
            f"The decision 'Assemble US separator orders in Brno' has a tripwire at 400 hours a week (decisions.csv). "
            f"You can offer overtime, but every overtime hour tires a smaller team and Europe orders also need Brno. "
            f"Say what capacity you can commit and whether requested delivery promises are realistic.")


BRNO_SCHEMA = """{"hours_per_week": int (US orders, sustained until March), "overtime_hours_per_week": int,
 "overtime_cost_per_hour_eur": number, "position": "...", "reason": "...", "evidence": "...", "assumptions": "..."}"""


def _brno_offline(ctx: dict) -> dict:
    asked = ctx.get("expedite_requested", False)
    return {"hours_per_week": 368, "overtime_hours_per_week": 30 if asked else 0, "overtime_cost_per_hour_eur": 60,
            "position": "We can add some overtime, not more fitters before March.",
            "reason": "two fitters left", "evidence": "brno_assembly_hours_weekly.csv", "assumptions": "€60/h overtime"}


# ---------------------------------------------------------------- Sales director (inside)
def _sales_brief(w: World) -> str:
    return ("You play Vireon's sales director. You wrote the November proposal to make Southeast Asia the 2027 "
            "spearhead market with the €6M budget (spearhead_budget.csv). Your current bonus terms are whatever has been "
            "revealed to you in this rehearsal; if a new incentive plan is revealed, it applies to you from 2027. "
            "React to the tariff move and to what customers and Harbor Ridge did. Say what you will push for.")


SALES_SCHEMA = """{"pushes_for": "US|SEA|neutral", "recommendation": "...", "reason": "...", "evidence": "...", "assumptions": "..."}"""


def _sales_offline(ctx: dict) -> dict:
    if "incentive-plan" in ctx.get("revealed", []):
        return {"pushes_for": "US", "recommendation": "Keep US customers whole; reconsider the spearhead.",
                "reason": "2027 bonus is 60% US bookings growth", "evidence": "incentive_plan_2027.csv", "assumptions": ""}
    return {"pushes_for": "SEA", "recommendation": "Protect margin in the US; keep the €6M for Southeast Asia.",
            "reason": "tariff makes US uncompetitive", "evidence": "spearhead proposal", "assumptions": ""}


ACTORS: dict[str, Actor] = {
    "customers": Actor("customers", "US customers (11 open orders)", "outside", _customers_brief, CUSTOMERS_SCHEMA, _customers_offline),
    "harbor_ridge": Actor("harbor_ridge", "Harbor Ridge (US distributor)", "outside", _harbor_brief, HARBOR_SCHEMA, _harbor_offline),
    "tallgrass": Actor("tallgrass", "Tallgrass Pump Works (US rival)", "outside", _rival_brief, RIVAL_SCHEMA, _rival_offline),
    "brno": Actor("brno", "Brno plant / COO", "inside", _brno_brief, BRNO_SCHEMA, _brno_offline),
    "sales_director": Actor("sales_director", "Sales director", "inside", _sales_brief, SALES_SCHEMA, _sales_offline),
}


def actor_prompt(actor: Actor, w: World, situation: str) -> tuple[str, str]:
    system = COMMON_RULES + "\n\nYOUR ROLE:\n" + actor.brief(w) + "\n\nJSON SCHEMA:\n" + actor.schema
    return system, situation


def dumps(x) -> str:
    return json.dumps(x, indent=1, default=str, ensure_ascii=False)
