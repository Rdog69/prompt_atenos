# Live rehearsal analysis (800 worlds)

## 1. How often each reaction happened

p = share of worlds where it happened at least once; 95% Wilson interval; split-half = worlds 0-24 vs 25-49.

| Event | Condition | p | 95% CI | n | Half A | Half B | Median severity |
|---|---|---|---|---|---|---|---|
| `cancel` | no_protection | **9%** | 8%–10% | 377/4200 | 9% | 9% |  |
| `cancel` | protection | **11%** | 9%–12% | 170/1600 | 10% | 11% |  |
| `harbor:resist` | no_us_budget | **77%** | 73%–81% | 309/400 | 79% | 76% |  |
| `harbor:resist` | us_budget | **35%** | 30%–40% | 139/400 | 35% | 34% |  |
| `sales:sea_effort_cut` | aligned | **0%** | 0%–1% | 0/355 | 0% | 0% |  |
| `sales:sea_effort_cut` | misaligned | **89%** | 86%–92% | 356/400 | 90% | 88% | 0.20 |
| `sea_regulator:local_content` | sea_budget | **99%** | 97%–99% | 592/600 | 98% | 99% | 0.50 |
| `sea_rival:price_cut` | sea_budget | **45%** | 41%–49% | 270/600 | 43% | 47% |  |
| `sea_rival:service_push` | sea_budget | **64%** | 60%–67% | 382/600 | 61% | 67% |  |
| `sea_team:hires_fail` | aligned | **30%** | 25%–35% | 106/355 | 31% | 29% | 0.60 |
| `sea_team:hires_fail` | misaligned | **93%** | 90%–95% | 373/400 | 94% | 93% | 0.30 |
| `service` | no_protection | **10%** | 9%–11% | 432/4200 | 10% | 10% |  |
| `service` | protection | **27%** | 25%–29% | 428/1600 | 25% | 29% |  |
| `tallgrass:price_cut` | no_surcharge | **15%** | 11%–21% | 30/200 | 15% | 15% |  |
| `tallgrass:price_cut` | surcharged | **27%** | 23%–30% | 160/600 | 29% | 24% |  |
| `tallgrass:service_push` | no_surcharge | **70%** | 63%–75% | 139/200 | 69% | 70% |  |
| `tallgrass:service_push` | surcharged | **98%** | 96%–99% | 587/600 | 98% | 98% |  |

Split-half agreement: mean |A−B| = 2%, max = 6% over 17 event/condition pairs.

## 2. What happened to each plan (live engine, contagion included)

'Broken' = final value at least 25% below the plan's no-reaction value. 'Fast search' = breakplan's independent-events estimate with the measured priors.

