# The case's third option: bring US final assembly forward

Scope: the 11 open US separator orders only. Expected margin after customer reactions (measured in 800 live rehearsals).
The surcharge moves look best *here*, but the full engine shows them breaking the plan more often:
Harbor Ridge resists in 43-88% of surcharge worlds, which costs the US relationship (not counted here).
US assembly keeps list prices, so its fair comparison is **hold**.

US assembly cell opens ~2027-02-01; 4 of 11 orders ship late enough to move. P(tariffs end) = 27%.

| Move | Tariffs stay | Tariff deal | **Expected** | Late orders at 368 h/wk | …if a 3rd fitter leaves |
|---|---|---|---|---|---|
| surcharge | €1.08M | €1.17M | **€1.11M** | 1 (worst +2d) | 3 (worst +17d) |
| targeted | €1.07M | €1.16M | **€1.10M** | 1 (worst +2d) | 3 (worst +17d) |
| hold | €790k | €1.13M | **€882k** | 1 (worst +2d) | 3 (worst +17d) |
| share | €800k | €1.05M | **€867k** | 1 (worst +2d) | 3 (worst +17d) |
| **us_assembly** (new) | €369k | €635k | **€441k** | 0 (worst +0d) | 0 (worst +0d) |

**Unit economics per moved order (tariffs stay):** duty saved €28k vs extra US cost €46k.

**What would have to be true** for US final assembly to pay:
- US value added ≥ **49%** of customs value (assumed 30%), or a US labour premium ≤ **€25/h** (assumed €45/h);
- tariffs stay (if they end, the duty saved per order falls by two thirds: 15% → 5%);
- and enough future US volume to recover the one-off setup (€350k): the 4 movable open orders alone do not (vs hold: -€91k of room for setup cost).

**What it buys that the euros above don't show:** Brno capacity. Moving 4 orders leaves **0 late orders even if a third fitter leaves** (vs 3, worst +17 days), and a US footprint ahead of any US local-content rule. That makes it a *contingency*, not the base plan: pre-agree it as the response if Brno falls below ~340 h/week or a US local-content rule appears.

Assumptions (all labelled, change with --set):
- `ramp_weeks` = 10 (assumption): Weeks from the decision (23 Nov) until a US final-assembly cell (partner or 3PL site) can assemble separators; ~early Feb 2027
- `buffer_weeks` = 3 (assumption): An order can move to the US only if it ships at least this long after the cell opens
- `us_value_add_share` = 0.3 (assumption): Share of an order's customs value added by US final assembly, so duty is charged on (1 - share) of list value. Depends on customs classification of the kit: get a ruling
- `us_hour_premium_eur` = 45 (assumption): Extra cost per assembly hour in the US vs Brno (fully loaded, ~85 vs ~40 EUR/h)
- `us_hours_factor` = 1.2 (assumption): Learning curve: the first US-assembled orders take 20% more hours than planned in Brno
- `kit_logistics_share` = 0.02 (assumption): Extra kitting, packing and logistics, as a share of cost of goods
- `setup_cost_eur` = 350000 (assumption): One-off: site fit-out, tooling, training, quality sign-off
- `p_tariffs_end` = 0.27 (data: us_tariffs_end_probability_daily.csv): Market odds that US tariffs on EU goods end within 12 months (2026-11-23)
