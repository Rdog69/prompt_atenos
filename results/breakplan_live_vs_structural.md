# Break the plan: distance to failure

A plan **breaks** when it loses at least 25% of its expected value. **Distance to failure** is the smallest number of events (actor reactions or surprises, each only if the plan provokes it) that breaks it. This measures robustness, not probability. 'Sampled worlds broken' uses the labelled priors below and is only as good as they are.

Caveats: (1) value = margin on the 11 open US orders (one-off) - service margin lost over the horizon + 2027 spearhead margin (one year), so the break floor mixes one-off and annual money; (2) sampled worlds treat events as independent, so contagion between customers is ignored here (the live engine models it); (3) each event's probability is labelled below: 'measured' = counted in live LLM rehearsals (with n), 'pilot' = 2 live runs, otherwise a labelled guess.

**Read the percentages with care.** The fast search has no mid-course company response, so its 'sampled worlds broken' is a structural indicator, not a measurement. When live rehearsals are loaded (--live), the live-engine column is the number to use; the fast search shows *which* combinations break a plan and *which* response counters them.

| Plan | Expected value | Distance to failure | Minimal breaking sets | Sampled worlds broken (structural) | Broken in live rehearsals |
|---|---|---|---|---|---|
| `sea_aligned:hold` | €2.36M | 3 | 1 | 2% | **18%** (n=50) |
| `sea_aligned:targeted` | €2.76M | 3 | 23 | 18% | **74%** (n=50) |
| `sea_aligned:surcharge` | €2.98M | 3 | 31 | 47% | **94%** (n=50) |
| `sea_aligned:share` | €2.67M | 3 | 85 | 49% | **64%** (n=50) |
| `split:targeted` | €2.74M | 2 | 94 | 97% | **74%** (n=50) |
| `split:share` | €2.66M | 2 | 260 | 98% | **74%** (n=50) |
| `split:surcharge` | €2.97M | 2 | 239 | 98% | **92%** (n=50) |
| `us:hold` | €2.33M | 1 | 3 | 7% | **6%** (n=50) |
| `us:targeted` | €2.73M | 1 | 200 | 24% | **30%** (n=50) |
| `us:surcharge` | €2.95M | 1 | 495 | 50% | **68%** (n=50) |
| `us:share` | €2.64M | 1 | 3 | 54% | **30%** (n=50) |
| `split:hold` | €2.35M | 1 | 4 | 77% | **54%** (n=50) |
| `sea:hold` | €2.36M | 1 | 3 | 95% | **32%** (n=50) |
| `sea:targeted` | €2.76M | 1 | 71 | 97% | **78%** (n=50) |
| `sea:surcharge` | €2.98M | 1 | 127 | 98% | **94%** (n=50) |
| `sea:share` | €2.67M | 1 | 4 | 98% | **68%** (n=50) |

