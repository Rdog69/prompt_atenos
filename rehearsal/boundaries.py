"""What each actor saw: rebuild the exact prompt an actor got in a recorded round, and check who could see what.

The skeptic's question about the headline moment is "did you prompt the sales director to say that?". The engine
decides what each actor sees from the state alone (common_context + the actor's own brief), so a recorded round's
prompts can be rebuilt without storing them: same move, same revealed developments, same round history.

    py -3 rehearsal/boundaries.py            # round 2 of the recorded run: who saw the 2027 pay plan

No LLM calls. Used by the replay page (Abdo) to show "what this actor saw" next to a quote.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from actors import build_actors, common_context, dumps, system_prompt  # noqa: E402
from assumptions import Assumptions  # noqa: E402
from econ import State  # noqa: E402
from engine import SURPRISES, actor_ctx  # noqa: E402
from world import World  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPLAY = os.path.join(HERE, "demo", "replay_sea_targeted.json")
# Phrases that only appear in the 2027 incentive plan's text (engine.SURPRISES["incentive-plan"])
PAY_PLAN_MARKERS = ("60% on US bookings", "no commission for six months", "1.5x commission only for North America")


def load_run(path: str = REPLAY) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)[0]


def state_at(w: World, run: dict, round_no: int) -> State:
    """The state an actor saw at the start of recorded round `round_no` (1-based): the move, the revealed
    developments and the round history as the engine passes them on (not the numbers, which only change details)."""
    rec = run["log"][round_no - 1]
    st = State(spearhead=rec["spearhead"], tariff=rec["tariff"], brno_hours=w.brno_capacity()["latest_actual"],
               round=round_no - 1, date=dt.date.fromisoformat(rec["date"]), revealed=list(rec["revealed"]))
    st.incentives_aligned = rec["spearhead"] == "sea_aligned"
    st.log = [{"summary": r.get("summary", ""), "public_summary": r.get("public_summary", "")} for r in run["log"][:round_no - 1]]
    return st


def actor_prompt(w: World, run: dict, round_no: int, actor_id: str, A: Assumptions | None = None) -> dict:
    """The system prompt and situation an actor got in that round, rebuilt the way engine.ask_phase builds them."""
    A = A or Assumptions()
    st = state_at(w, run, round_no)
    actors = build_actors(w)
    a = actors[actor_id]
    base = dict(common_context(w, st, A, SURPRISES, "inside" if a.side == "inside" else "outside"))
    known = [SURPRISES[x]["text"] for x in st.revealed if a.actor_id in SURPRISES[x].get("known_to", [])]
    if known:
        base["new_developments"] = base["new_developments"] + known
    ctx = actor_ctx(a, w, st, A, base)
    system, situation = system_prompt(a, w, st, A), "SITUATION:\n" + dumps(ctx)
    return {"actor_id": actor_id, "name": a.name, "side": a.side, "system": system, "situation": situation}


def excerpt(text: str, marker: str, width: int = 220) -> str:
    i = text.find(marker)
    if i < 0:
        return ""
    s, e = max(0, i - width // 2), min(len(text), i + len(marker) + width // 2)
    return ("…" if s else "") + text[s:e].strip() + ("…" if e < len(text) else "")


def who_saw_pay_plan(w: World, run: dict, round_no: int = 2) -> list[dict]:
    """For every actor in the round: did its prompt contain the 2027 pay plan, and the passage if so."""
    out = []
    for actor_id in run["log"][round_no - 1]["replies"]:
        if actor_id == "ceo":
            continue
        p = actor_prompt(w, run, round_no, actor_id)
        text = p["system"] + "\n" + p["situation"]
        hit = next((m for m in PAY_PLAN_MARKERS if m in text), None)
        out.append({"actor_id": actor_id, "name": p["name"], "side": p["side"], "saw_pay_plan": bool(hit),
                    "passage": excerpt(text, hit) if hit else ""})
    return out


def _sentence(text: str, start: str) -> str:
    i = text.find(start)
    if i < 0:
        return ""
    j = text.find(". ", i)
    return text[i:(j + 1 if j > 0 else len(text))]


def sales_director_card(w: World, run: dict | None = None, round_no: int = 2) -> dict:
    """Everything for a 'what this actor saw' panel next to the sales director's quote."""
    run = run or load_run()
    rec = run["log"][round_no - 1]
    sd = rec["replies"]["sales_director"]
    reply = sd["reply"]
    seen = who_saw_pay_plan(w, run, round_no)
    g = sd.get("grounding") or {}
    if isinstance(g, str):  # older logs stored the dict as text
        import ast
        g = ast.literal_eval(g)
    return {"round": round_no, "date": rec["date"], "quote": reply.get("reason", ""),
            "sea_effort": reply.get("sea_effort"), "evidence": reply.get("evidence", ""),
            "numbers_cited": g.get("claimed"), "numbers_found_in_prompt": g.get("grounded"),
            "passage_it_saw": SURPRISES["incentive-plan"]["text"] if any(
                s["actor_id"] == "sales_director" and s["saw_pay_plan"] for s in seen) else "",
            # its standing brief, shown so nobody has to take our word that it wasn't told what to do
            "standing_brief_line": _sentence(actor_prompt(w, run, round_no, "sales_director")["system"], "Your pay follows"),
            "saw_plan_in_round_1": any(s["saw_pay_plan"] for s in who_saw_pay_plan(w, run, 1)
                                       if s["actor_id"] == "sales_director"),
            "inside_saw_plan": [s["name"] for s in seen if s["saw_pay_plan"]],
            "outside_never_saw": [s["name"] for s in seen if s["side"] != "inside" and not s["saw_pay_plan"]],
            "outside_saw_plan": [s["name"] for s in seen if s["side"] != "inside" and s["saw_pay_plan"]]}


if __name__ == "__main__":
    c = sales_director_card(World.load())
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Round {c['round']} ({c['date']}). The sales director said: \"{c['quote'][:200]}…\"")
    print(f"It cited {c['numbers_cited']} numbers; {c['numbers_found_in_prompt']} were in its prompt.")
    print(f"What it saw: {c['passage_it_saw']}")
    print(f"Its standing brief: {c['standing_brief_line']}")
    print(f"Saw the plan in round 1: {c['saw_plan_in_round_1']}")
    print(f"Inside actors who saw the plan: {', '.join(c['inside_saw_plan'])}")
    print(f"Outside actors who never saw it ({len(c['outside_never_saw'])}): {', '.join(c['outside_never_saw'])}")
    print(f"Outside actors who saw it: {c['outside_saw_plan'] or 'none'}")
