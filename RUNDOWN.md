# Rundown: everything in one place, in plain language

*Team Mi Bomba (Frank + Abderahim) · Aaltoes Prompt Strategy Hackathon · Atenos challenge · updated Sun 29 Nov 2026*

This is the whole project explained without jargon: the problem, what we built, what it found, why we trust it, and how to show it. For the code and every detail, read [`docs/TECHNICAL.md`](docs/TECHNICAL.md). For the live demo, read [`docs/DEMO_SCRIPT.md`](docs/DEMO_SCRIPT.md).

**If you remember three sentences:**
1. **The proposal's own pay plan sabotages it**, and the AI found that by itself.
2. **Put the money in the US and hold prices.** Every way that plan fails runs through one partner.
3. **The cautious hedge is the trap.**

---

## 1. The problem

Atenos asks: *"How might AI help a leadership team find out how others, outside and inside the company, will respond to a strategic move, before they commit to it?"*

Strategies rarely fail because the idea was bad. They fail because the world answered in a way nobody played through: a rival matched a price, a distributor demanded better terms, the sales team followed its bonus instead of the plan. A leadership team of five to eight people has a few weeks, partial information and one or two meetings. They usually find out how others react only after committing.

**The test case is Vireon**, a fictional maker of industrial pumps and separators (€520M revenue, 11 countries). Its leadership must decide two things at once:
- **where its €6M 2027 growth budget goes.** The sales director proposes Southeast Asia.
- **how to answer a 15% US tariff.** It hits 11 open US orders worth €6.2M and cuts their margin from 31% to 18%. Four customers have asked for price protection.

## 2. What we built: a flight simulator for the decision

Pilots practise engine failures in a simulator before they ever face one. We built that for a leadership decision.

1. **Pick a move:** 4 ways to spend the €6M × 5 ways to answer the tariff (hold prices, surcharge everyone, surcharge all but the 4 protected customers, split the duty 50/50, or bring US final assembly forward). That makes 20 plans.
2. **18 AI actors react**, each knowing only what they would really know:
   - **outside Vireon:** 11 US customers, the distributor Harbor Ridge, the US rival Tallgrass, a Southeast Asian rival and a regulator. They only see public moves.
   - **inside Vireon:** the sales director, the Singapore team and the Brno plant. They also see internal plans, such as the 2027 pay plan.
3. **Code updates the world** from Atenos's 31 data files: margins, duty per order, factory hours, delivery dates, service contracts.
4. **An AI CEO responds**, choosing from options the code has already priced in euros.
5. **Three rounds**, with surprises: the pay plan is announced, a factory fitter quits, a tariff deal lands.
6. **Compare the plans:** which break, how easily, and what to agree today.

**The rule that makes it credible: AI decides, code computes.** An actor chooses a reaction (accept, delay, cancel, cut effort). It never writes a number. Tested code turns every reaction into euros and dates, so an AI can't invent a 40% churn rate or a €5M loss.

**What comes out** is what the brief asks for: plans, contingencies, decision points with owners and dates, risks, opportunities and signals to watch. It also gives one pre-read per executive. And it writes new rows for Atenos's own decision register, in its own columns; a watcher then re-reads them every 6 hours and says which rehearsed path reality is on.

## 3. What it found

### The proposal's own pay plan sabotages it
When the drafted 2027 pay plan is announced, the AI sales director reads it and says *"My pay is therefore highest when I focus on the US"*, then cuts Southeast Asia effort. The plan pays 60% of the bonus on US bookings, and new Asian hires earn no commission for six months. No rule told the AI to react. It read the plan and followed the money.
- **356 of 400** worlds on one AI model (Qwen); **25 of 30** on a second (Claude Haiku).
- With the plan realigned: **0 of 355** and **0 of 30**.
- **The fix is cheap:** realign the plan before it's signed in December.

### Put the €6M in the US and hold prices
Before anyone reacts, Southeast Asia (with the pay plan realigned) looks €30k better. Once reactions are drawn at the odds the AI actually showed, the picture changes:
- **The US plan is the best of four in 70% of 2,000 sampled worlds**, and falls 25% short in only **3%**. It still leads with no tariff deal.
- **Every way it fails runs through one partner, the distributor Harbor Ridge.** Grant that Harbor Ridge cooperates, and no combination of up to three reactions breaks the plan.
- **Holding prices keeps Harbor Ridge on side:** it resisted in 9% of worlds when prices were held, against 43% with a surcharge.
- **It costs** up to €620k of surcharge revenue if nobody reacts, but across the sampled worlds it is worth €243k more than a full surcharge.
- **Owner:** the CCO and CFO. **Decide by:** 30 November, when the first order ships to a customer that asked for price protection.

### The cautious hedge is the trap
If the team still picks Southeast Asia, holding €1M back "in case US tariffs end" looks prudent. In fact it breaks the plan: two common reactions are then enough to make it fall short, instead of three, and it costs €250k if tariffs stay. We didn't write that scenario. **The AI CEO chose that hedge on its own in 27 of 30 worlds**, and the realigned Asia plan then fell short in 21 of 30. So: if Asia, commit the full €6M and realign the pay plan.

