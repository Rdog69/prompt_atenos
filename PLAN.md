# Atenos challenge: build plan (team Mi Bomba)

**Challenge:** "See the response before you move". How might AI help a leadership team find out how others, outside and inside the company, will respond to a strategic move before they commit to it?
**Deadline:** hub submission **Sun 29 Nov 15:00** (strict). Demos from 15:10, 5–10 min each.
**Atenos judges' criteria:** not published. So we aim at what the brief stresses: expose *weaknesses, interactions and opportunities that would otherwise stay invisible*, over *several rounds*, from *many perspectives*, with outputs of *plans, contingencies, decision points, risks, signals to watch*.

---

## 0. One-paragraph pitch

**Vireon War Room** rehearses a strategic move before the leadership team commits to it. A code-based world model holds Vireon's real numbers: margins, tariffs, Brno hours, renewals, pipeline. LLM actors push back over several rounds with counteroffers and surprise shocks: Harbor Ridge, US rivals, the Southeast Asia rival, key customers, Brno fitters, the sales team, US trade policy. Thousands of rollouts run on CSC Roihu. The output is what Atenos itself works in: decisions, the assumptions under them, instruments, thresholds and tripwires, plus a comparison of the alternatives. **Proof:** on the Vireon case it catches N of 18 planted problems, against M for a plain "here's the data, what do you think?" prompt.

---

## 1. What we were given (inventory)

| Item | What's in it | Use |
|---|---|---|
| `Atenos-challenge-brief.pdf` | Question, the "effects that compound" examples, the 6-step Strategic Response Simulation framework | Our architecture follows the 6 steps one to one |
| `Vireon-case-background.pdf` | Company profile, markets table, **spearhead proposal** (€6M to SEA), budget split, "what would need to be true", 3 indicators, **US tariff brief** (5→15%, 11 orders €6.2M, margin 31→18%, 4 customers ask price protection), current decisions table | The two moves we test |
| `vireon-data/` (31 CSVs + README) | 24 months of mock data, Dec 2024 to Nov 2026. "Today" = **2026-11-23** | World model + answer key |
| README note | "Events after 2026-11-23 that the demo scripts for its time leap (**a tariff deal in January 2027, tariffs ending in February 2027**) are left out" | Atenos's own demo has a time leap where tariffs end. Our sim must contain that branch. |

**The data uses Atenos's own product model** (this is the strongest hint about what the judges value):
`decisions` → `assumptions` (load-bearing, owner) → `instruments` (question, source, cadence, holding/weakened/not_holding thresholds, revisit_when) → `instrument_readings` → `tripwire` status, plus `meetings` and `follow_ups`.
**Our output must speak this format**: new assumptions, new instruments with thresholds, and tripwires, written back as rows they would recognise.

### Key facts (from the CSVs)
- Revenue Dec 2025 to Nov 2026: **€526.7M**. Europe ≈ €418M, **US ≈ €76M** (falling: €77.9M in 2025 → €68.0M Jan–Nov 2026), **SEA ≈ €32M** (flat).
- US gross margin: dosing pumps 22.8%, process pumps 18.8%, separators 33.4% (before the 15% hit), **service 45.3% (€17.9M)**. Europe pumps ≈ 36%.
- Market (2026E): **US dosing €1,695M, +5.8%**, Vireon share 1.7% (falling from 2.0%). **SEA €458M, +10.4%**, Vireon share 2.9% (flat).
- US: Harbor Ridge sells everything and takes a 23% commission plus a 3% growth rebate "paid from the international growth budget". Vireon invoices delivered duty paid, so a 10-point tariff costs 13 points of margin.
- US pipeline (430 deals): losses are Price 89, Incumbent 49, Lead time 39, No decision 35, Technical fit 23. Price losses are 52 dosing pumps, 31 process pumps, **6 separators**. Rivals: Tallgrass, Keelson, Bramwell (about equal). Tallgrass opened a 2nd US plant with **8-week lead times** (May 2026).
- Tariff-end prediction market: 50% (May 2025) → 23–31% → **27% today**.
- US field service: **hiring freeze since Oct 2025**, engineers 31 → 27.
- Brno: 26 → 24 fitters. US hours 480 → 410 → **372, 368, 376 (plan)**. Overtime rising. **Other-order hours fell from ~1,030/wk to ~550/wk** once US work moved in.

