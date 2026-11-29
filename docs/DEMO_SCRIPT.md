# Live demo script (6 minutes core, 10 with extras, Sun from ~15:10)

**One rule: say one number per chapter, at most.** The screen shows the evidence and the judges can read it. What they'll remember is three sentences:
1. The proposal's own pay plan sabotages it, and the AI found that by itself.
2. Put the money in the US and hold prices. Every way that plan fails runs through one partner.
3. The cautious hedge is the trap.

Everything else is there for questions.

## Setup (before walking up)

On our own laptop. Open two tabs, in this order, and close everything else:
1. https://rehearse-ochre.vercel.app/story (fallback: the Maritime URL in the README, `/story`)
2. The game: https://rehearse-ochre.vercel.app/game/?demo (same host as the story)

Zoom to 110-125% and check that each chapter still fits one screen on the projector. Step with → or space, go back with ←. Load both tabs once beforehand so Vercel's cold start is out of the way.

## 0:00 Title and 01 The problem (30 s)

"Atenos asked how a leadership team can see how others will respond *before* they commit. Vireon has one meeting to put **€6M** into Southeast Asia, with a 15% US tariff still unanswered. Customers, a distributor, rivals, a regulator and its own staff will all respond, and nobody has played that out."

## 02 The product (30 s)

"So we built a flight simulator. AI plays the 18 people who answer the move, and each one only knows what they'd really know. Code computes every euro from Atenos's 31 data files. What comes out is a plan: what breaks, what to agree in advance, and what to watch."

## 03 Play it: hand over the laptop (1 min 30)

"Don't take our word for it. You're the CEO." Open the game tab and let a judge pick a move and play. If time is short, use the round-2 call inside chapter 03 instead: one click, and the outcome shows.

While they play, say nothing. Afterwards: "Every line you just read was a real AI reply, and code computed every number."

## 04 What you just saw (45 s)

Point at the quote: *"My pay is therefore highest when I focus on the US."*

"That's the AI sales director reading Vireon's own 2027 pay plan. No rule told it to cut Southeast Asia effort. It read the plan and followed the money. It wasn't one lucky run: it did this in **nearly 9 of 10** worlds. With the plan realigned, it never did. The proposal's biggest risk is inside the company."

## 05 The recommendation (45 s)

"Put the €6M in the US and hold US prices. On paper Asia looks slightly better. Once the world answers, the US plan holds up best, and **every way it fails runs through one partner**: the distributor. Holding prices keeps the distributor on side. The card has an owner, a deadline and a cost: the CCO and CFO, decided by 30 November when the first order ships."

## 06 The surprise (30 s)

"If they still pick Asia, the cautious move is the trap. Holding €1M back for the US looks prudent, but then two common reactions break the plan instead of three. We didn't write that scenario. The AI CEO chose that hedge on its own in **27 of 30** worlds."

## 07 Break it yourself: hand over the laptop again (45 s)

"Which number don't you believe? Ours are how much market €1M buys in each country. We had to invent those, but only their ratio matters, and Vireon's own deals pin it: a US opportunity brings in about twice what an Asian one does. The answer flips only if a US deal costs **more than 2.3×** as much to win. Type your own." Let them press *Re-run the worlds* and see *Survives* or *Flips*.

## 08 Why trust it (30 s)

Lead with the miss: "We rehearsed two of Vireon's own past price moves, each with the AI frozen on the day before. It called the direction right **6 times out of 6**, and it overstates how much customers blame price, both times. We publish that. We also handed the engine a company we'd never seen, with problems hidden by an outsider. It found 8 of 8."

## 09 After the meeting (20 s)

"The output is new rows in Atenos's own decision register. A watcher reads them every 6 hours and tells you which rehearsed branch reality is on. Atenos watches decisions after they're made. We cover the time before."

## 10 Any company, and close (20 s)

"The same code ran a company an outsider wrote, a software business we'd never seen, with no changes. See the response before you move. Thank you."

## If they give us 10 minutes

- **Linden Quay (45 s).** In chapter 10, click *Linden Quay's board report* and show it has the same sections as Vireon's.
- **The full report (1 min).** *Full report →* top right, then `/stress`. Scroll to the two-model table: "What we recommend holds on both AI model families. Where a result depends on the model, the page says so."

## Likely questions (one-line answers; detail in `docs/PITCH.md`)

- **"Is this a prediction?"** No, and the brief says not to predict. We show what breaks each plan, how easily, and how far each assumption has to move before the choice flips.
- **"The share-gain numbers are made up."** "Yes, and only their ratio matters. Vireon's deal record says a US opportunity is worth about 2× an Asian one, and it flips only if a US one costs over 2.3× as much to win. Try it in chapter 07."
- **"How do you know the AI behaves realistically?"** "Two backtests on the case's own past price moves: direction 6 of 6, win rate within 2 points both times. It overstates price sensitivity, and we say so."
- **"Isn't it just prompts?"** "AI picks the reactions. Tested code turns them into euros, and 148 checks guard that code. 98% of the numbers the actors cite match their data."
- **"What if the model is wrong?"** "We ran it on two model families. The recommendation holds on both. The parts that don't are marked on the page."
- **"What would Atenos ship?"** "The register checks and the watcher. They read and write Atenos's own decision-register format."

## If something breaks

- Vercel slow on first load (cold start, up to ~5 s): reload once, or switch to Maritime.
- The game won't load: use the round-2 call inside chapter 03. It's the same recorded AI runs.
- No internet: run `py -3 rehearsal/web.py` and open http://localhost:8080/story. Everything except the game runs offline, and no page calls an AI model.
