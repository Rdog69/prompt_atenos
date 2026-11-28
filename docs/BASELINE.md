# Baseline: does the tool find more than a plain prompt? (+ held-out anomalies)

## Setup

The code is in `rehearsal/baseline.py` and `rehearsal/heldout.py`.

The data is a copy of the Vireon data with 4 injected anomalies that no code here was written for:
- H1: US states draft domestic-content rules for water-utility pumps;
- H2: Singapore attrition to the rival (26 → 21);
- H3: Harbor Ridge adds Bramwell's competing pumps;
- H4: Brno assembly bay closed 7-18 Dec.

Two reviewers get the same model (Haiku 5.5, reasoning off for both), the same question and the same raw data (README plus all 31 CSVs, about 126k tokens). The plain reviewer gets only the data. The tool reviewer also gets our computed analysis: issues, watcher and rehearsed branches, and unmonitored assumptions.

The tool result depends on those conditions: the tool reviewer is handed our precomputed findings, and the combined score adds a separate fresh-eyes pass. It shows the value of the computed analysis on this case, not a general recall rate.

A strict LLM judge (Haiku 5.5) matches findings to P1-P18 (the issues our code computes) and to H1-H4. 3 seeds, $0.48.

## Result

| Reviewer | Planted P1-P18 (judge) | Keyword scorer (lenient) | Held-out H1-H4 | Findings |
|---|---|---|---|---|
| plain prompt | **7.7** [6-9] | 15.3 | **3.7** [3-4] | 25 |
| tool-augmented | 15.0 [14-16] (handed to it) | 17.7 | **2.7** [2-3] | 23 |
| **tool + fresh-eyes (union)** | **15-16 in every seed** | | **4 of 4 in every seed** | |

The plain prompt never found these planted issues in any of the 3 seeds:

| | Issue |
|---|---|
| P6 | the rebate drains the same budget |
| P7 | absolute vs percent growth |
| P9 | US price losses are pumps, not separators |
| P10 | protection customers renew in December |
| P14 | US field service shrinking |
| P16 | the SEA rival is already established |
| P18 | tariffs ending weakens the SEA case |

Each one needs a join or arithmetic across files, which is what the code does. The plain prompt does find the issues visible on the page: the Brno tripwire, the incentive plan, overdue follow-ups and the renewal tripwire.

Handing the model our analysis made it worse at spotting new anomalies (3.7 → 2.7 of 4), because it anchors on what it was given. So the product runs both: our computed analysis plus a separate fresh-eyes pass. Together they cover 15-16 of 18 planted issues and 4 of 4 new ones in every seed.

The fresh-eyes pass also found a valid issue our list missed: `decisions.csv` labels the €6M spearhead "reversible" despite its "high" impact. The code now computes it as issue `spearhead-reversibility`. The same audit added `register-bets-both-ways`, the cross-decision conflict the pitch opens with, which had been found by hand: `tariff-rate` holds below 10% while `us-duty-rate` holds at 12% or more.

## Hand-check and caveats

- I checked the judge by hand on the plain seed-0 answer, and all 13 of its matches are correct.
- The unmatched plain findings in seed 0 include valid new points (the "reversible" label; tripwires not coordinated across decisions) and reasonable but generic ones (data gaps, missing signals). None is clearly false, but the judge can't see the data, so false alarms are not measured.
- The judge is the same model family as the reviewers. A stronger judge (Sonnet) or a second model (Qwen on Roihu) would remove that bias.
- The tool reviewer was handed P1-P18 and still reported only 15 of them, so it doesn't simply copy its input.
- 3 seeds and 4 held-out anomalies is a small sample. Read it as a direction; the numbers are not rates.
- Two earlier attempts failed because hidden reasoning used the whole output budget on the 126k-token prompt ($1.19 wasted). `llm.py` now retries such replies once with reasoning off, and the engine warns if any actor falls back to the rule-based policy. None has: all 741 live replies so far came from the LLM.