---

## 2. The answer key: planted problems (= our eval set)

Each item gets a stable ID, the evidence (file + rows) and a severity. **The eval counts how many each system surfaces.** Confidence: ✅ verified in data, 🔶 inferred, needs a check.

| ID | Problem | Evidence | |
|---|---|---|---|
| P1 | **Brno tripwire has already fired but is shown as "Armed / holding"** | `brno_assembly_hours_weekly.csv`: 372 (11-09), 368 (11-16), 376 plan (11-23) < 400; `decisions.csv` and `assumptions.csv` still say holding/410 | ✅ |
| P2 | **2027 incentive plan pulls against the SEA strategy** (sales director bonus 60% US, 1.5× accelerator North America only, SEA new hires no commission for 6 months, exec LTI counts Americas only, "SEA does not count") | `incentive_plan_2027.csv` | ✅ |
| P3 | **Incentive plan is dated December 2026 (future info, not yet signed)**. It's still a lever and can be changed before signing; it's only "reviewed each December" | README + `incentive_plan_2027.csv` (Review row) | ✅ |
| P4 | **The Harbor Ridge rebate is paid from the international growth budget**: if US volume recovers, the €6M SEA budget pays the US distributor | `incentive_plan_2027.csv`, `company_profile.csv` | ✅ |
| P5 | **Absolute vs % growth**: SEA +€43M/yr market growth vs US +€93M/yr; Vireon US revenue is 2× SEA | `dosing_pump_market_annual.csv` | ✅ |
| P6 | **Lost-on-price reading of 30% is one noisy month** (10 deals); trailing 12 months is 43%, November MTD 42.9%. The "weakened" reading is misleading | `us_lost_deals_price_share_monthly.csv`, `instrument_readings.csv` | ✅ |
| P7 | **Two of the four price-protection customers have service renewals due in December** (Brindlemoor €108k due 12-04, Rushholt €183k due 12-20). A surcharge risks the service contracts too | `us_separator_orders_open.csv` × `us_service_contract_renewals.csv` | ✅ |
| P8 | **The tariff-response decision has been open since 26 Oct**, the tariff hit on 1 Nov, and the first order (Juniper Reach, asking for price protection) **ships 30 Nov** | `events_log.csv`, `us_separator_orders_open.csv` | ✅ |
| P9 | **Service-renewal tripwire fired (84% < 90%) with no action**. The Q4 lapse is already 1 + 1 in negotiation, and "discount then lapse" is a growing pattern (1 in Q1, 3 in Q3, 2 in Q4) | `us_service_*`, `decisions.csv` | ✅ |
| P10 | **Follow-ups overdue**: both "in progress" past due dates (10-25, 10-28) as of 11-23 | `follow_ups.csv` | ✅ |
| P11 | **Unmonitored load-bearing assumptions**: `sea-demand` and `one-market-focus` have no owner and no instrument; all 3 instruments watch the US side | `assumptions.csv`, `instruments.csv` | ✅ |
| P12 | **Brno capacity vs delivery promise**: 11 orders need 8,120 planned hours by 26 Mar; at ~370 h/wk with a Christmas dip there is ≈ 6,400 h of capacity, plus work already done on 2601–2604. Tight to infeasible; late orders become lead-time losses (Tallgrass at 8 weeks) | `us_separator_orders_open.csv`, `brno_*` | 🔶 compute exactly |
| P13 | **Brno US work starved European separator orders** (other-order hours roughly halved). This is the brief's "operations" example | `brno_assembly_hours_weekly.csv` | 🔶 check EU separator revenue / lead time |
| P14 | **US service capacity shrinking under a hiring freeze** while service is the 45%-margin line, and lapses cite "switched to a local service provider" | `headcount_monthly.csv`, `us_service_contract_renewals.csv` | ✅ |
| P15 | **Tariff-end branch (27% today) flips the SEA case**: the proposal's own tripwire (<5% duty, >70% odds), and Atenos's demo time leap has tariffs ending Feb 2027 | instruments + README | ✅ |
| P16 | **SEA rival already in the target city**: a regional pump maker opened a service centre in Ho Chi Minh City (Feb 2026), where €2.5M of hiring is aimed; SEA losses are often "incumbent relationship" | `events_log.csv`, `deals_closed_monthly.csv` | ✅ |
| P17 | **Price problem is pumps, not separators**: only 6 of 89 price losses are separators. A separator surcharge hits the line that *wasn't* losing on price | `us_pipeline_deals.csv` | ✅ |
| P18 | **US share erosion predates the 2026 tariffs**: share 2.0 → 1.7%, revenue down ~13%; the pump surcharge has been 12% since Oct 2025 | market + revenue files | ✅ |
| (opt) | EUR/USD moved 1.056 → 1.157 → 1.117; translation hits US revenue in EUR | `fx_usd_eur_ecb.csv` (only real data) | 🔶 |

