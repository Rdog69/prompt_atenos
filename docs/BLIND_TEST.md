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
