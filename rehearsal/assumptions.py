"""Every assumption the model makes, in one visible, editable place.

Anything not read from the data lives here with a label saying where it comes
from. Override from the CLI with --set key=value (the UI will expose the same keys).
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class A:
    value: float
    unit: str
    note: str
    source: str  # "data", "derived", "measured" (hundreds of live worlds), "pilot" (a few live runs), "assumption", "scenario"


DEFAULTS: dict[str, A] = {
    # --- tariff response
    "surcharge_full": A(0.10, "share of list", "Surcharge that passes the full 10-point duty rise on", "derived"),
    "surcharge_share": A(0.05, "share of list", "50/50 split of the extra duty", "derived"),
    "surcharge_commission": A(0.0, "share", "Share of the surcharge Harbor Ridge takes as commission", "assumption"),
    "progress_final_assembly": A(0.90, "share done", "Orders 'in final assembly' are this far along", "assumption"),
    "progress_in_assembly": A(0.50, "share done", "Orders 'in assembly' are this far along", "assumption"),
    "overtime_cost_per_hour": A(60.0, "€/h", "Brno overtime cost per hour", "assumption"),
    "christmas_capacity_factor": A(0.576, "share", "Brno capacity during 21 Dec-3 Jan vs a normal week, measured from Christmas 2024 and 2025 (world.holiday_factor_from_data)", "data"),
    "fitter_loss_hours": A(40.0, "h/week", "Capacity lost if a third fitter leaves", "scenario"),
    "tariff_deal_duty": A(0.05, "rate", "Duty on process equipment after a tariff deal", "scenario"),
    # --- horizon (fixes one-off vs annual mixing)
    "horizon_years": A(3.0, "years", "Years of service revenue counted when a service contract is lost", "assumption"),
    # --- US final assembly (the case's third tariff option); order-level approach from Abdo's us_assembly.py
    "us_assembly_ramp_weeks": A(10.0, "weeks", "Weeks from 23 Nov until a US final-assembly cell (partner or 3PL site) can assemble separators", "assumption"),
    "us_assembly_buffer_weeks": A(3.0, "weeks", "An order moves to the US only if it ships at least this long after the cell opens", "assumption"),
    "us_value_add_share": A(0.30, "share", "Share of an order's customs value added in the US, so duty is charged on the rest. Depends on customs classification: get a ruling", "assumption"),
    "us_hour_premium_eur": A(45.0, "€/h", "Extra cost per assembly hour in the US vs Brno (fully loaded, ~85 vs ~40 €/h)", "assumption"),
    "us_hours_factor": A(1.2, "x hours", "Learning curve: the first US-assembled orders take 20% more hours than planned in Brno", "assumption"),
    "kit_logistics_share": A(0.02, "share of COGS", "Extra kitting, packing and logistics for US assembly", "assumption"),
    "us_assembly_setup_eur": A(350_000.0, "€", "One-off: cell fit-out, tooling, training, quality sign-off", "assumption"),
    "us_service_margin": A(0.453, "share", "US lifecycle service gross margin, Dec 2025-Nov 2026", "data"),
    # --- spearhead
    "spearhead_budget_m": A(6.0, "€M", "2027 spearhead budget", "data"),
    "share_gain_pp_per_m_sea": A(0.15, "pp of market per €1M", "Share Vireon gains in SEA per €1M at full sales effort", "assumption"),
    "share_gain_pp_per_m_us": A(0.06, "pp of market per €1M", "Same for the US while the 12% surcharge applies", "assumption"),
    "us_gain_multiplier_no_tariff": A(2.0, "x", "US share gain multiplier once tariffs end (price at par)", "assumption"),
    "sea_gross_margin": A(0.33, "share", "SEA dosing-pump gross margin, Dec 2025-Nov 2026", "data"),
    "us_gross_margin_tariff": A(0.228, "share", "US dosing-pump gross margin with tariffs, Dec 2025-Nov 2026", "data"),
    "us_gross_margin_no_tariff": A(0.33, "share", "US margin if tariffs end (assume SEA-like)", "assumption"),
    "us_volume_rebound_pct": A(15.0, "%", "US volume growth if tariffs end (drives Harbor Ridge rebate)", "scenario"),
    "new_hire_fill_rate_default": A(1.0, "share", "Share of planned SEA hires filled if nobody pushes back", "assumption"),
    "sea_team_share_of_budget": A(2.5 / 6.0, "share", "Share of the SEA budget that is sales-team expansion (needs hires)", "data"),
    # --- coupling and actor-effect mapping (how a reaction moves the numbers)
    "us_relationship_loss_per_lost_account": A(0.05, "share of US gain", "US spearhead gain lost per US account cancelled or service lost", "assumption"),
    "harbor_resist_penalty": A(0.20, "share of US gain", "US spearhead gain lost if Harbor Ridge resists", "assumption"),
    "rival_price_cut_factor": A(0.75, "x gain", "Share gain kept in a market where the rival cuts price", "assumption"),
    "rival_service_push_factor": A(0.85, "x gain", "Share gain kept where the rival pushes service/lead time", "assumption"),
    "us_reserve_m": A(1.0, "€M", "Reserve held back for the US in the 'SEA + US option' response", "assumption"),
    "poached_hire_loss": A(0.2, "share of hires", "SEA hiring lost if the regional rival poaches sellers", "scenario"),
    "local_content_block": A(0.15, "share of SEA growth", "SEA growth lost once an SEA local-content rule is adopted (public water tenders); not in the data. The regulator actor chooses WHETHER to act, code applies this effect (same value as breakplan.py)", "assumption"),
    # --- pilot values from the seeded live runs (Haiku 5.5 actors + LLM CEO, 4 seeds x 2 conditions; only 2 unaligned announcements, so small n)
    "sea_effort_misaligned": A(0.33, "share", "SEA sales effort after the 2027 plan is announced unaligned: mean of live AI sales-director replies (0.35, 0.30, 0.35, 0.30)", "pilot"),
    "hire_fill_misaligned": A(0.38, "share", "SEA hire fill under the drafted plan: mean of live AI SEA-team replies (0.45, 0.30)", "pilot"),
    "p_effort_cut_misaligned": A(0.89, "probability", "Chance the sales director cuts SEA effort if the plan is announced unaligned: 356 of 400 worlds (Qwen, Abdo's 800 Roihu runs; 95% CI 86-92%); Haiku 2 of 2", "measured"),
    "p_hires_fail_misaligned": A(0.93, "probability", "Chance SEA hiring stalls if the plan is announced unaligned: 373 of 400 worlds (Qwen, Abdo's 800 Roihu runs); Haiku 2 of 2", "measured"),
    "us_effort_split_cut": A(0.35, "share", "US sales effort when the budget is split and the sales director under-funds the US half (Qwen median; 189 of 200 split worlds, Abdo's Roihu runs)", "measured"),
    "hire_fill_aligned_stall": A(0.60, "share", "SEA hire fill when hiring stalls even with the pay plan realigned (Qwen median; it stalls in 106 of 355 aligned worlds)", "measured"),
}


class Assumptions:
    def __init__(self, overrides: dict[str, float] | None = None):
        self.values = {k: a.value for k, a in DEFAULTS.items()}
        for k, v in (overrides or {}).items():
            if k not in self.values:
                raise KeyError(f"unknown assumption '{k}'. Known: {', '.join(self.values)}")
            self.values[k] = float(v)

    def __getitem__(self, k: str) -> float:
        return self.values[k]

    def changed(self) -> dict[str, float]:
        return {k: v for k, v in self.values.items() if v != DEFAULTS[k].value}

    def table(self) -> list[dict]:
        return [{"key": k, "value": self.values[k], "default": a.value, "unit": a.unit, "note": a.note,
                 "source": a.source} for k, a in DEFAULTS.items()]

    @staticmethod
    def parse(pairs: list[str]) -> "Assumptions":
        out = {}
        for p in pairs or []:
            k, v = p.split("=", 1)
            out[k.strip()] = float(v)
        return Assumptions(out)