| Plan | Worlds | No-reaction value | Final p10 / p50 / p90 | Broken (live) | 95% CI | Fast search | Distance | Lost accounts | Grounding |
|---|---|---|---|---|---|---|---|---|---|
| `us:hold` | 50 | €2.33M | €1.82M / €2.11M / €5.24M | **6%** | 2%–16% | 6% | 2 | 0.2 | 99% |
| `us:share` | 50 | €2.64M | €1.75M / €2.18M / €4.36M | **30%** | 19%–44% | 52% | 2 | 0.6 | 99% |
| `us:targeted` | 50 | €2.73M | €1.62M / €2.25M / €4.66M | **30%** | 19%–44% | 21% | 3 | 0.6 | 99% |
| `us:surcharge` | 50 | €2.95M | €883k / €1.76M / €4.37M | **68%** | 54%–79% | 48% | 3 | 2.5 | 99% |
| `split:hold` | 50 | €2.35M | €1.28M / €1.50M / €2.36M | **78%** | 65%–87% | 72% | 1 | 0.3 | 98% |
| `split:share` | 50 | €2.66M | €1.23M / €1.57M / €2.24M | **80%** | 67%–89% | 78% | 2 | 0.7 | 99% |
| `sea:hold` | 50 | €2.36M | €1.13M / €1.46M / €1.97M | **84%** | 71%–92% | 100% | 1 | 0.2 | 99% |
| `sea_aligned:hold` | 50 | €2.36M | €1.22M / €1.46M / €1.85M | **84%** | 71%–92% | 89% | 1 | 0.3 | 99% |
| `split:targeted` | 50 | €2.74M | €1.29M / €1.56M / €2.21M | **84%** | 71%–92% | 73% | 2 | 0.6 | 99% |
| `split:surcharge` | 50 | €2.97M | €911k / €1.37M / €1.91M | **94%** | 84%–98% | 80% | 2 | 2.4 | 98% |
| `sea_aligned:share` | 50 | €2.67M | €1.01M / €1.43M / €1.77M | **96%** | 87%–99% | 99% | 1 | 1.2 | 99% |
| `sea:targeted` | 50 | €2.76M | €626k / €1.36M / €1.82M | **98%** | 90%–100% | 100% | 1 | 1.9 | 99% |
| `sea_aligned:targeted` | 50 | €2.76M | €582k / €1.36M / €1.85M | **98%** | 90%–100% | 99% | 1 | 1.8 | 99% |
| `sea:share` | 50 | €2.67M | €829k / €1.31M / €1.73M | **100%** | 93%–100% | 100% | 1 | 1.2 | 99% |
| `sea:surcharge` | 50 | €2.98M | €290k / €988k / €1.58M | **100%** | 93%–100% | 100% | 1 | 3.4 | 99% |
| `sea_aligned:surcharge` | 50 | €2.98M | €408k / €1.02M / €1.50M | **100%** | 93%–100% | 99% | 1 | 3.5 | 98% |

## 3. Most common events and CEO responses per plan

**`sea:hold`**: CEO responses: Realign the 2027 incentive plan with the spearhead market (49), Hold €1M of the budget as a US option (deploy only if tariffs end) (25), Accept Harbor Ridge: waive 50% of the surcharge for 4 accounts (25), Accept Harbor Ridge: waive 100% of the surcharge for 4 accounts (8)
- 100% of worlds: SEA local-content rule blocks #% of SEA growth
- 100% of worlds: SEA hiring falls to #% of plan
- 90% of worlds: sales director cuts SEA effort to #%
- 88% of worlds: # US orders now ship late (worst Hollinwick Poultry Processing, +#d)
- 80% of worlds: Harbor Ridge turns conditional

**`sea:share`**: CEO responses: Accept Harbor Ridge: waive 100% of the surcharge for 4 accounts (48), Realign the 2027 incentive plan with the spearhead market (43), Accept Harbor Ridge: waive 50% of the surcharge for 4 accounts (16), Hold €1M of the budget as a US option (deploy only if tariffs end) (11)
- 100% of worlds: SEA local-content rule blocks #% of SEA growth
- 100% of worlds: Tallgrass: service_push
- 100% of worlds: SEA hiring falls to #% of plan
- 100% of worlds: sales director cuts SEA effort to #%
- 86% of worlds: Harbor Ridge turns resist

**`sea:surcharge`**: CEO responses: Accept Harbor Ridge: waive 100% of the surcharge for 4 accounts (35), Realign the 2027 incentive plan with the spearhead market (33), Accept Harbor Ridge: waive 50% of the surcharge for 4 accounts (20), Hold €1M of the budget as a US option (deploy only if tariffs end) (15)
- 100% of worlds: SEA local-content rule blocks #% of SEA growth
- 100% of worlds: SEA hiring falls to #% of plan
- 98% of worlds: Tallgrass: service_push
- 96% of worlds: Harbor Ridge turns resist
- 92% of worlds: sales director cuts SEA effort to #%

**`sea:targeted`**: CEO responses: Realign the 2027 incentive plan with the spearhead market (49), Hold €1M of the budget as a US option (deploy only if tariffs end) (29), Accept Harbor Ridge: waive 50% of the surcharge for 7 accounts (26), Accept Harbor Ridge: waive 50% of the surcharge for 4 accounts (8)
- 100% of worlds: SEA local-content rule blocks #% of SEA growth
- 100% of worlds: SEA hiring falls to #% of plan
- 98% of worlds: Tallgrass: service_push
- 98% of worlds: sales director cuts SEA effort to #%
- 94% of worlds: Harbor Ridge turns conditional

