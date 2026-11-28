# Baseline: does the tool find more than a plain prompt? (+ held-out anomalies)

**Setup** (`rehearsal/baseline.py`, `rehearsal/heldout.py`):
- **Data:** a copy of the Vireon data with **4 injected anomalies no code here was written for**:
  - H1: US states draft domestic-content rules for water-utility pumps;
  - H2: Singapore attrition to the rival (26 → 21);
  - H3: Harbor Ridge adds Bramwell's competing pumps;
  - H4: Brno assembly bay closed 7–18 Dec.
- **Reviewers:** two, with the same model (Haiku 5.5, reasoning off for both), the same question and the same raw data (README + all 31 CSVs, about 126k tokens).
  - **plain:** the data only.
  - **tool:** the data plus our computed analysis (issues, watcher + rehearsed branches, unmonitored assumptions).
- **Judge:** a strict LLM judge (Haiku 5.5) matches findings to P1–P18 (the issues our code computes) and H1–H4.
- **Seeds:** 3. **Cost:** $0.48.

## Result

| Reviewer | Planted P1–P18 (judge) | Keyword scorer (lenient) | Held-out H1–H4 | Findings |
|---|---|---|---|---|
| plain prompt | **7.7** [6–9] | 15.3 | **3.7** [3–4] | 25 |
| tool-augmented | 15.0 [14–16] (handed to it) | 17.7 | **2.7** [2–3] | 23 |
| **tool + fresh-eyes (union)** | **15–16 in every seed** | | **4 of 4 in every seed** | |

**What it means:**

1. **The code finds what a plain LLM can't compute.** These planted issues were never found by the plain prompt in any of 3 seeds:

   | | Issue |
   |---|---|
   | P6 | the rebate drains the same budget |
   | P7 | absolute vs percent growth |
   | P9 | US price losses are pumps, not separators |
   | P10 | protection customers renew in December |
   | P14 | US field service shrinking |
   | P16 | the SEA rival is already established |
   | P18 | tariffs ending weakens the SEA case |

   All of them need joins or arithmetic across files. The plain prompt does find the "visible" ones (the Brno tripwire, the incentive plan, overdue follow-ups, the renewal tripwire).
2. **Handing the model our analysis makes it worse at spotting new anomalies** (3.7 → 2.7 of 4): it anchors on what it was given. So the product runs both, our computed analysis plus a separate fresh-eyes pass. Together they cover 15–16 of 18 planted issues and 4 of 4 new ones in every seed.
3. **The fresh-eyes pass also found a valid planted issue our list missed:** the €6M spearhead is labelled "reversible" in `decisions.csv` despite "high" impact. It is now computed (issue `spearhead-reversibility`).

   The same audit added `register-bets-both-ways`, the cross-decision conflict our pitch opens with. It was hand-found before and is now computed: `tariff-rate` holds below 10% while `us-duty-rate` holds at 12% or more.

## Hand-check and caveats
- **Judge checked by hand:** on the plain seed-0 answer, all 13 matches are correct.
- **Unmatched plain findings** (seed 0): a mix of
  - valid new points (the "reversible" label; tripwires not coordinated across decisions);
  - reasonable but generic points (data gaps; missing signals);
  - none clearly false, but the judge can't see the data, so false alarms are not measured.
- **Judge bias:** the judge is the same model family as the reviewers. A stronger judge (Sonnet) or a second model (Qwen on Roihu) would harden this.
- **"By construction":** the tool reviewer was handed P1–P18 and still reported only 15 of them, so it doesn't simply copy its input.
- **Sample size:** 3 seeds and 4 held-out anomalies is small; read it as direction, not a rate.
- **What it cost to get here:**
  - two earlier attempts failed: hidden reasoning used the whole output budget on the 126k-token prompt ($1.19 wasted);
  - `llm.py` now retries such replies once with reasoning off, and the engine warns loudly if any actor ever falls back to the rule-based policy (it never has: 741 of 741 live replies so far were LLM replies).
