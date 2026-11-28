# Blind test: a second company we had never seen

Astra (an outside reviewer) wrote a fictional company, **Linden Quay** (subscription software for small service businesses), in Atenos's register format plus an `economics.json`, hid problems in it, and gave the answer key only to Frank. We ran the tool without opening the key. Files: `rehearsal/companies/linden_quay/`.

What ran, all generic (no Linden Quay or Vireon code):
- `register_check.py`: deterministic rules on the seven register files;
- one fresh-eyes LLM read of the same files (Claude Haiku 5.5, $0.004);
- `company.py` on `economics.json`: value if nobody reacts, things that must go wrong, breaks in sampled worlds, what would have to be true.

During the run, three bugs in the new checker showed up in its own output and were fixed before scoring: it paired a tripwire with the wrong instrument, read "within 30 days" as the threshold, and flagged a meeting for follow-ups agreed after it. No rule was changed after seeing the answer key.

## Our findings (written and committed before opening the answer key)

| # | Finding | Found by |
|---|---|---|
| R1 | **The December implementation pool is double-booked**: renewals claim 180 hours and the partner launch 160, from one pool of 280 net productive hours. | rules + LLM |
| R2 | **The annual-prepayment tripwire has fired** (refunds 9% against a trigger of 8%), but the decision still says "Armed: 4.5 percent on 2026-11-16". | rules + LLM |
| R3 | **Team cancellations read 6% (weakened)**, but the assumption still says holding. | rules |
| R4 | **The regional-hosting gate on 24 Nov can't be met**: approval needs a signed restore acceptance report that's due 26 Nov, and the cutover is planned for 25 Nov. | rules + LLM |
| R5 | **The load-bearing regional deletion assumption has no instrument.** | rules + LLM |
| R6 | **The support-resolution figure changed definition**: the latest "96 of 100 retained requests" excludes 30 reopened requests, while the assumption counts every entering request. On that definition it's about 74% (96 of 130), below the 80% not-holding line, and the automation expansion rests on it. | LLM |
| R7 | **Five tripwires are looser than their assumptions**: each decision only reopens in its not-holding band, so weakened readings pass silently (team pricing, partner launch, support automation, annual prepayment, regional hosting). | rules |
| R8 | **The partner handbook is overdue** (due 20 Nov, in progress), and it's meant to come before partner training. | rules |
| R9 | Two high-impact decisions are labelled reversible (team pricing, regional hosting). | rules (low) |
| E1 | **Recovering the migration cost from Alder is a trap**: a 5% surcharge recovers about €10k and puts Alder's €250k-a-year subscription at risk; one reaction breaks the plan, in 45% of sampled worlds. | economics |
| E2 | **The regional plan breaks on one event** (buyer assurance reviews), in 27% of sampled worlds. | economics |
| E3 | **On the config's own rates the regional bet doesn't pay**: each 1M in the Nordics wins 1.5× the share points of the UK but would need 1.61× to earn as much margin, so home growth is worth more before anyone reacts (€1.47M vs €1.41M). | economics |
| E4 | **Losing Willow at renewal breaks the balanced plans on its own** (−€356k over three years). | economics |

## Scored against the answer key (opened after the commit above)

Astra planted **8 root problems**: 7 in the register, 1 in the economics. Two were deliberately of kinds outside the examples in the prompt.

| Astra's planted problem | Ours | Rules | Fresh-eyes LLM | Economics |
|---|---|---|---|---|
| 1. December implementation hours allocated twice | R1 | yes | yes | |
| 2. Regional deletion assurance not monitored | R5 | yes | yes | |
| 3. Team cancellation status hasn't followed its reading | R3 | yes | partly | |
| 4. Annual prepayment tripwire fired without a response | R2 | yes | yes | |
| 5. Partner handbook follow-up overdue | R8 | yes | no | |
| 6. Support measurement excludes the failures it should count (**new kind**) | R6 | no | yes | |
| 7. Regional approval precedes its mandatory evidence (**new kind**) | R4 | yes | yes | |
| 8. Recovering a small order cost risks a larger subscription | E1 | | | yes |
| **Total** | **8 of 8** | 6 of 7 register | 5 of 7 register (+1 partly) | 1 of 1 |

The combination is what finds everything, the same pattern as the Vireon baseline: the rules found 6 of the 7 register problems, the LLM read found the one the rules can't (a measurement whose population changed, which Astra noted "cannot be found by a simple stale-status check"), and the economics found the commercial trap. Our numbers on #8 match the key: €10k recovered, €600k at risk over three years, 35% chance.

**Findings not in the key.** R7 (five tripwires that only reopen in the not-holding band), R9 (reversibility labels), E2 to E4 (the regional plan breaking on one event, the regional bet not paying on the config's own rates, Willow's renewal). Each is a true statement about the files, not a misread, but Astra didn't plant them: read them as extra observations, not hits. The rules and the LLM raised no claim that the data contradicts. The LLM did add two weak points (a small sample behind the partner setup median, and a loosely worded inconsistency about the portfolio-review meeting).

**Caveats.** One company, one blind run, 8 problems. The register rules are new (written tonight) and three bugs were fixed during the run, before the key was opened. Astra wrote the case knowing roughly what our tool does, which may have shaped the kinds of problems; the two "new kinds" were their check on that.
