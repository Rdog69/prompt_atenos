> Archived: the pre-brief brainstorm from Saturday morning, before the challenges were released. Superseded by docs/PITCH.md and docs/ROADMAP.md.

# Prompt Strategy hackathon brief (Espoo, 28 Nov 2026)

Partners: **Viran** (AI bid team for public tenders) and **Atenos** (Risto Siilasmaa's AI-centred management startup). Briefs release at the 10:00 opening. Tools: OpenRouter ($30 key per team), Maritime (always-on agent computers, separate prize), Eevo by Upright (expected-value decision API).

## What past Prompt winners did
- They didn't invent a new market. They took **data or relationships the sponsor already had** and showed a better decision built on them. Examples: Mergero-Connect (adviser referrals) and Velho network (who to talk to, why now, who can introduce us).
- They let the judge **interact with a live demo** and showed **numbers measured that weekend**, for example Bahn Desk catching 10 of 13 planted problems.
- They talked to the sponsor's people during the weekend. They're on site, so ask them.

## Lessons from the brainstorm so far
Earlier ideas (Viran Marketplace, consortium matching, pooled export launches, lost-quote recovery, Atenos mandates or forecasting) kept failing for the same reason: each bet on a gap we couldn't verify from outside, and competitors already existed (ConsorX, askTender, Cloverpop, Cultivate/Hinsley). The new rule: **build on data the sponsor or its customers already have, and prove the idea with a measured number.**

My edge: evals and attestation (NetCrash, Agent Trust Kit, Yövahti), plus the product pitch that won a prize at the Nokia challenge.

## Idea 1 (top pick): Viran win-rate engine ("Why did we lose?")
- **Gap:** Viran finds tenders and writes bids. Its public materials say nothing about learning from the bids its customers *lose*.
- **Data:** Finnish award decisions record each bidder's price and quality points in a comparison table (*Vertailutaulukko*). It is often not published online, but **bidders are legally entitled to it**, and sometimes the points appear in the decision text. Example: [HEL-2023-015000](https://paatokset.hel.fi/fi/asia/hel-2023-015000), with totals of 73.3, 84.4 and 94.0 and an explanation of a 2-point deduction.
- **Product:** after each loss, an agent pulls the award decision and finds which criterion lost points, how many and why. It builds a profile of how each buyer grades, then **pre-scores the next draft bid the way that buyer's committee would**.
- **Proof on stage:** predict the hidden scores in real decisions and compare the error against a plain-LLM baseline.
- **Money:** part of Viran's pricing is a success fee, so revenue gained = win-rate gain × average contract × success fee.
- **Tools:**
  - Maritime worker watches HILMA/TED for award decisions and triggers the debrief.
  - Eevo handles bid/no-bid expected value per stakeholder. Its "report chosen" and "revise with what was missed" calls give a learning loop.
- **Risk:** Viran may already do debriefs internally. Ask at kickoff.

## Idea 2: Atenos bad-news channel ("Who killed Nokia?")
- **Hook:** Vuori & Huy's research on Nokia found that fear among middle managers filtered bad news before it reached the top. Atenos wants AI to take over middle-management work, so the agent should carry bad news **upward**, not only pass decisions down.
- **Product:** compares what leadership believes (strategy, status reports) with what the ground signals say (tickets, CRM, standups). It flags "watermelon" projects, green on the outside and red inside, with evidence.
- **Demo:** a synthetic company with planted discrepancies plus decoys, measured by recall and precision against a baseline.
- **Use only if** the brief is about management or execution.

## Plan
1. Before 10: get the API keys and build the shared parts: document ingestion with citations, an eval harness, and a UI shell. Disclose them as prior code.
2. When the briefs drop: pick the idea where the given data lets us **measure something**. If neither fits, keep the harness and find the decision the brief cares about.
3. Pitch: the problem in the brief's words → live demo the judge can interact with → one measured number → revenue math using the sponsor's own business model. One slide on trust/attestation at most.
