# Audit: Sat 28 Nov, ~14:20

A full pass over the roadmap (including stretch goals), the code, the docs and the pitch claims.

## Fixed in this audit
| Hole | Found by | Fix |
|---|---|---|
| The pitch's opening line ("the register bets the tariff stays low *and* high") was hand-found and not computed; the "cross-decision conflict check" on the roadmap was never built | us | `world.assumption_conflicts()`: a register-wide scan of holding ranges; new issue `register-bets-both-ways` |
| The €6M spearhead is labelled "reversible" (impact high): a planted trap we missed | the plain-prompt baseline | new issue `spearhead-reversibility` |
| Duty ignored customer delays: an order delayed past 1 Feb still paid 15% after a tariff deal (the behaviour our AI customers showed) | Hydrogen (verified) | `econ.effective_ship_date()`; customers now see their shifted ship date |
| After realignment, the AI CEO's prompt still showed the *unaligned* announcement | Hydrogen (verified) | the CEO gets the same text as the actors |
| `/chat` returned 500 on a malformed date | Hydrogen (verified) | guarded |
| Held-out check: "singapore" could falsely credit the code with finding H2 | Hydrogen (verified) | matches the injected text only |
| Long prompts: hidden reasoning used the whole output budget, so the reply was empty, and the engine would silently use the rule-based policy | us (cost $1.19) | `llm.py` retries once with reasoning off; the engine warns loudly. 741/741 past live replies were real |
| Pitch: "14% → 33–40%" (a cherry-picked baseline), "35/35 checks", no validation results | us | corrected; backtest + baseline + cross-model added |

**Hydrogen claims that were wrong:**
- `/api/state` uses a 0.5 holiday factor: no, the default is 0.576 (it matches the data).
- "4/11 customer revolt": the data shows only 4 protection requests.
- Tampere engineering drain: no data supports it.
- Merge into `master`: the user said no.

## Roadmap status
| Item | Status |
|---|---|
| Engine, 18 actors, information boundaries, LLM CEO, shocks, grounding | done |
| Live runs + seeded experiment | done ($0.55) |
| Distance to failure (breakplan, Abdo) | done; Abdo's newer `--priors` version conflicts with ours (not merged) |
| Branch recognition watcher + blind spot | done, live |
| Backtest 2025 surcharge | done ($0.05) |
| Baseline + held-out | done on Haiku ($0.48); Qwen run pending (Abdo) |
| Step 6 matrix, war-room brief, replay | done, live |
| FX check | done |
| **Fresh-eyes pass in the product** (from the baseline) | **missing**: a cached plain review of the *clean* data, shown next to the code's issues (~$0.08, one call) |
| **Atenos-format export** (proposed register rows) | **missing on the web**: breakplan can write `instruments_generated.csv`, but no judge sees it. The pitch claims it |
| **Per-executive pre-reads** | **missing**: the pitch describes them. A code-only version per person in `people.csv` is free |
| 3-seat executive table (CEO/CFO/COO) | missing (engine change, plus credit for a live demo) |
| "Unpriced reactions" log | missing (stretch) |
| Judge seat on the web (play Harbor Ridge) | CLI only (stretch) |
| Grounding ≥99% | 98.1–98.2% (stretch) |
| Use Abdo's 148-world priors in our model | pending: his numbers are in his UPDATES.md (raw logs not shared). Cite them labelled; don't merge his branch |
| Eevo | skipped (stretch) |
| `graphify --update` | stale |
| **Write-up on the platform, demo script, 2 rehearsals, backup video, pick Atenos on the hub** | **not started: this is what gets judged** |

## Remaining risks a judge could poke
- **The offline euro values rest on invented share-gain rates.** Mitigation: present ratios and robustness, not euros (the UI already says "read the ranking").
- **The AI regulator is model-dependent** (Haiku 0/39, Qwen 98%): present it as a decision point.
- **Small samples:** backtest 5 seeds, baseline 3 seeds, held-out 4 items. Say "direction", not "rate".
- **The judge is the same model family** as the reviewers.
- **The demo depends on the live Maritime URL.** Have a local fallback (`py -3 rehearsal\web.py`) and screenshots.

## Alignment with how Atenos will judge
Atenos sets its own criteria and hasn't published them, so the brief's own words are the best proxy. Each line points to where we answer it.

| The brief asks for | Where we answer it | Status |
|---|---|---|
| "How others, **outside and inside** the company, will respond" | 18 actors incl. inside ones (sales director, SEA team, Brno, AI CEO) with information boundaries; `/replay` | strong |
| The 6-step loop (move → reactions → world update → company response → next round with surprises → compare) | engine rounds + shocks + AI CEO; Step 6 matrix "how to strengthen each" | strong |
| **Plans** | Step 6 option matrix | done |
| **Contingencies** | "pre-agree" levers per breaking set; watcher's pre-agreed responses | done |
| **Decision points** | dated decision points with owners (dashboard), plus triggers from the register's thresholds | **added in this audit** |
| **Risks** | 20 computed issues, failure chains, distance to failure | strong |
| **Signals to watch** | watcher + branch recognition + blind spot; proposed instruments | strong |
| Expose weaknesses, **interactions** and **opportunities** | weaknesses: issues; interactions: register-bets-both-ways, rebate drain, Brno shared by US/EU; **opportunities panel** | **opportunities added in this audit** |
| "Not to predict the future" | distance to failure, coverage; nothing claims a forecast; backtest scores direction | strong |
| A leadership team of 5–8, partial info, 1–2 meetings | war-room brief; **one pre-read per executive (6 in the data)** | **pre-reads added in this audit** |
| Fits Atenos's product (their register schema) | **proposed rows in their `assumptions.csv` / `instruments.csv` format** (`/register`, CSV download) | **added in this audit** |
| Trust (implied) | tests, grounding, backtest, baseline, held-out, honest misses | strong, and rare in a hackathon |
| Presentation (implied) | demo script, platform write-up, rehearsal, backup | **not started: top priority** |

**Still weak against the brief:**
- **"Partial information":** we show what's unmonitored, but not "what you don't know". A "missing signals" list (the plain baseline produced one) would help.
- **The leadership team is a single AI CEO,** not a 5–8 person table.

