# Live demo script (5-10 minutes, Sun from ~15:10)

On our own laptop, at https://rehearse-ochre.vercel.app (fallback: the Maritime URL in the README). Open these tabs before walking up, in order: `/`, `/replay`, `/stress`, `/watch?feed=1&asof=2027-02-15`, `/c/linden-quay`. Close everything else. Zoom the browser to 110-125% so the back row can read the numbers.

The core is 6 minutes. If they give us 10, use the two optional stops.

## 0:00 The question (30 s, on `/`)

"Atenos asked how AI can help a leadership team see how others will respond before they commit. Vireon is about to put €6M into Southeast Asia, with a 15% US tariff still unanswered. We rehearse both moves against the people who'll answer them: 11 customers, the distributor, two rivals, a regulator, and Vireon's own sales director, Singapore team and plant. AI plays the people. Code computes every euro, hour and date from the 31 case files."

Point at the four numbers under the hero. Don't read them out.

## 0:30 The AI found something nobody told it (1 min 30, `/replay`, round 2)

- "Round 2: the 2027 pay plan becomes visible inside the company." Open the sales director's reply.
- Read its line: "My pay is therefore highest when I focus on the US." It cuts Southeast Asia effort to 30%.
- "No rule told it to. It read the plan. Outside actors never see the plan; that's enforced."
- "It's not one lucky run: 356 of 400 worlds on one model, 25 of 30 on another. With the plan realigned, zero."
- "And the AI CEO finds the fix itself: realign the pay plan."

## 2:00 Stress-test the decision (2 min 30, `/stress`)

This is the centre of the demo.

1. **Step 1.** "Before anyone reacts, Southeast Asia looks €30k better. Once the world answers at the odds we measured, the US with prices held is the best plan in 70% of 2,000 worlds."
2. **Step 2.** "Every way the US plan fails runs through one partner, the distributor Harbor Ridge. Grant that it cooperates, and nothing within three reactions breaks it."
3. **Step 3, the card.** "Keeping Harbor Ridge on side means holding prices. In the live runs it resisted 9% of the time when prices were held, 43% when surcharged. It costs €620k of surcharge if nobody reacts, it's worth €243k more on expectation, the owners are the CCO and CFO, and the deadline is 30 November, when the first order ships."
4. **Step 3, the surprise.** "If the team still wants Southeast Asia, the cautious hedge breaks it: holding €1M back for the US costs €250k if tariffs stay, and two common reactions then break the plan instead of three. The AI CEO chose that hedge on its own in 27 of 30 worlds."
5. **Step 4: hand them the laptop.** "Which number don't you believe? Type the share of Southeast Asia's market you think €1M buys." Default 0.15; it flips above about 0.24. Let them see "Flips" or "Survives".

## 4:30 What if the AI is wrong? (45 s, bottom of `/stress`)

"We ran it on two model families. The table shows what holds on both (the pay-plan effect, the US plan's robustness) and what depends on the model (whether realigning alone rescues SEA, whether a regulator acts). The recommendation rests only on what holds on both."

## 5:15 Rehearse once, recognise the branch later (45 s, `/watch` with the time leap)

"The rehearsal's output is new rows for the decision register, in Atenos's own columns. A watcher on Maritime reads them every 6 hours. Today it says we're on 'tariffs stay' and flags the pay-plan branch as a blind spot, because nothing in the register can see it. Jump to 15 February in a scenario feed: it flips to 'tariff deal' and hands over the response agreed in advance."

## 6:00 Close (15 s)

"Atenos watches decisions after they're made. This covers the time before, and its output is the monitoring you run after. Code owns the numbers, AI plays the people, and every claim says the range it holds over."

## Optional, if there's time

- **Any company is a config (45 s, `/c/linden-quay`).** "An outside reviewer wrote a second company with 8 hidden problems and kept the answer key. Same code, no changes: 8 of 8. Here's its board report." Use the switcher to show Vireon's report has the same sections.
- **Why trust it (45 s, bottom of `/`).** Start with the misses: "We backtested on the case's own 2025 surcharge. The actors got the direction right on all three outcomes, and they missed the rivals' price move."

## Likely questions (short answers; more in `docs/PITCH.md`)

- **"Is this a prediction?"** No. The brief says not to predict. We show what breaks each plan, how easily, and where each assumption would flip the choice.
- **"Where do the share-gain numbers come from?"** We invented them, and the page says so. That's why step 4 shows the flip point: 58% higher for SEA or 37% lower for the US.
- **"Isn't it just prompts?"** The AI chooses reactions. Code turns them into euros, and 144 checks guard that code. 98% of the numbers the actors cite match their data.
- **"What would Atenos ship?"** The signpost generator and the register checks: they read and write Atenos's own register format.

## If something breaks

- Vercel slow on first load (cold start, up to ~5 s): reload once, or switch to the Maritime tab.
- No internet: run `py -3 rehearsal/web.py` and open http://localhost:8080. Everything runs offline; no page calls an AI model.