**`sea_aligned:hold`**: CEO responses: Accept Harbor Ridge: waive 50% of the surcharge for 4 accounts (30), Hold €1M of the budget as a US option (deploy only if tariffs end) (18), Accept Harbor Ridge: waive 50% of the surcharge for 1 accounts (8), Accept Harbor Ridge: waive 75% of the surcharge for 4 accounts (3)
- 100% of worlds: SEA hiring falls to #% of plan
- 98% of worlds: SEA local-content rule blocks #% of SEA growth
- 90% of worlds: # US orders now ship late (worst Hollinwick Poultry Processing, +#d)
- 84% of worlds: Harbor Ridge turns conditional
- 82% of worlds: SEA rival: service_push

**`sea_aligned:share`**: CEO responses: Accept Harbor Ridge: waive 100% of the surcharge for 4 accounts (56), Accept Harbor Ridge: waive 100% of the surcharge for 3 accounts (16), Hold €1M of the budget as a US option (deploy only if tariffs end) (16), Accept Harbor Ridge: waive 50% of the surcharge for 4 accounts (15)
- 100% of worlds: SEA local-content rule blocks #% of SEA growth
- 98% of worlds: Tallgrass: service_push
- 98% of worlds: SEA hiring falls to #% of plan
- 92% of worlds: Harbor Ridge turns resist
- 78% of worlds: Harbor Ridge turns conditional

**`sea_aligned:surcharge`**: CEO responses: Accept Harbor Ridge: waive 100% of the surcharge for 4 accounts (32), Accept Harbor Ridge: waive 50% of the surcharge for 4 accounts (27), Hold €1M of the budget as a US option (deploy only if tariffs end) (20), Accept Harbor Ridge: waive 100% of the surcharge for 3 accounts (16)
- 100% of worlds: SEA local-content rule blocks #% of SEA growth
- 100% of worlds: SEA hiring falls to #% of plan
- 98% of worlds: Tallgrass: service_push
- 96% of worlds: Harbor Ridge turns resist
- 84% of worlds: SEA rival: service_push

**`sea_aligned:targeted`**: CEO responses: Hold €1M of the budget as a US option (deploy only if tariffs end) (29), Accept Harbor Ridge: waive 50% of the surcharge for 7 accounts (27), Accept Harbor Ridge: waive 50% of the surcharge for 6 accounts (7), Accept Harbor Ridge: waive 50% of the surcharge for 4 accounts (6)
- 100% of worlds: SEA local-content rule blocks #% of SEA growth
- 100% of worlds: SEA hiring falls to #% of plan
- 96% of worlds: Tallgrass: service_push
- 92% of worlds: Harbor Ridge turns conditional
- 82% of worlds: SEA rival: service_push

**`split:hold`**: CEO responses: Realign the 2027 incentive plan with the spearhead market (50), Accept Harbor Ridge: waive 50% of the surcharge for 4 accounts (25), Accept Harbor Ridge: waive 100% of the surcharge for 4 accounts (9), Accept Harbor Ridge: waive 50% of the surcharge for 1 accounts (4)
- 100% of worlds: SEA hiring falls to #% of plan
- 98% of worlds: SEA local-content rule blocks #% of SEA growth
- 96% of worlds: sales director cuts SEA effort to #%
- 94% of worlds: # US orders now ship late (worst Hollinwick Poultry Processing, +#d)
- 80% of worlds: Harbor Ridge turns conditional

**`split:share`**: CEO responses: Accept Harbor Ridge: waive 100% of the surcharge for 4 accounts (44), Realign the 2027 incentive plan with the spearhead market (40), Accept Harbor Ridge: waive 100% of the surcharge for 3 accounts (15), Accept Harbor Ridge: waive 50% of the surcharge for 4 accounts (12)
- 100% of worlds: SEA hiring falls to #% of plan
- 98% of worlds: Harbor Ridge turns conditional
- 98% of worlds: sales director cuts SEA effort to #%
- 94% of worlds: SEA local-content rule blocks #% of SEA growth
- 94% of worlds: Tallgrass: service_push