**Task now:** turn this into `eval/answer_key.yaml` (id, one-line claim, evidence, keywords, severity).

---

## 3. The moves we test

Two linked decision sets from the case (the brief says "you can also bring your own company", but Vireon is enough):

**A. Spearhead 2027 (€6M):**
- A1 SEA spearhead (the proposal)
- A2 US spearhead (e.g. US final assembly, own sales office, Harbor Ridge renegotiation)
- A3 Split / staged: SEA now plus a US option triggered by a tripwire
- A4 (generated) whatever the CEO agent proposes after round 2

**B. US tariff response (open since 26 Oct):**
- B1 Hold list prices (absorb, margin 31 → 18%)
- B2 Surcharge (protect margin, risk 4 price-protection customers and their service contracts)
- B3 Bring US final assembly forward

Combinations of A × B = the scenario tree. The demo shows A1 vs A3 (and B1 vs B2) side by side.

---

## 4. Architecture (maps to Atenos's 6 steps)

```
 CSVs ──► World model (Python, deterministic) ◄── state updates ──┐
              │  KPIs: revenue/margin by market×line, Brno hrs,   │
              │  renewals, pipeline win/loss, budget, cash, share │
              ▼                                                   │
 1. Choose move ──► 2. Actors react (LLM, parallel) ──► 3. Update world (code applies
                     each returns a structured           effects; LLM proposes, code
                     action + counteroffer + reason      decides numbers)
                          ▲                                       │
 5. Next round: shock      │                                       ▼
    generator injects ─────┴──────────── 4. Company responds: "CEO chair" LLM
    surprises (seeded)                     sees KPIs + reactions, picks a response
 after N rounds (3–4 quarters of 2027)
 6. Compare: all rollouts × moves ─► Reporter LLM ─► outputs in Atenos format:
    decisions, new assumptions, instruments + thresholds, tripwires, contingencies,
    decision points, risks, signals to watch (+ which CSV/source to read)
```

### 4.1 World model (code, not LLM) – **Frank, in progress**
- Loads all CSVs into a `WorldState` at 2026-11-23.
- Quarterly step function. Explicit, readable equations, e.g.:
  - US margin = f(list, surcharge, duty, 23% commission, cost); P&L by market × line.
  - US win rate responds to price gap vs rivals (calibrated from the pipeline: price-loss share vs surcharge).
  - Brno: hours available = fitters × hours − absence + overtime; orders late if cumulative hours < planned → late orders ⇒ lead-time losses + price-protection asks.
  - Service: renewal probability falls with discount requests, surcharges on the same customer and field-engineer coverage.
  - SEA: revenue = base × market growth × share change (share change from budget lines with lag; hiring ramp 6 months, no commission → attrition risk).
  - Budget ledger: €6M minus spend minus **Harbor Ridge rebate** (P4).
- **Rule:** LLMs never invent numbers. They choose *actions* from a menu plus free-text reasoning. Code turns actions into numeric effects with seeded randomness, so results are traceable and reproducible.

### 4.2 Actors (LLM agents)
Each has: identity, goals, private info, levers (action menu), memory of past rounds, and a view of the *public* world state only.