## `sea:hold`
*Put the full €6M 2027 spearhead budget into Southeast Asia (the sales director's proposal).* + *Hold US list prices and absorb the 15% duty in the margin.*

Expected value €2.36M; breaks below €1.77M. Distance to failure: **1**.

**1. ** Sales director quietly prioritises US bookings (cuts SEA effort)  
→ value €1.16M (−€1.20M), plausibility 0.890
  
Pre-commit: **Hold €1M of the budget as a US option, released only if tariffs end**. Prevents €200k of the loss (softens it but the plan still breaks); costs €250k if nothing happens.
  
Watch first: `sales:sea_effort_cut`

**2. ** SEA rival expands service from its Ho Chi Minh City centre **+** SEA hiring stalls (no commission for the first 6 months)  
→ value €1.76M (−€598k), plausibility 0.594
  
Pre-commit: **Realign the 2027 incentive plan with the spearhead market (before it is signed in December)**. Prevents €160k of the loss (keeps the plan intact); no modelled cost if nothing happens.
  
Watch first: `sea_team:hires_fail`

**3. ** SEA regional rival starts a price war **+** SEA hiring stalls (no commission for the first 6 months)  
→ value €1.66M (−€704k), plausibility 0.420
  
Pre-commit: **Realign the 2027 incentive plan with the spearhead market (before it is signed in December)**. Prevents €141k of the loss (keeps the plan intact); no modelled cost if nothing happens.
  
Watch first: `sea_team:hires_fail`

**No-regret move:** Realign the 2027 incentive plan with the spearhead market (before it is signed in December) (protects against the sets above at no modelled cost; real costs such as renegotiating pay are not in the model).

**Note:** this move is beaten even if nothing goes wrong by: Switch the tariff response to 'targeted' (honour the 4 protection requests) (+€395k).

<details><summary>Event probabilities used for this plan</summary>

| Event | p | Source |
|---|---|---|
| `sea_team:hires_fail` | 93% | measured: 373/400 worlds |
| `sales:sea_effort_cut` | 89% | measured: 356/400 worlds |
| `harbor:resist` | 77% | measured: 309/400 worlds |
| `tallgrass:service_push` | 70% | measured: 139/200 worlds |
| `sea_rival:service_push` | 64% | measured: 382/600 worlds |
| `sea_rival:price_cut` | 45% | measured: 270/600 worlds |
| `shock:fitter-3` | 30% | assumption (engine shock library) |
| `shock:tariff-deal` | 27% | data: prediction market 27% on 2026-11-23 (us_tariffs_end_probability_daily.csv) |
| `shock:sea-hire-poached` | 25% | assumption (engine shock library) |
| `shock:harbor-rival-line` | 20% | assumption (engine shock library) |
| `tallgrass:price_cut` | 15% | measured: 30/200 worlds |

Severities: `sales:sea_effort_cut` → 0.20, `sea_team:hires_fail` → 0.30, `sea_regulator:local_content` → 0.15, `sales:us_effort_cut` → 0.35

</details>

## `sea:surcharge`
*Put the full €6M 2027 spearhead budget into Southeast Asia (the sales director's proposal).* + *Add a tariff surcharge of 10% of list to all 11 open US separator orders.*

Expected value €2.98M; breaks below €2.24M. Distance to failure: **1**.

**1. ** Sales director quietly prioritises US bookings (cuts SEA effort)  
→ value €1.78M (−€1.20M), plausibility 0.890
  
Pre-commit: **Hold €1M of the budget as a US option, released only if tariffs end**. Prevents €200k of the loss (softens it but the plan still breaks); costs €250k if nothing happens.
  
Watch first: `sales:sea_effort_cut`

**2. ** Juniper Reach Poultry Processing lets its service contract lapse (€168k/yr) **+** SEA rival expands service from its Ho Chi Minh City centre **+** SEA hiring stalls (no commission for the first 6 months)  
→ value €2.16M (−€826k), plausibility 0.159
  
Pre-commit: **Realign the 2027 incentive plan with the spearhead market (before it is signed in December)**. Prevents €160k of the loss (keeps the plan intact); no modelled cost if nothing happens.
  
Watch first: `sea_team:hires_fail`

**3. ** Rushholt Produce Packers lets its service contract lapse (€183k/yr) **+** SEA rival expands service from its Ho Chi Minh City centre **+** SEA hiring stalls (no commission for the first 6 months)  
→ value €2.14M (−€846k), plausibility 0.159
  
Pre-commit: **Realign the 2027 incentive plan with the spearhead market (before it is signed in December)**. Prevents €160k of the loss (keeps the plan intact); no modelled cost if nothing happens.
  
Watch first: `sea_team:hires_fail`

**No-regret move:** Realign the 2027 incentive plan with the spearhead market (before it is signed in December) (protects against the sets above at no modelled cost; real costs such as renegotiating pay are not in the model).

<details><summary>Event probabilities used for this plan</summary>

| Event | p | Source |
|---|---|---|
| `tallgrass:service_push` | 98% | measured: 587/600 worlds |
| `sea_team:hires_fail` | 93% | measured: 373/400 worlds |
| `sales:sea_effort_cut` | 89% | measured: 356/400 worlds |
| `harbor:resist` | 77% | measured: 309/400 worlds |
| `sea_rival:service_push` | 64% | measured: 382/600 worlds |
| `sea_rival:price_cut` | 45% | measured: 270/600 worlds |
| `shock:fitter-3` | 30% | assumption (engine shock library) |
| `shock:tariff-deal` | 27% | data: prediction market 27% on 2026-11-23 (us_tariffs_end_probability_daily.csv) |
| `service:C0045` | 27% | measured: 428/1600 worlds |
| `service:C0006` | 27% | measured: 428/1600 worlds |
| `service:C0059` | 27% | measured: 428/1600 worlds |
| `service:C0017` | 27% | measured: 428/1600 worlds |
| `tallgrass:price_cut` | 27% | measured: 160/600 worlds |
| `shock:sea-hire-poached` | 25% | assumption (engine shock library) |
| `shock:harbor-rival-line` | 20% | assumption (engine shock library) |
| `cancel:C0045` | 11% | measured: 170/1600 worlds |
| `cancel:C0006` | 11% | measured: 170/1600 worlds |
| `cancel:C0059` | 11% | measured: 170/1600 worlds |
| `cancel:C0017` | 11% | measured: 170/1600 worlds |
| `service:C0058` | 10% | measured: 432/4200 worlds |
| `service:C0054` | 10% | measured: 432/4200 worlds |
| `service:C0014` | 10% | measured: 432/4200 worlds |
| `cancel:C0058` | 9% | measured: 377/4200 worlds |
| `cancel:C0054` | 9% | measured: 377/4200 worlds |
| `cancel:C0014` | 9% | measured: 377/4200 worlds |
| `cancel:C0099` | 9% | measured: 377/4200 worlds |
| `cancel:C0102` | 9% | measured: 377/4200 worlds |
| `cancel:C0082` | 9% | measured: 377/4200 worlds |
| `cancel:C0083` | 9% | measured: 377/4200 worlds |

Severities: `sales:sea_effort_cut` → 0.20, `sea_team:hires_fail` → 0.30, `sea_regulator:local_content` → 0.15, `sales:us_effort_cut` → 0.35

</details>

## `sea:targeted`
*Put the full €6M 2027 spearhead budget into Southeast Asia (the sales director's proposal).* + *Honour the 4 price-protection requests; surcharge the other 7.*

Expected value €2.76M; breaks below €2.07M. Distance to failure: **1**.

**1. ** Sales director quietly prioritises US bookings (cuts SEA effort)  
→ value €1.56M (−€1.20M), plausibility 0.890
  
Pre-commit: **Hold €1M of the budget as a US option, released only if tariffs end**. Prevents €200k of the loss (softens it but the plan still breaks); costs €250k if nothing happens.
  
Watch first: `sales:sea_effort_cut`

**2. ** SEA regional rival starts a price war **+** SEA hiring stalls (no commission for the first 6 months)  
→ value €2.05M (−€704k), plausibility 0.420
  
Pre-commit: **Realign the 2027 incentive plan with the spearhead market (before it is signed in December)**. Prevents €141k of the loss (keeps the plan intact); no modelled cost if nothing happens.
  
Watch first: `sea_team:hires_fail`

**3. ** SEA rival expands service from its Ho Chi Minh City centre **+** SEA hiring stalls (no commission for the first 6 months) **+** SEA rival poaches two Singapore sellers  
→ value €2.05M (−€704k), plausibility 0.148
  
Pre-commit: **Realign the 2027 incentive plan with the spearhead market (before it is signed in December)**. Prevents €160k of the loss (keeps the plan intact); no modelled cost if nothing happens.
  
Watch first: `sea_team:hires_fail`

**No-regret move:** Realign the 2027 incentive plan with the spearhead market (before it is signed in December) (protects against the sets above at no modelled cost; real costs such as renegotiating pay are not in the model).

<details><summary>Event probabilities used for this plan</summary>

| Event | p | Source |
|---|---|---|
| `tallgrass:service_push` | 98% | measured: 587/600 worlds |
| `sea_team:hires_fail` | 93% | measured: 373/400 worlds |
| `sales:sea_effort_cut` | 89% | measured: 356/400 worlds |
| `harbor:resist` | 77% | measured: 309/400 worlds |
| `sea_rival:service_push` | 64% | measured: 382/600 worlds |
| `sea_rival:price_cut` | 45% | measured: 270/600 worlds |
| `shock:fitter-3` | 30% | assumption (engine shock library) |
| `shock:tariff-deal` | 27% | data: prediction market 27% on 2026-11-23 (us_tariffs_end_probability_daily.csv) |
| `tallgrass:price_cut` | 27% | measured: 160/600 worlds |
| `shock:sea-hire-poached` | 25% | assumption (engine shock library) |
| `shock:harbor-rival-line` | 20% | assumption (engine shock library) |
| `service:C0058` | 10% | measured: 432/4200 worlds |
| `service:C0054` | 10% | measured: 432/4200 worlds |
| `service:C0014` | 10% | measured: 432/4200 worlds |
| `cancel:C0058` | 9% | measured: 377/4200 worlds |
| `cancel:C0054` | 9% | measured: 377/4200 worlds |
| `cancel:C0014` | 9% | measured: 377/4200 worlds |
| `cancel:C0099` | 9% | measured: 377/4200 worlds |
| `cancel:C0102` | 9% | measured: 377/4200 worlds |
| `cancel:C0082` | 9% | measured: 377/4200 worlds |
| `cancel:C0083` | 9% | measured: 377/4200 worlds |

Severities: `sales:sea_effort_cut` → 0.20, `sea_team:hires_fail` → 0.30, `sea_regulator:local_content` → 0.15, `sales:us_effort_cut` → 0.35

</details>

## `sea:share`
*Put the full €6M 2027 spearhead budget into Southeast Asia (the sales director's proposal).* + *Offer every customer a 50/50 split of the extra duty (5% surcharge).*

Expected value €2.67M; breaks below €2.00M. Distance to failure: **1**.

**1. ** Sales director quietly prioritises US bookings (cuts SEA effort)  
→ value €1.47M (−€1.20M), plausibility 0.890
  
Pre-commit: **Hold €1M of the budget as a US option, released only if tariffs end**. Prevents €200k of the loss (softens it but the plan still breaks); costs €250k if nothing happens.
  
Watch first: `sales:sea_effort_cut`

**2. ** SEA regional rival starts a price war **+** SEA hiring stalls (no commission for the first 6 months)  
→ value €1.97M (−€704k), plausibility 0.420
  
Pre-commit: **Realign the 2027 incentive plan with the spearhead market (before it is signed in December)**. Prevents €141k of the loss (keeps the plan intact); no modelled cost if nothing happens.
  
Watch first: `sea_team:hires_fail`

**3. ** Rushholt Produce Packers lets its service contract lapse (€183k/yr) **+** SEA hiring stalls (no commission for the first 6 months)  
→ value €1.99M (−€687k), plausibility 0.249
  
Pre-commit: **Realign the 2027 incentive plan with the spearhead market (before it is signed in December)**. Prevents €188k of the loss (keeps the plan intact); no modelled cost if nothing happens.
  
Watch first: `sea_team:hires_fail`

**No-regret move:** Realign the 2027 incentive plan with the spearhead market (before it is signed in December) (protects against the sets above at no modelled cost; real costs such as renegotiating pay are not in the model).

**Note:** this move is beaten even if nothing goes wrong by: Switch the tariff response to 'targeted' (honour the 4 protection requests) (+€85k).

<details><summary>Event probabilities used for this plan</summary>

| Event | p | Source |
|---|---|---|
| `tallgrass:service_push` | 98% | measured: 587/600 worlds |
| `sea_team:hires_fail` | 93% | measured: 373/400 worlds |
| `sales:sea_effort_cut` | 89% | measured: 356/400 worlds |
| `harbor:resist` | 77% | measured: 309/400 worlds |
| `sea_rival:service_push` | 64% | measured: 382/600 worlds |
| `sea_rival:price_cut` | 45% | measured: 270/600 worlds |
| `shock:fitter-3` | 30% | assumption (engine shock library) |
| `shock:tariff-deal` | 27% | data: prediction market 27% on 2026-11-23 (us_tariffs_end_probability_daily.csv) |
| `service:C0045` | 27% | measured: 428/1600 worlds |
| `service:C0006` | 27% | measured: 428/1600 worlds |
| `service:C0059` | 27% | measured: 428/1600 worlds |
| `service:C0017` | 27% | measured: 428/1600 worlds |
| `tallgrass:price_cut` | 27% | measured: 160/600 worlds |
| `shock:sea-hire-poached` | 25% | assumption (engine shock library) |
| `shock:harbor-rival-line` | 20% | assumption (engine shock library) |
| `cancel:C0045` | 11% | measured: 170/1600 worlds |
| `cancel:C0006` | 11% | measured: 170/1600 worlds |
| `cancel:C0059` | 11% | measured: 170/1600 worlds |
| `cancel:C0017` | 11% | measured: 170/1600 worlds |
| `service:C0058` | 10% | measured: 432/4200 worlds |
| `service:C0054` | 10% | measured: 432/4200 worlds |
| `service:C0014` | 10% | measured: 432/4200 worlds |
| `cancel:C0058` | 9% | measured: 377/4200 worlds |
| `cancel:C0054` | 9% | measured: 377/4200 worlds |
| `cancel:C0014` | 9% | measured: 377/4200 worlds |
| `cancel:C0099` | 9% | measured: 377/4200 worlds |
| `cancel:C0102` | 9% | measured: 377/4200 worlds |
| `cancel:C0082` | 9% | measured: 377/4200 worlds |
| `cancel:C0083` | 9% | measured: 377/4200 worlds |

Severities: `sales:sea_effort_cut` → 0.20, `sea_team:hires_fail` → 0.30, `sea_regulator:local_content` → 0.15, `sales:us_effort_cut` → 0.35

</details>

## `us:hold`
*Put the full €6M into the US instead.* + *Hold US list prices and absorb the 15% duty in the margin.*

Expected value €2.33M; breaks below €1.75M. Distance to failure: **1**.

**1. ** Harbor Ridge resists (pushes rival lines, cuts effort on Vireon) **+** Tallgrass cuts US list prices ~5%  
→ value €1.74M (−€589k), plausibility 0.052
  
No pre-agreeable lever helps against this set: treat it as a decision point.
  
Watch first: `harbor:resist`

**2. ** Sales director under-executes the US budget (cuts US effort)  
→ value €1.45M (−€883k), plausibility 0.035
  
No pre-agreeable lever helps against this set: treat it as a decision point.
  
Watch first: `sales:us_effort_cut`

**3. ** Tallgrass cuts US list prices ~5% **+** Harbor Ridge signs a competing US pump line  
→ value €1.74M (−€589k), plausibility 0.030
  
No pre-agreeable lever helps against this set: treat it as a decision point.
  
Watch first: `shock:harbor-rival-line`

**Note:** this move is beaten even if nothing goes wrong by: Switch the tariff response to 'targeted' (honour the 4 protection requests) (+€395k).

**Note:** this move is beaten even if nothing goes wrong by: Re-split the budget €3M SEA / €3M US (+€15k).

<details><summary>Event probabilities used for this plan</summary>

| Event | p | Source |
|---|---|---|
| `tallgrass:service_push` | 70% | measured: 139/200 worlds |
| `harbor:resist` | 35% | measured: 139/400 worlds |
| `shock:fitter-3` | 30% | assumption (engine shock library) |
| `shock:tariff-deal` | 27% | data: prediction market 27% on 2026-11-23 (us_tariffs_end_probability_daily.csv) |
| `shock:harbor-rival-line` | 20% | assumption (engine shock library) |
| `tallgrass:price_cut` | 15% | measured: 30/200 worlds |
| `sales:us_effort_cut` | 4% | measured: 7/200 worlds |

Severities: `sales:sea_effort_cut` → 0.20, `sea_team:hires_fail` → 0.30, `sea_regulator:local_content` → 0.15, `sales:us_effort_cut` → 0.40

</details>

## `us:surcharge`
*Put the full €6M into the US instead.* + *Add a tariff surcharge of 10% of list to all 11 open US separator orders.*

Expected value €2.95M; breaks below €2.21M. Distance to failure: **1**.

**1. ** Juniper Reach Poultry Processing lets its service contract lapse (€168k/yr) **+** Harbor Ridge resists (pushes rival lines, cuts effort on Vireon) **+** Tallgrass courts Vireon accounts on lead time and service  
→ value €2.19M (−€762k), plausibility 0.091
  
No pre-agreeable lever helps against this set: treat it as a decision point.
  
Watch first: `tallgrass:service_push`

**2. ** Rushholt Produce Packers lets its service contract lapse (€183k/yr) **+** Harbor Ridge resists (pushes rival lines, cuts effort on Vireon) **+** Tallgrass courts Vireon accounts on lead time and service  
→ value €2.17M (−€782k), plausibility 0.091
  
No pre-agreeable lever helps against this set: treat it as a decision point.
  
Watch first: `tallgrass:service_push`

**3. ** Juniper Reach Poultry Processing lets its service contract lapse (€168k/yr) **+** Rushholt Produce Packers lets its service contract lapse (€183k/yr) **+** Tallgrass courts Vireon accounts on lead time and service  
→ value €2.13M (−€823k), plausibility 0.070
  
No pre-agreeable lever helps against this set: treat it as a decision point.
  
Watch first: `tallgrass:service_push`

**Note:** this move is beaten even if nothing goes wrong by: Re-split the budget €3M SEA / €3M US (+€15k).

<details><summary>Event probabilities used for this plan</summary>

| Event | p | Source |
|---|---|---|
| `tallgrass:service_push` | 98% | measured: 587/600 worlds |
| `harbor:resist` | 35% | measured: 139/400 worlds |
| `shock:fitter-3` | 30% | assumption (engine shock library) |
| `shock:tariff-deal` | 27% | data: prediction market 27% on 2026-11-23 (us_tariffs_end_probability_daily.csv) |
| `service:C0045` | 27% | measured: 428/1600 worlds |
| `service:C0006` | 27% | measured: 428/1600 worlds |
| `service:C0059` | 27% | measured: 428/1600 worlds |
| `service:C0017` | 27% | measured: 428/1600 worlds |
| `tallgrass:price_cut` | 27% | measured: 160/600 worlds |
| `shock:harbor-rival-line` | 20% | assumption (engine shock library) |
| `cancel:C0045` | 11% | measured: 170/1600 worlds |
| `cancel:C0006` | 11% | measured: 170/1600 worlds |
| `cancel:C0059` | 11% | measured: 170/1600 worlds |
| `cancel:C0017` | 11% | measured: 170/1600 worlds |
| `service:C0058` | 10% | measured: 432/4200 worlds |
| `service:C0054` | 10% | measured: 432/4200 worlds |
| `service:C0014` | 10% | measured: 432/4200 worlds |
| `cancel:C0058` | 9% | measured: 377/4200 worlds |
| `cancel:C0054` | 9% | measured: 377/4200 worlds |
| `cancel:C0014` | 9% | measured: 377/4200 worlds |
| `cancel:C0099` | 9% | measured: 377/4200 worlds |
| `cancel:C0102` | 9% | measured: 377/4200 worlds |
| `cancel:C0082` | 9% | measured: 377/4200 worlds |
| `cancel:C0083` | 9% | measured: 377/4200 worlds |
| `sales:us_effort_cut` | 4% | measured: 7/200 worlds |

Severities: `sales:sea_effort_cut` → 0.20, `sea_team:hires_fail` → 0.30, `sea_regulator:local_content` → 0.15, `sales:us_effort_cut` → 0.40

</details>

## `us:targeted`
*Put the full €6M into the US instead.* + *Honour the 4 price-protection requests; surcharge the other 7.*

Expected value €2.73M; breaks below €2.05M. Distance to failure: **1**.

**1. ** Sales director under-executes the US budget (cuts US effort)  
→ value €1.84M (−€883k), plausibility 0.035
  
No pre-agreeable lever helps against this set: treat it as a decision point.
  
Watch first: `sales:us_effort_cut`

**2. ** Hollinwick Produce Packers lets its service contract lapse (€144k/yr) **+** Harbor Ridge resists (pushes rival lines, cuts effort on Vireon) **+** Tallgrass courts Vireon accounts on lead time and service  
→ value €2.00M (−€729k), plausibility 0.035
  
No pre-agreeable lever helps against this set: treat it as a decision point.
  
Watch first: `tallgrass:service_push`

**3. ** Sedgewick Reach Produce Packers lets its service contract lapse (€184k/yr) **+** Harbor Ridge resists (pushes rival lines, cuts effort on Vireon) **+** Tallgrass courts Vireon accounts on lead time and service  
→ value €1.94M (−€784k), plausibility 0.035
  
No pre-agreeable lever helps against this set: treat it as a decision point.
  
Watch first: `tallgrass:service_push`

**Note:** this move is beaten even if nothing goes wrong by: Re-split the budget €3M SEA / €3M US (+€15k).

<details><summary>Event probabilities used for this plan</summary>

| Event | p | Source |
|---|---|---|
| `tallgrass:service_push` | 98% | measured: 587/600 worlds |
| `harbor:resist` | 35% | measured: 139/400 worlds |
| `shock:fitter-3` | 30% | assumption (engine shock library) |
| `shock:tariff-deal` | 27% | data: prediction market 27% on 2026-11-23 (us_tariffs_end_probability_daily.csv) |
| `tallgrass:price_cut` | 27% | measured: 160/600 worlds |
| `shock:harbor-rival-line` | 20% | assumption (engine shock library) |
| `service:C0058` | 10% | measured: 432/4200 worlds |
| `service:C0054` | 10% | measured: 432/4200 worlds |
| `service:C0014` | 10% | measured: 432/4200 worlds |
| `cancel:C0058` | 9% | measured: 377/4200 worlds |
| `cancel:C0054` | 9% | measured: 377/4200 worlds |
| `cancel:C0014` | 9% | measured: 377/4200 worlds |
| `cancel:C0099` | 9% | measured: 377/4200 worlds |
| `cancel:C0102` | 9% | measured: 377/4200 worlds |
| `cancel:C0082` | 9% | measured: 377/4200 worlds |
| `cancel:C0083` | 9% | measured: 377/4200 worlds |
| `sales:us_effort_cut` | 4% | measured: 7/200 worlds |

Severities: `sales:sea_effort_cut` → 0.20, `sea_team:hires_fail` → 0.30, `sea_regulator:local_content` → 0.15, `sales:us_effort_cut` → 0.40

</details>

## `us:share`
*Put the full €6M into the US instead.* + *Offer every customer a 50/50 split of the extra duty (5% surcharge).*

Expected value €2.64M; breaks below €1.98M. Distance to failure: **1**.

**1. ** Rushholt Produce Packers lets its service contract lapse (€183k/yr) **+** Tallgrass cuts US list prices ~5%  
→ value €1.97M (−€672k), plausibility 0.071
  
No pre-agreeable lever helps against this set: treat it as a decision point.
  
Watch first: `service:C0017`

**2. ** Sales director under-executes the US budget (cuts US effort)  
→ value €1.76M (−€883k), plausibility 0.035
  
No pre-agreeable lever helps against this set: treat it as a decision point.
  
Watch first: `sales:us_effort_cut`

**3. ** Sedgewick Reach Produce Packers lets its service contract lapse (€184k/yr) **+** Tallgrass cuts US list prices ~5%  
→ value €1.97M (−€673k), plausibility 0.027
  
No pre-agreeable lever helps against this set: treat it as a decision point.
  
Watch first: `tallgrass:price_cut`

**Note:** this move is beaten even if nothing goes wrong by: Switch the tariff response to 'targeted' (honour the 4 protection requests) (+€85k).

**Note:** this move is beaten even if nothing goes wrong by: Re-split the budget €3M SEA / €3M US (+€15k).

<details><summary>Event probabilities used for this plan</summary>

| Event | p | Source |
|---|---|---|
| `tallgrass:service_push` | 98% | measured: 587/600 worlds |
| `harbor:resist` | 35% | measured: 139/400 worlds |
| `shock:fitter-3` | 30% | assumption (engine shock library) |
| `shock:tariff-deal` | 27% | data: prediction market 27% on 2026-11-23 (us_tariffs_end_probability_daily.csv) |
| `service:C0045` | 27% | measured: 428/1600 worlds |
| `service:C0006` | 27% | measured: 428/1600 worlds |
| `service:C0059` | 27% | measured: 428/1600 worlds |
| `service:C0017` | 27% | measured: 428/1600 worlds |
| `tallgrass:price_cut` | 27% | measured: 160/600 worlds |
| `shock:harbor-rival-line` | 20% | assumption (engine shock library) |
| `cancel:C0045` | 11% | measured: 170/1600 worlds |
| `cancel:C0006` | 11% | measured: 170/1600 worlds |
| `cancel:C0059` | 11% | measured: 170/1600 worlds |
| `cancel:C0017` | 11% | measured: 170/1600 worlds |
| `service:C0058` | 10% | measured: 432/4200 worlds |
| `service:C0054` | 10% | measured: 432/4200 worlds |
| `service:C0014` | 10% | measured: 432/4200 worlds |
| `cancel:C0058` | 9% | measured: 377/4200 worlds |
| `cancel:C0054` | 9% | measured: 377/4200 worlds |
| `cancel:C0014` | 9% | measured: 377/4200 worlds |
| `cancel:C0099` | 9% | measured: 377/4200 worlds |
| `cancel:C0102` | 9% | measured: 377/4200 worlds |
| `cancel:C0082` | 9% | measured: 377/4200 worlds |
| `cancel:C0083` | 9% | measured: 377/4200 worlds |
| `sales:us_effort_cut` | 4% | measured: 7/200 worlds |

Severities: `sales:sea_effort_cut` → 0.20, `sea_team:hires_fail` → 0.30, `sea_regulator:local_content` → 0.15, `sales:us_effort_cut` → 0.40

</details>

## `split:hold`
*Split the budget €3M Southeast Asia / €3M US.* + *Hold US list prices and absorb the 15% duty in the margin.*

Expected value €2.35M; breaks below €1.76M. Distance to failure: **1**.

**1. ** Sales director quietly prioritises US bookings (cuts SEA effort)  
→ value €1.75M (−€601k), plausibility 0.890
  
Pre-commit: **Realign the 2027 incentive plan with the spearhead market (before it is signed in December)**. Prevents €98k of the loss (keeps the plan intact); no modelled cost if nothing happens.
  
Watch first: `sales:sea_effort_cut`

**2. ** Sales director under-executes the US budget (cuts US effort) **+** SEA hiring stalls (no commission for the first 6 months)  
→ value €1.65M (−€697k), plausibility 0.881
  
Pre-commit: **Realign the 2027 incentive plan with the spearhead market (before it is signed in December)**. Prevents €94k of the loss (softens it but the plan still breaks); no modelled cost if nothing happens.
  
Watch first: `sales:us_effort_cut`

**3. ** SEA rival expands service from its Ho Chi Minh City centre **+** Sales director under-executes the US budget (cuts US effort)  
→ value €1.76M (−€591k), plausibility 0.602
  
Pre-commit: **Hold €1M of the budget as a US option, released only if tariffs end**. Prevents €38k of the loss (softens it but the plan still breaks); costs €250k if nothing happens.
  
Watch first: `sales:us_effort_cut`

**No-regret move:** Realign the 2027 incentive plan with the spearhead market (before it is signed in December) (protects against the sets above at no modelled cost; real costs such as renegotiating pay are not in the model).

**Note:** this move is beaten even if nothing goes wrong by: Switch the tariff response to 'targeted' (honour the 4 protection requests) (+€395k).

<details><summary>Event probabilities used for this plan</summary>

| Event | p | Source |
|---|---|---|
| `sales:us_effort_cut` | 94% | measured: 189/200 worlds |
| `sea_team:hires_fail` | 93% | measured: 373/400 worlds |
| `sales:sea_effort_cut` | 89% | measured: 356/400 worlds |
| `tallgrass:service_push` | 70% | measured: 139/200 worlds |
| `sea_rival:service_push` | 64% | measured: 382/600 worlds |
| `sea_rival:price_cut` | 45% | measured: 270/600 worlds |
| `harbor:resist` | 35% | measured: 139/400 worlds |
| `shock:fitter-3` | 30% | assumption (engine shock library) |
| `shock:tariff-deal` | 27% | data: prediction market 27% on 2026-11-23 (us_tariffs_end_probability_daily.csv) |
| `shock:sea-hire-poached` | 25% | assumption (engine shock library) |
| `shock:harbor-rival-line` | 20% | assumption (engine shock library) |
| `tallgrass:price_cut` | 15% | measured: 30/200 worlds |

Severities: `sales:sea_effort_cut` → 0.20, `sea_team:hires_fail` → 0.30, `sea_regulator:local_content` → 0.15, `sales:us_effort_cut` → 0.35

</details>

## `split:surcharge`
*Split the budget €3M Southeast Asia / €3M US.* + *Add a tariff surcharge of 10% of list to all 11 open US separator orders.*

Expected value €2.97M; breaks below €2.23M. Distance to failure: **2**.

**1. ** Sales director quietly prioritises US bookings (cuts SEA effort) **+** Sales director under-executes the US budget (cuts US effort)  
→ value €1.89M (−€1.08M), plausibility 0.841
  
Pre-commit: **Hold €1M of the budget as a US option, released only if tariffs end**. Prevents €200k of the loss (softens it but the plan still breaks); costs €250k if nothing happens.
  
Watch first: `sales:us_effort_cut`

**2. ** Tallgrass courts Vireon accounts on lead time and service **+** Sales director quietly prioritises US bookings (cuts SEA effort) **+** SEA hiring stalls (no commission for the first 6 months)  
→ value €2.21M (−€755k), plausibility 0.812
  
Pre-commit: **Realign the 2027 incentive plan with the spearhead market (before it is signed in December)**. Prevents €100k of the loss (keeps the plan intact); no modelled cost if nothing happens.
  
Watch first: `tallgrass:service_push`

**3. ** SEA rival expands service from its Ho Chi Minh City centre **+** Sales director under-executes the US budget (cuts US effort) **+** SEA hiring stalls (no commission for the first 6 months)  
→ value €2.19M (−€777k), plausibility 0.561
  
Pre-commit: **Realign the 2027 incentive plan with the spearhead market (before it is signed in December)**. Prevents €80k of the loss (keeps the plan intact); no modelled cost if nothing happens.
  
Watch first: `sales:us_effort_cut`

**No-regret move:** Realign the 2027 incentive plan with the spearhead market (before it is signed in December) (protects against the sets above at no modelled cost; real costs such as renegotiating pay are not in the model).

<details><summary>Event probabilities used for this plan</summary>

| Event | p | Source |
|---|---|---|
| `tallgrass:service_push` | 98% | measured: 587/600 worlds |
| `sales:us_effort_cut` | 94% | measured: 189/200 worlds |
| `sea_team:hires_fail` | 93% | measured: 373/400 worlds |
| `sales:sea_effort_cut` | 89% | measured: 356/400 worlds |
| `sea_rival:service_push` | 64% | measured: 382/600 worlds |
| `sea_rival:price_cut` | 45% | measured: 270/600 worlds |
| `harbor:resist` | 35% | measured: 139/400 worlds |
| `shock:fitter-3` | 30% | assumption (engine shock library) |
| `shock:tariff-deal` | 27% | data: prediction market 27% on 2026-11-23 (us_tariffs_end_probability_daily.csv) |
| `service:C0045` | 27% | measured: 428/1600 worlds |
| `service:C0006` | 27% | measured: 428/1600 worlds |
| `service:C0059` | 27% | measured: 428/1600 worlds |
| `service:C0017` | 27% | measured: 428/1600 worlds |
| `tallgrass:price_cut` | 27% | measured: 160/600 worlds |
| `shock:sea-hire-poached` | 25% | assumption (engine shock library) |
| `shock:harbor-rival-line` | 20% | assumption (engine shock library) |
| `cancel:C0045` | 11% | measured: 170/1600 worlds |
| `cancel:C0006` | 11% | measured: 170/1600 worlds |
| `cancel:C0059` | 11% | measured: 170/1600 worlds |
| `cancel:C0017` | 11% | measured: 170/1600 worlds |
| `service:C0058` | 10% | measured: 432/4200 worlds |
| `service:C0054` | 10% | measured: 432/4200 worlds |
| `service:C0014` | 10% | measured: 432/4200 worlds |
| `cancel:C0058` | 9% | measured: 377/4200 worlds |
| `cancel:C0054` | 9% | measured: 377/4200 worlds |
| `cancel:C0014` | 9% | measured: 377/4200 worlds |
| `cancel:C0099` | 9% | measured: 377/4200 worlds |
| `cancel:C0102` | 9% | measured: 377/4200 worlds |
| `cancel:C0082` | 9% | measured: 377/4200 worlds |
| `cancel:C0083` | 9% | measured: 377/4200 worlds |

Severities: `sales:sea_effort_cut` → 0.20, `sea_team:hires_fail` → 0.30, `sea_regulator:local_content` → 0.15, `sales:us_effort_cut` → 0.35

</details>

## `split:targeted`
*Split the budget €3M Southeast Asia / €3M US.* + *Honour the 4 price-protection requests; surcharge the other 7.*

Expected value €2.74M; breaks below €2.06M. Distance to failure: **2**.

**1. ** Sales director under-executes the US budget (cuts US effort) **+** SEA hiring stalls (no commission for the first 6 months)  
→ value €2.04M (−€697k), plausibility 0.881
  
Pre-commit: **Realign the 2027 incentive plan with the spearhead market (before it is signed in December)**. Prevents €94k of the loss (keeps the plan intact); no modelled cost if nothing happens.
  
Watch first: `sales:us_effort_cut`

**2. ** Tallgrass courts Vireon accounts on lead time and service **+** Sales director quietly prioritises US bookings (cuts SEA effort)  
→ value €2.03M (−€711k), plausibility 0.871
  
Pre-commit: **Realign the 2027 incentive plan with the spearhead market (before it is signed in December)**. Prevents €98k of the loss (keeps the plan intact); no modelled cost if nothing happens.
  
Watch first: `tallgrass:service_push`

**3. ** Sales director quietly prioritises US bookings (cuts SEA effort) **+** Sales director under-executes the US budget (cuts US effort)  
→ value €1.66M (−€1.08M), plausibility 0.841
  
Pre-commit: **Hold €1M of the budget as a US option, released only if tariffs end**. Prevents €200k of the loss (softens it but the plan still breaks); costs €250k if nothing happens.
  
Watch first: `sales:us_effort_cut`

**No-regret move:** Realign the 2027 incentive plan with the spearhead market (before it is signed in December) (protects against the sets above at no modelled cost; real costs such as renegotiating pay are not in the model).

<details><summary>Event probabilities used for this plan</summary>

| Event | p | Source |
|---|---|---|
| `tallgrass:service_push` | 98% | measured: 587/600 worlds |
| `sales:us_effort_cut` | 94% | measured: 189/200 worlds |
| `sea_team:hires_fail` | 93% | measured: 373/400 worlds |
| `sales:sea_effort_cut` | 89% | measured: 356/400 worlds |
| `sea_rival:service_push` | 64% | measured: 382/600 worlds |
| `sea_rival:price_cut` | 45% | measured: 270/600 worlds |
| `harbor:resist` | 35% | measured: 139/400 worlds |
| `shock:fitter-3` | 30% | assumption (engine shock library) |
| `shock:tariff-deal` | 27% | data: prediction market 27% on 2026-11-23 (us_tariffs_end_probability_daily.csv) |
| `tallgrass:price_cut` | 27% | measured: 160/600 worlds |
| `shock:sea-hire-poached` | 25% | assumption (engine shock library) |
| `shock:harbor-rival-line` | 20% | assumption (engine shock library) |
| `service:C0058` | 10% | measured: 432/4200 worlds |
| `service:C0054` | 10% | measured: 432/4200 worlds |
| `service:C0014` | 10% | measured: 432/4200 worlds |
| `cancel:C0058` | 9% | measured: 377/4200 worlds |
| `cancel:C0054` | 9% | measured: 377/4200 worlds |
| `cancel:C0014` | 9% | measured: 377/4200 worlds |
| `cancel:C0099` | 9% | measured: 377/4200 worlds |
| `cancel:C0102` | 9% | measured: 377/4200 worlds |
| `cancel:C0082` | 9% | measured: 377/4200 worlds |
| `cancel:C0083` | 9% | measured: 377/4200 worlds |

Severities: `sales:sea_effort_cut` → 0.20, `sea_team:hires_fail` → 0.30, `sea_regulator:local_content` → 0.15, `sales:us_effort_cut` → 0.35

</details>

## `split:share`
*Split the budget €3M Southeast Asia / €3M US.* + *Offer every customer a 50/50 split of the extra duty (5% surcharge).*

Expected value €2.66M; breaks below €1.99M. Distance to failure: **2**.

**1. ** Sales director under-executes the US budget (cuts US effort) **+** SEA hiring stalls (no commission for the first 6 months)  
→ value €1.96M (−€697k), plausibility 0.881
  
Pre-commit: **Realign the 2027 incentive plan with the spearhead market (before it is signed in December)**. Prevents €94k of the loss (keeps the plan intact); no modelled cost if nothing happens.
  
Watch first: `sales:us_effort_cut`

**2. ** Tallgrass courts Vireon accounts on lead time and service **+** Sales director quietly prioritises US bookings (cuts SEA effort)  
→ value €1.95M (−€711k), plausibility 0.871
  
Pre-commit: **Realign the 2027 incentive plan with the spearhead market (before it is signed in December)**. Prevents €98k of the loss (keeps the plan intact); no modelled cost if nothing happens.
  
Watch first: `tallgrass:service_push`

**3. ** Sales director quietly prioritises US bookings (cuts SEA effort) **+** Sales director under-executes the US budget (cuts US effort)  
→ value €1.58M (−€1.08M), plausibility 0.841
  
Pre-commit: **Hold €1M of the budget as a US option, released only if tariffs end**. Prevents €200k of the loss (softens it but the plan still breaks); costs €250k if nothing happens.
  
Watch first: `sales:us_effort_cut`

**No-regret move:** Realign the 2027 incentive plan with the spearhead market (before it is signed in December) (protects against the sets above at no modelled cost; real costs such as renegotiating pay are not in the model).

**Note:** this move is beaten even if nothing goes wrong by: Switch the tariff response to 'targeted' (honour the 4 protection requests) (+€85k).

<details><summary>Event probabilities used for this plan</summary>

| Event | p | Source |
|---|---|---|
| `tallgrass:service_push` | 98% | measured: 587/600 worlds |
| `sales:us_effort_cut` | 94% | measured: 189/200 worlds |
| `sea_team:hires_fail` | 93% | measured: 373/400 worlds |
| `sales:sea_effort_cut` | 89% | measured: 356/400 worlds |
| `sea_rival:service_push` | 64% | measured: 382/600 worlds |
| `sea_rival:price_cut` | 45% | measured: 270/600 worlds |
| `harbor:resist` | 35% | measured: 139/400 worlds |
| `shock:fitter-3` | 30% | assumption (engine shock library) |
| `shock:tariff-deal` | 27% | data: prediction market 27% on 2026-11-23 (us_tariffs_end_probability_daily.csv) |
| `service:C0045` | 27% | measured: 428/1600 worlds |
| `service:C0006` | 27% | measured: 428/1600 worlds |
| `service:C0059` | 27% | measured: 428/1600 worlds |
| `service:C0017` | 27% | measured: 428/1600 worlds |
| `tallgrass:price_cut` | 27% | measured: 160/600 worlds |
| `shock:sea-hire-poached` | 25% | assumption (engine shock library) |
| `shock:harbor-rival-line` | 20% | assumption (engine shock library) |
| `cancel:C0045` | 11% | measured: 170/1600 worlds |
| `cancel:C0006` | 11% | measured: 170/1600 worlds |
| `cancel:C0059` | 11% | measured: 170/1600 worlds |
| `cancel:C0017` | 11% | measured: 170/1600 worlds |
| `service:C0058` | 10% | measured: 432/4200 worlds |
| `service:C0054` | 10% | measured: 432/4200 worlds |
| `service:C0014` | 10% | measured: 432/4200 worlds |
| `cancel:C0058` | 9% | measured: 377/4200 worlds |
| `cancel:C0054` | 9% | measured: 377/4200 worlds |
| `cancel:C0014` | 9% | measured: 377/4200 worlds |
| `cancel:C0099` | 9% | measured: 377/4200 worlds |
| `cancel:C0102` | 9% | measured: 377/4200 worlds |
| `cancel:C0082` | 9% | measured: 377/4200 worlds |
| `cancel:C0083` | 9% | measured: 377/4200 worlds |

Severities: `sales:sea_effort_cut` → 0.20, `sea_team:hires_fail` → 0.30, `sea_regulator:local_content` → 0.15, `sales:us_effort_cut` → 0.35

</details>

## `sea_aligned:hold`
*Southeast Asia, and realign the 2027 incentive plan so SEA bookings count for bonuses and share awards.* + *Hold US list prices and absorb the 15% duty in the margin.*

Expected value €2.36M; breaks below €1.77M. Distance to failure: **3**.

**1. ** SEA regional rival starts a price war **+** SEA hiring stalls (no commission for the first 6 months) **+** SEA rival poaches two Singapore sellers  
→ value €1.70M (−€657k), plausibility 0.034
  
Pre-commit: **Hold €1M of the budget as a US option, released only if tariffs end**. Prevents €110k of the loss (softens it but the plan still breaks); costs €250k if nothing happens.
  
Watch first: `sea_rival:price_cut`

**Note:** this move is beaten even if nothing goes wrong by: Switch the tariff response to 'targeted' (honour the 4 protection requests) (+€395k).

<details><summary>Event probabilities used for this plan</summary>

| Event | p | Source |
|---|---|---|
| `harbor:resist` | 77% | measured: 309/400 worlds |
| `tallgrass:service_push` | 70% | measured: 139/200 worlds |
| `sea_rival:service_push` | 64% | measured: 382/600 worlds |
| `sea_rival:price_cut` | 45% | measured: 270/600 worlds |
| `shock:fitter-3` | 30% | assumption (engine shock library) |
| `sea_team:hires_fail` | 30% | measured: 106/355 worlds |
| `shock:tariff-deal` | 27% | data: prediction market 27% on 2026-11-23 (us_tariffs_end_probability_daily.csv) |
| `shock:sea-hire-poached` | 25% | assumption (engine shock library) |
| `shock:harbor-rival-line` | 20% | assumption (engine shock library) |
| `tallgrass:price_cut` | 15% | measured: 30/200 worlds |

Severities: `sales:sea_effort_cut` → 0.33, `sea_team:hires_fail` → 0.60, `sea_regulator:local_content` → 0.15, `sales:us_effort_cut` → 0.35

</details>

## `sea_aligned:surcharge`
*Southeast Asia, and realign the 2027 incentive plan so SEA bookings count for bonuses and share awards.* + *Add a tariff surcharge of 10% of list to all 11 open US separator orders.*

Expected value €2.98M; breaks below €2.24M. Distance to failure: **3**.

**1. ** Juniper Reach Poultry Processing lets its service contract lapse (€168k/yr) **+** SEA regional rival starts a price war **+** SEA hiring stalls (no commission for the first 6 months)  
→ value €2.19M (−€792k), plausibility 0.036
  
Pre-commit: **Hold €1M of the budget as a US option, released only if tariffs end**. Prevents €94k of the loss (softens it but the plan still breaks); costs €250k if nothing happens.
  
Watch first: `sea_rival:price_cut`

**2. ** Rushholt Produce Packers lets its service contract lapse (€183k/yr) **+** SEA regional rival starts a price war **+** SEA hiring stalls (no commission for the first 6 months)  
→ value €2.17M (−€812k), plausibility 0.036
  
Pre-commit: **Hold €1M of the budget as a US option, released only if tariffs end**. Prevents €94k of the loss (softens it but the plan still breaks); costs €250k if nothing happens.
  
Watch first: `sea_rival:price_cut`

**3. ** Juniper Reach Poultry Processing lets its service contract lapse (€168k/yr) **+** Brindlemoor Regional Water Utility lets its service contract lapse (€108k/yr) **+** SEA regional rival starts a price war  
→ value €2.23M (−€751k), plausibility 0.032
  
Pre-commit: **Hold €1M of the budget as a US option, released only if tariffs end**. Prevents €63k of the loss (softens it but the plan still breaks); costs €250k if nothing happens.
  
Watch first: `sea_rival:price_cut`

<details><summary>Event probabilities used for this plan</summary>

| Event | p | Source |
|---|---|---|
| `tallgrass:service_push` | 98% | measured: 587/600 worlds |
| `harbor:resist` | 77% | measured: 309/400 worlds |
| `sea_rival:service_push` | 64% | measured: 382/600 worlds |
| `sea_rival:price_cut` | 45% | measured: 270/600 worlds |
| `shock:fitter-3` | 30% | assumption (engine shock library) |
| `sea_team:hires_fail` | 30% | measured: 106/355 worlds |
| `shock:tariff-deal` | 27% | data: prediction market 27% on 2026-11-23 (us_tariffs_end_probability_daily.csv) |
| `service:C0045` | 27% | measured: 428/1600 worlds |
| `service:C0006` | 27% | measured: 428/1600 worlds |
| `service:C0059` | 27% | measured: 428/1600 worlds |
| `service:C0017` | 27% | measured: 428/1600 worlds |
| `tallgrass:price_cut` | 27% | measured: 160/600 worlds |
| `shock:sea-hire-poached` | 25% | assumption (engine shock library) |
| `shock:harbor-rival-line` | 20% | assumption (engine shock library) |
| `cancel:C0045` | 11% | measured: 170/1600 worlds |
| `cancel:C0006` | 11% | measured: 170/1600 worlds |
| `cancel:C0059` | 11% | measured: 170/1600 worlds |
| `cancel:C0017` | 11% | measured: 170/1600 worlds |
| `service:C0058` | 10% | measured: 432/4200 worlds |
| `service:C0054` | 10% | measured: 432/4200 worlds |
| `service:C0014` | 10% | measured: 432/4200 worlds |
| `cancel:C0058` | 9% | measured: 377/4200 worlds |
| `cancel:C0054` | 9% | measured: 377/4200 worlds |
| `cancel:C0014` | 9% | measured: 377/4200 worlds |
| `cancel:C0099` | 9% | measured: 377/4200 worlds |
| `cancel:C0102` | 9% | measured: 377/4200 worlds |
| `cancel:C0082` | 9% | measured: 377/4200 worlds |
| `cancel:C0083` | 9% | measured: 377/4200 worlds |

Severities: `sales:sea_effort_cut` → 0.33, `sea_team:hires_fail` → 0.60, `sea_regulator:local_content` → 0.15, `sales:us_effort_cut` → 0.35

</details>

## `sea_aligned:targeted`
*Southeast Asia, and realign the 2027 incentive plan so SEA bookings count for bonuses and share awards.* + *Honour the 4 price-protection requests; surcharge the other 7.*

Expected value €2.76M; breaks below €2.07M. Distance to failure: **3**.

**1. ** Jessamine Bend Municipal Water District lets its service contract lapse (€100k/yr) **+** SEA regional rival starts a price war **+** SEA hiring stalls (no commission for the first 6 months)  
→ value €2.06M (−€699k), plausibility 0.014
  
Pre-commit: **Hold €1M of the budget as a US option, released only if tariffs end**. Prevents €94k of the loss (softens it but the plan still breaks); costs €250k if nothing happens.
  
Watch first: `sea_rival:price_cut`

**2. ** Hollinwick Produce Packers lets its service contract lapse (€144k/yr) **+** SEA regional rival starts a price war **+** SEA hiring stalls (no commission for the first 6 months)  
→ value €2.00M (−€759k), plausibility 0.014
  
Pre-commit: **Hold €1M of the budget as a US option, released only if tariffs end**. Prevents €94k of the loss (softens it but the plan still breaks); costs €250k if nothing happens.
  
Watch first: `sea_rival:price_cut`

**3. ** Sedgewick Reach Produce Packers lets its service contract lapse (€184k/yr) **+** SEA regional rival starts a price war **+** SEA hiring stalls (no commission for the first 6 months)  
→ value €1.94M (−€813k), plausibility 0.014
  
Pre-commit: **Hold €1M of the budget as a US option, released only if tariffs end**. Prevents €94k of the loss (softens it but the plan still breaks); costs €250k if nothing happens.
  
Watch first: `sea_rival:price_cut`

<details><summary>Event probabilities used for this plan</summary>

| Event | p | Source |
|---|---|---|
| `tallgrass:service_push` | 98% | measured: 587/600 worlds |
| `harbor:resist` | 77% | measured: 309/400 worlds |
| `sea_rival:service_push` | 64% | measured: 382/600 worlds |
| `sea_rival:price_cut` | 45% | measured: 270/600 worlds |
| `shock:fitter-3` | 30% | assumption (engine shock library) |
| `sea_team:hires_fail` | 30% | measured: 106/355 worlds |
| `shock:tariff-deal` | 27% | data: prediction market 27% on 2026-11-23 (us_tariffs_end_probability_daily.csv) |
| `tallgrass:price_cut` | 27% | measured: 160/600 worlds |
| `shock:sea-hire-poached` | 25% | assumption (engine shock library) |
| `shock:harbor-rival-line` | 20% | assumption (engine shock library) |
| `service:C0058` | 10% | measured: 432/4200 worlds |
| `service:C0054` | 10% | measured: 432/4200 worlds |
| `service:C0014` | 10% | measured: 432/4200 worlds |
| `cancel:C0058` | 9% | measured: 377/4200 worlds |
| `cancel:C0054` | 9% | measured: 377/4200 worlds |
| `cancel:C0014` | 9% | measured: 377/4200 worlds |
| `cancel:C0099` | 9% | measured: 377/4200 worlds |
| `cancel:C0102` | 9% | measured: 377/4200 worlds |
| `cancel:C0082` | 9% | measured: 377/4200 worlds |
| `cancel:C0083` | 9% | measured: 377/4200 worlds |

Severities: `sales:sea_effort_cut` → 0.33, `sea_team:hires_fail` → 0.60, `sea_regulator:local_content` → 0.15, `sales:us_effort_cut` → 0.35

</details>

## `sea_aligned:share`
*Southeast Asia, and realign the 2027 incentive plan so SEA bookings count for bonuses and share awards.* + *Offer every customer a 50/50 split of the extra duty (5% surcharge).*

Expected value €2.67M; breaks below €2.00M. Distance to failure: **3**.

**1. ** Rushholt Produce Packers lets its service contract lapse (€183k/yr) **+** SEA rival expands service from its Ho Chi Minh City centre **+** SEA hiring stalls (no commission for the first 6 months)  
→ value €1.99M (−€687k), plausibility 0.051
  
Pre-commit: **Hold €1M of the budget as a US option, released only if tariffs end**. Prevents €73k of the loss (softens it but the plan still breaks); costs €250k if nothing happens.
  
Watch first: `sea_rival:service_push`

**2. ** Juniper Reach Poultry Processing lets its service contract lapse (€168k/yr) **+** Rushholt Produce Packers lets its service contract lapse (€183k/yr) **+** SEA rival expands service from its Ho Chi Minh City centre  
→ value €1.97M (−€702k), plausibility 0.046
  
Pre-commit: **Hold €1M of the budget as a US option, released only if tariffs end**. Prevents €38k of the loss (softens it but the plan still breaks); costs €250k if nothing happens.
  
Watch first: `sea_rival:service_push`

**3. ** Juniper Reach Poultry Processing lets its service contract lapse (€168k/yr) **+** SEA regional rival starts a price war **+** SEA hiring stalls (no commission for the first 6 months)  
→ value €1.88M (−€792k), plausibility 0.036
  
Pre-commit: **Hold €1M of the budget as a US option, released only if tariffs end**. Prevents €94k of the loss (softens it but the plan still breaks); costs €250k if nothing happens.
  
Watch first: `sea_rival:price_cut`

**Note:** this move is beaten even if nothing goes wrong by: Switch the tariff response to 'targeted' (honour the 4 protection requests) (+€85k).

<details><summary>Event probabilities used for this plan</summary>

| Event | p | Source |
|---|---|---|
| `tallgrass:service_push` | 98% | measured: 587/600 worlds |
| `harbor:resist` | 77% | measured: 309/400 worlds |
| `sea_rival:service_push` | 64% | measured: 382/600 worlds |
| `sea_rival:price_cut` | 45% | measured: 270/600 worlds |
| `shock:fitter-3` | 30% | assumption (engine shock library) |
| `sea_team:hires_fail` | 30% | measured: 106/355 worlds |
| `shock:tariff-deal` | 27% | data: prediction market 27% on 2026-11-23 (us_tariffs_end_probability_daily.csv) |
| `service:C0045` | 27% | measured: 428/1600 worlds |
| `service:C0006` | 27% | measured: 428/1600 worlds |
| `service:C0059` | 27% | measured: 428/1600 worlds |
| `service:C0017` | 27% | measured: 428/1600 worlds |
| `tallgrass:price_cut` | 27% | measured: 160/600 worlds |
| `shock:sea-hire-poached` | 25% | assumption (engine shock library) |
| `shock:harbor-rival-line` | 20% | assumption (engine shock library) |
| `cancel:C0045` | 11% | measured: 170/1600 worlds |
| `cancel:C0006` | 11% | measured: 170/1600 worlds |
| `cancel:C0059` | 11% | measured: 170/1600 worlds |
| `cancel:C0017` | 11% | measured: 170/1600 worlds |
| `service:C0058` | 10% | measured: 432/4200 worlds |
| `service:C0054` | 10% | measured: 432/4200 worlds |
| `service:C0014` | 10% | measured: 432/4200 worlds |
| `cancel:C0058` | 9% | measured: 377/4200 worlds |
| `cancel:C0054` | 9% | measured: 377/4200 worlds |
| `cancel:C0014` | 9% | measured: 377/4200 worlds |
| `cancel:C0099` | 9% | measured: 377/4200 worlds |
| `cancel:C0102` | 9% | measured: 377/4200 worlds |
| `cancel:C0082` | 9% | measured: 377/4200 worlds |
| `cancel:C0083` | 9% | measured: 377/4200 worlds |

Severities: `sales:sea_effort_cut` → 0.33, `sea_team:hires_fail` → 0.60, `sea_regulator:local_content` → 0.15, `sales:us_effort_cut` → 0.35

</details>

## Step 6: the strongest version of each plan

Every combination of responses that can be agreed in advance (realign the pay plan, hold €1M as a US option, pre-approve Brno overtime) was tried on the same sampled worlds. 'Broken' = below the *original* plan's promise (no-reaction value minus the loss threshold). Cost = value given up if nothing goes wrong (negative = it gains value anyway).

Percentages are structural (fast search): use them to rank responses, not as forecasts.

| Plan | As drafted: distance / broken | Strengthened with | Distance / broken | Cost if nothing happens |
|---|---|---|---|---|
| `sea:hold` | 1 / 95% | Realign the 2027 incentive plan with the spearhead market | **3 / 3%** | none |
| `sea_aligned:hold` | 3 / 3% | nothing better found | **3 / 3%** | none |
| `us:hold` | 1 / 8% | nothing better found | **1 / 8%** | none |
| `sea:targeted` | 1 / 97% | Realign the 2027 incentive plan with the spearhead market | **3 / 18%** | none |
| `sea_aligned:targeted` | 3 / 18% | nothing better found | **3 / 18%** | none |
| `us:targeted` | 1 / 25% | nothing better found | **1 / 25%** | none |
| `sea:surcharge` | 1 / 98% | Realign the 2027 incentive plan with the spearhead market | **3 / 48%** | none |
| `sea_aligned:surcharge` | 3 / 48% | nothing better found | **3 / 48%** | none |
| `sea:share` | 1 / 98% | Realign the 2027 incentive plan with the spearhead market | **3 / 49%** | none |
| `sea_aligned:share` | 3 / 49% | nothing better found | **3 / 49%** | none |
| `us:surcharge` | 1 / 50% | nothing better found | **1 / 50%** | none |
| `us:share` | 1 / 55% | nothing better found | **1 / 55%** | none |
| `split:hold` | 1 / 78% | Realign the 2027 incentive plan with the spearhead market | **2 / 61%** | none |
| `split:targeted` | 2 / 97% | Realign the 2027 incentive plan with the spearhead market | **2 / 67%** | none |
| `split:share` | 2 / 97% | Realign the 2027 incentive plan with the spearhead market | **2 / 83%** | none |
| `split:surcharge` | 2 / 98% | Realign the 2027 incentive plan with the spearhead market | **3 / 84%** | none |