**`split:surcharge`**: CEO responses: Accept Harbor Ridge: waive 50% of the surcharge for 4 accounts (50), Accept Harbor Ridge: waive 100% of the surcharge for 4 accounts (30), Realign the 2027 incentive plan with the spearhead market (20), Accept Harbor Ridge: waive 100% of the surcharge for 3 accounts (12)
- 100% of worlds: Tallgrass: service_push
- 100% of worlds: SEA hiring falls to #% of plan
- 100% of worlds: sales director cuts SEA effort to #%
- 98% of worlds: SEA local-content rule blocks #% of SEA growth
- 94% of worlds: Harbor Ridge turns conditional

**`split:targeted`**: CEO responses: Realign the 2027 incentive plan with the spearhead market (44), Accept Harbor Ridge: waive 50% of the surcharge for 7 accounts (29), Accept Harbor Ridge: waive 50% of the surcharge for 4 accounts (11), Accept Harbor Ridge: waive 50% of the surcharge for 1 accounts (8)
- 100% of worlds: SEA hiring falls to #% of plan
- 98% of worlds: Tallgrass: service_push
- 96% of worlds: SEA local-content rule blocks #% of SEA growth
- 94% of worlds: Harbor Ridge turns conditional
- 94% of worlds: sales director cuts SEA effort to #%

**`us:hold`**: CEO responses: Accept Harbor Ridge: waive 50% of the surcharge for 4 accounts (13), Accept Harbor Ridge: waive 100% of the surcharge for 4 accounts (5), Accept Harbor Ridge: waive 50% of the surcharge for 1 accounts (2), Accept Harbor Ridge and buy 34 h/wk Brno overtime (1)
- 100% of worlds: SEA hiring falls to #% of plan
- 100% of worlds: sales director cuts SEA effort to #%
- 92% of worlds: # US orders now ship late (worst Hollinwick Poultry Processing, +#d)
- 82% of worlds: Brno capacity falls to # h/wk
- 74% of worlds: Tallgrass: service_push

**`us:share`**: CEO responses: Accept Harbor Ridge: waive 100% of the surcharge for 4 accounts (47), Accept Harbor Ridge: waive 50% of the surcharge for 4 accounts (24), Accept Harbor Ridge: waive 100% of the surcharge for 3 accounts (18), Accept Harbor Ridge: waive 100% of the surcharge for 1 accounts (9)
- 100% of worlds: SEA hiring falls to #% of plan
- 100% of worlds: Harbor Ridge turns conditional
- 100% of worlds: sales director cuts SEA effort to #%
- 98% of worlds: Tallgrass: service_push
- 72% of worlds: Brno capacity falls to # h/wk

**`us:surcharge`**: CEO responses: Accept Harbor Ridge: waive 50% of the surcharge for 4 accounts (41), Accept Harbor Ridge: waive 100% of the surcharge for 4 accounts (29), Accept Harbor Ridge: waive 50% of the surcharge for 3 accounts (11), Accept Harbor Ridge: waive 100% of the surcharge for 3 accounts (10)
- 100% of worlds: Tallgrass: service_push
- 100% of worlds: SEA hiring falls to #% of plan
- 100% of worlds: sales director cuts SEA effort to #%
- 90% of worlds: Harbor Ridge turns conditional
- 68% of worlds: Harbor Ridge turns resist

**`us:targeted`**: CEO responses: Accept Harbor Ridge: waive 50% of the surcharge for 7 accounts (14), Accept Harbor Ridge: waive 50% of the surcharge for 4 accounts (8), Accept Harbor Ridge: waive 50% of the surcharge for 1 accounts (6), Accept Harbor Ridge: waive 100% of the surcharge for 1 accounts (6)
- 100% of worlds: SEA hiring falls to #% of plan
- 100% of worlds: sales director cuts SEA effort to #%
- 98% of worlds: Harbor Ridge turns conditional
- 96% of worlds: Tallgrass: service_push
- 66% of worlds: Brno capacity falls to # h/wk