| Actor | Goal | Levers (example actions) | Grounding |
|---|---|---|---|
| Harbor Ridge (US distributor) | Max commission + rebate | demand better terms, push rival lines, cut Vireon effort, accept/deny surcharge pass-through | 23% + 3% rebate, volumes |
| Tallgrass / Keelson / Bramwell | Take share | match/undercut price, lead-time offers, target lapsed service accounts | pipeline losses, 8-wk lead time |
| SEA regional rival | Defend home | price cut, service-centre expansion, poach Vireon hires | HCMC service centre |
| Key US customers (4 price-protection + renewals due) | Lower cost, reliability | accept, ask protection, delay, switch, lapse service | orders + renewals |
| SEA utilities / food processors | Value + local support | pilot, tender, demand local content | SEA customers |
| US trade policy / regulator | Exogenous | tariff deal, tariffs end, new rules | prediction market odds |
| SEA regulator | Local content | local-assembly requirement (e.g. Indonesia) | tariff table |
| Brno fitters / ops (inside) | Workload, pay | overtime refusal, resignations, request hires | headcount, hours |
| Sales team (inside) | Their bonus | chase US/NA (1.5×), neglect SEA, discount to hit volume | incentive plan |
| Singapore team / new hires (inside) | Earn a living | quit in the no-commission period | incentive plan |
| CFO / COO agents (inside, optional) | Their owned assumptions | flag tripwires, push back | `people.csv` ownership |

### 4.3 CEO chair (company response)
An LLM playing Elina Kallio (CEO) with the leadership team's info. It sees the KPI dashboard and the actors' moves, and picks a response from the menu (or proposes a new one, which code maps to the nearest effects). This is where counteroffers get answered ("Harbor Ridge wants 26% → we offer X").

### 4.4 Shocks (step 5)
Seeded library, sampled per rollout, each with a probability grounded in the data:
tariff deal (Jan 2027) / tariffs end (Feb 2027) at ~27–31%; third Brno fitter leaves; Tallgrass price cut; Harbor Ridge signs a rival line; SEA rival price war; key SEA hire poached; a big US customer cascade (one switches, others follow); EUR/USD swing; SEA local-content rule.

### 4.5 Compare + report (step 6)
- Aggregate across rollouts: distribution of 2027 revenue / margin / €6M ROI per move; **which chains of events cause the worst outcomes** (e.g. "surcharge → Rushholt lapses service → Harbor Ridge pushes rivals") with frequencies.
- Reporter LLM writes the leadership brief: per move, what breaks it, contingencies, decision points with dates, and **new instruments + tripwires in the CSV format** (`assumptions.csv` / `instruments.csv` rows we generate).
- Every claim cites a run ID or a data row (interpretability, no black box).

---

## 5. Models and compute

| Part | Where | Model |
|---|---|---|
| Actors, bulk rollouts | **CSC Roihu**, vLLM (OpenAI-compatible API) | strong open-weight 70–120B (Llama 3.3 70B / gpt-oss-120b / large Qwen3; pick what loads fastest) |
| CEO chair + reporter (demo runs), eval baseline | OpenRouter | Claude Opus 5.5 (or Sonnet 5.5) |
| Live demo hosting | Maritime (optional side prize) | API models |

- One client wrapper: `base_url` + `model` from config, so Roihu and OpenRouter swap without code changes.
- Roihu run sizing: ~6 moves × ~500 rollouts × 4 rounds × ~12 actors ≈ 150k LLM calls. Fine overnight with vLLM batching.
- **Fallback:** if Roihu isn't serving by Sat 20:00, run ~50 rollouts per move on Haiku 5.5 via OpenRouter (≈ $0.02/run).

---

## 6. Evaluation (our "accuracy" number)