### Other things it surfaced from the data
- **The decision register bets both ways on the tariff.** One decision assumes it stays below 10%, another that it stays at 12% or more. No tariff level keeps both safe.
- **A factory tripwire fired and nobody recorded it.** The register says Brno has 410 hours a week; the data shows 368, below the 400-hour line.
- **The US adds twice the demand in euros**, even though Asia grows faster in percent.
- **The US price problem is pumps, not separators:** 83 of 89 deals lost on price were pumps.

## 4. Why we trust it, starting with where it was wrong

| Check | Result |
|---|---|
| Is the maths right? | 148 automated checks reproduce every case figure and guard the engine |
| Does the AI stick to its facts? | 98% of the numbers actors cite match their data or a calculation they show |
| Is it realistic? | Two of the case's own past price moves, rehearsed with the AI frozen the day before: **direction right 6 of 6**. **It overstates how much customers blame price**, both times, and the pages say so |
| Can it find what's hidden? | On a company an outsider wrote with planted problems, it found **8 of 8**, without seeing the answer key |
| Is it better than asking ChatGPT? | A plain prompt over all the files finds the visible problems and misses the ones that need arithmetic across files. Our code finds those every time |
| Does it hold on another model? | We ran two model families. The recommendation uses only what holds on both |

**What did not hold up, and how we handled it:**
- **Realigning alone doesn't rescue Asia on every model.** On Qwen, realigning before signing cut failures from 32% to 18%. On Haiku it didn't, because Haiku's AI CEO kept the €1M hedge. That is how we found the hedge trap.
- **The regulator depends on the model.** Qwen's regulator blocked growth almost every time; Haiku's never did. So its effect is switched off in the replays, and the tool asks leadership a question instead: a rule would have to block 46% of Asian growth to break the realigned plan on its own. How much growth goes through public tenders?
- **The share gained per €1M is invented and labelled.** Only the ratio between the US and Asia matters, and Vireon's deal record pins it. The answer flips only if a US deal costs more than 2.3× as much to win (we assume 1.5×). Judges can type their own numbers on the stress page.
- **The case history is synthetic, like all of Atenos's data.** The backtest shows the machinery behaves sensibly on a history it hasn't seen; a real company's register is the real test.

## 5. Who did what

- **Frank:** the engine (world model, economics, the 18 actors, rounds), the web app, the stress test, the watcher, board reports, the story page, the backtests, the blind test and the film.
- **Abderahim:**
  - the **800 live worlds** on the CSC Roihu supercomputer (Qwen 3.8, 16 plans × 50 worlds);
  - the **measured odds** behind the stress test, with stability checks (the two halves of the sample agree within 2 points);
  - **distance to failure** (`breakplan.py`), the method behind "every way it fails runs through Harbor Ridge";
  - the **regulator replay and calibration**, the realign-timing test and US final assembly costed order by order;
  - the **3D game** and the **page styles** (`showcase/`).

## 6. How to show it

**Two tabs, loaded once beforehand:**
1. The story: https://rehearse-ochre.vercel.app/story (step with → or space)
2. The game: https://rehearse-ochre.vercel.app/game/?demo (opens on the move screen, fast)

**The route, about 6 minutes:**

| Chapter | Say | Do |
|---|---|---|
| 01 The problem | One meeting, €6M, a 15% tariff, nobody has played it out | |
| 02 The product | AI plays 18 people, code computes every euro | |
| 03 Play it | "Don't take our word for it. You're the CEO." | Hand over the game. Say nothing while they play |
| 04 What you saw | "My pay is therefore highest when I focus on the US," in nearly 9 of 10 worlds | Point at the quote |
| 05 The recommendation | US, hold prices; every failure runs through the distributor | Point at the owner, deadline and cost |
| 06 The surprise | The €1M hedge is the trap; the AI CEO chose it in 27 of 30 | |
| 07 Break it yourself | Only the ratio matters; it flips above 2.3× | Let the judge re-run with their own numbers |
| 08 Why trust it | Lead with the miss: 6 of 6, and it overstates price blame | |
| 09 After the meeting | Register rows and a watcher every 6 hours | |
| 10 Any company | Same code ran a company we'd never seen | Close |

**In the game,** if the judge picks Southeast Asia + hold prices, the end screen tells the story by itself. Realigning was the best round-2 call, and the same one the AI CEO made. It still ends just under the floor, because the AI CEO held €1M back in round 1. And "surcharge everyone" looked best before anyone reacted but ended lower.

**If something breaks:** reload once (Vercel cold start), or use the round-2 buttons in chapter 03 instead of the game. With no internet, run `python3 rehearsal/web.py` and open `localhost:8080/story`. Every page except the 3D game works offline and calls no AI.

## 7. Where everything is

| You want | Go to |
|---|---|
| The front page and live links | [`README.md`](README.md) |
| Every module, method and result | [`docs/TECHNICAL.md`](docs/TECHNICAL.md) |
| What to say on stage, minute by minute | [`docs/DEMO_SCRIPT.md`](docs/DEMO_SCRIPT.md) |
| Answers to judge questions | [`docs/PITCH.md`](docs/PITCH.md) |
| The second-model rerun | [`docs/RERUN.md`](docs/RERUN.md) |
| The backtests and the blind test | [`docs/BACKTEST.md`](docs/BACKTEST.md), [`docs/BLIND_TEST.md`](docs/BLIND_TEST.md) |
| The 800-world analysis | [`results/`](results/) |
| The game and page styles | [`showcase/`](showcase/README.md) |