1. **Baseline:** the same strong model gets the case PDF + CSV summaries + "What should the leadership team watch out for?" (and a second baseline: a single-shot "red team this plan" prompt).
2. **Ours:** the full simulation output report.
3. **Scoring:** for each P-ID, did the output surface it, with the right evidence? Use an LLM grader with the answer key and a strict rubric, then **hand-check** every grade (18 items × few systems, so it's doable).
4. Report: catch rate (ours vs baselines), plus **novel valid findings** that aren't in our key (hand-verified), plus **false alarms** (claims contradicted by the data).
5. Bonus: stability. The share of rollouts in which each issue shows up (did the sim *reliably* expose it, or was it luck?).

Caveat to state openly: we wrote the answer key ourselves, so we grade on the issues we found by reading the data, and Atenos can re-check them.

---

## 7. Demo (5–10 min) and write-up

**Demo script**
1. (30 s) Problem: leadership teams rehearse once, from few perspectives. Vireon is about to put €6M into SEA and has an open tariff decision.
2. (60 s) Pick the move "SEA spearhead + hold US prices". Show the actors.
3. (2 min) Watch one rollout: Harbor Ridge counteroffer → CEO response → Brno shock → Rushholt lapses service.
4. (2 min) The aggregate: outcome distributions for A1 vs A3, the top failure chains with frequencies.
5. (1 min) The output: new tripwires in Atenos's own decision/assumption/instrument format, plus decision points with dates.
6. (1 min) Proof: catches X/18 planted issues vs Y/18 for a plain prompt. Point to P1 (the tripwire that has already fired) and P2 (the incentives that pull against the plan).
7. (30 s) What's next.

**Hub write-up** (problem → what we built → how it works / what's AI → what's next) with a screenshot cover and a link to the live demo or a video. Mention Roihu + Maritime.

**Frontend:** a single clean page (Streamlit, or a static HTML report generated from the run). It's a *leadership* tool, so the brief matters more than a dashboard.

---

## 8. Timeline (Europe/Helsinki) and owners

| When | Frank | Abderahim | Checkpoint |
|---|---|---|---|
| Sat → 14:00 | World model v0 (load CSVs, state, KPIs) | Repo skeleton, LLM client wrapper, `.env`; **submit Roihu vLLM job** (model download is slow) | data in `data/vireon/` |
| 14:00–18:00 | Step function for US P&L, Brno, service, SEA, budget | `eval/answer_key.yaml`; run **baselines now** (gives the first number); verify P12/P13 | **Pick Atenos on hub by 18:00** |
| 18:00–22:00 | Round loop: actors → update → CEO → shock | Actor + CEO prompts, action menus (JSON schemas) | **22:00: one full rollout end to end** |
| 22:00–01:00 | Compare/aggregate | Reporter → Atenos-format output; launch **overnight Roihu batch** | batch running |
| Sun 08:00–11:00 | Fix what the batch broke; failure-chain mining | Score eval (ours vs baselines), hand-check | **11:00: numbers frozen** |
| 11:00–13:30 | Demo UI / report page | Write-up draft on hub (`update_project`, saved, not submitted), screenshots | |
| 13:30–14:30 | Rehearse demo twice, record backup video | Final write-up, cover image (upload on website) | |
| 14:30 | | **Mark submitted** (only when we both say so) | buffer 30 min |

**Cut lines if late:** drop inside actors except Sales + Brno → drop the Monte Carlo (show 20 runs) → drop the UI (show the generated report). **Never cut:** the eval number and the Atenos-format output.

---

## 9. Risks

| Risk | Mitigation |
|---|---|
| LLM actors produce generic mush | Action menus + private info + forced structured output; the world model keeps numbers honest |
| LLM invents numbers | Numbers only come from code; prompts say "cite rows" |
| Roihu queue / setup slow | Submit the job first thing; OpenRouter fallback |
| Over-engineering, nothing demo-able | Milestone at 22:00 Sat; cut lines above |
| Eval looks self-serving | Publish the answer key with evidence, include baselines and false alarms |
| Merge conflicts | Frank owns `sim/`, Abderahim owns `eval/`, `llm/`, `report/`; pull before work, small commits |
| Keys leaked | `.env` only (gitignored) |

---

## 10. Open questions

1. Which open model on Roihu (what's cached / fastest to load)? CSC project ID?
2. Does the OpenRouter credit exist yet (`get_my_credits`)?
3. Streamlit vs static HTML report for the demo?
4. Ask Atenos at the venue: what would they want a leadership team to *do* with the output? (They have a mentor slot / partner booth? Check the schedule.)
