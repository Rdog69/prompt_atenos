<p align="center"><img src="media/cover-16x9.png" alt="Rehearse: see the response before you move" width="100%"></p>

<h1 align="center">Rehearse</h1>

<p align="center"><b>A flight simulator for leadership decisions.</b><br>
AI plays the customers, rivals, partners and your own people. Code computes every euro.</p>

<p align="center">
Atenos challenge, "See the response before you move" · Aaltoes Prompt Strategy Hackathon, Espoo, 28–29 Nov 2026 · Team Mi Bomba
</p>

---

## Try it

| | Link | What you get |
|---|---|---|
| 🎬 **The story** | [rehearse-ochre.vercel.app/story](https://rehearse-ochre.vercel.app/story) | The pitch in 10 one-screen chapters. Step through with → or space. **Start here.** |
| 🎲 **The game** | [rehearse-styles.vercel.app/game/?demo](https://rehearse-styles.vercel.app/game/?demo) | You are Vireon's CEO. Pick a move, then make the call when the pay plan lands. About 90 seconds. |
| 🧪 **The stress test** | [rehearse-ochre.vercel.app/stress](https://rehearse-ochre.vercel.app/stress) | The recommendation, what breaks it, what to agree in advance, and a form to challenge it |
| 📊 **The full report** | [rehearse-ochre.vercel.app](https://rehearse-ochre.vercel.app) | Replay of a live AI run, the watcher, pre-reads, register rows, board reports |
| 🛰️ **24/7 on Maritime** | [the same app on Maritime](https://0d127a27-655d-4810-9ee3-b8227d1803ff.mtm.sh/) | The signpost watcher runs around the clock ([time leap](https://0d127a27-655d-4810-9ee3-b8227d1803ff.mtm.sh/watch?feed=1&asof=2027-02-15)) |

## The problem

A leadership team of five to eight people has a few weeks, partial information and one or two meetings to make a big call. They only find out how customers, rivals, partners and their own sales people react **after** they've committed.

The test case is **Vireon**, an industrial pump maker with €520M in revenue. It is about to put its **€6M** 2027 budget into Southeast Asia, while a **15% US tariff** is still unanswered.

## What we built

A rehearsal of the decision before it is made:

1. **Pick a move:** where the €6M goes (4 options) and how to answer the tariff (5 options), 20 plans in all.
2. **18 AI actors react, each knowing only what they'd really know.**
   - Outside Vireon: 11 US customers, the distributor, two rivals and a regulator. They see only public moves.
   - Inside Vireon: the sales director, the Singapore team and the Brno plant. They also see internal plans, such as the pay plan.
3. **Code updates the world** from Atenos's 31 data files: margins, duty, factory hours and delivery dates.
4. **An AI CEO responds**, choosing from options that code has already priced in euros.
5. **Three rounds** with surprises: a fitter resigns, a tariff deal lands, a rival poaches sellers.
6. **Compare and strengthen:** which plans break, how easily, and what to agree today.

What comes out is what the brief asks for: plans, contingencies, dated decision points with owners, risks, opportunities and signals to watch. It also writes new rows for Atenos's own decision register, in its own columns. A watcher then checks those rows every 6 hours and says which rehearsed path reality is on.

```mermaid
flowchart LR
    M["Pick a move"] --> R["18 AI actors react"]
    R --> W["Code updates the world<br/>euros · hours · dates"]
    W --> C["AI CEO responds<br/>from priced options"]
    C --> N["Next round<br/>+ surprises"]
    N --> R
    N --> O["Plans · contingencies · decision points<br/>risks · signals · register rows"]
    O --> WA["Watcher, 24/7<br/>'we are on branch X'"]
```

### AI decides, code computes

| The AI decides | The code computes |
|---|---|
| A customer accepts, shares, delays or cancels | Margins, duty and surcharge pass-through on each order |
| The distributor supports, sets conditions or resists | Brno's day-by-day schedule, including the Christmas dip |
| The sales director sets their effort per market | Share gain, rebate drain, service contract value |
| The AI CEO picks one of the priced options | A check on every number an actor cites against what it was given |

An actor makes a decision, never a number. It can't invent a 40% churn rate or a €5M loss.

## What it found

1. **The proposal's own pay plan sabotages it.** When the drafted 2027 pay plan is announced, the AI sales director reads it and says *"My pay is therefore highest when I focus on the US"*, then cuts Southeast Asia effort. No rule told it to. It did this in **356 of 400** worlds on Qwen, and **25 of 30** on Claude Haiku. Realigning the plan before it's signed in December is the cheapest fix.
2. **Put the €6M in the US and hold prices.** That plan holds up best once the world reacts: it falls 25% short in **3%** of 2,000 sampled worlds. Every way it fails runs through one partner, the distributor Harbor Ridge, and holding prices keeps it on side. Owner: the CCO and CFO. Decide by **30 November**, when the first order ships.
3. **The cautious hedge is the trap.** If the team still picks Asia, holding €1M back "in case tariffs end" is what breaks the plan. The AI CEO chose that hedge on its own in **27 of 30** worlds.

## Why trust it

| Check | Result |
|---|---|
| Is the maths right? | **148 automated checks** reproduce the case figures and guard the engine, including a mutation test on 1,836 datasets |
| Do actors stick to the facts? | **98%** of the numbers the AI actors cite match their data or a calculation they show |
| Is it realistic? | Two backtests on the case's own past price moves, each frozen the day before: **direction right 6 of 6** |
| Can it find what's hidden? | On a company an outsider wrote with planted problems, it found **8 of 8**, blind |
| Does it hold on another model? | 800 worlds on Qwen (CSC Roihu supercomputer) and 150 on Claude Haiku. Pages say where the two disagree |
| Where it was wrong | It overstates how much customers blame price, and AI rivals held prices when the real ones raised them. The pages say so |

## Repository

| Path | What's there |
|---|---|
| [`rehearsal/`](rehearsal/) | The engine and the web app: world model, economics, 18 actors, rounds, stress test, watcher, board reports (Python standard library only) |
| [`vireon_data/`](vireon_data/) | Atenos's fictional mock data: 31 CSVs, unchanged |
| [`results/`](results/) | The 800-world analysis from CSC Roihu, calibrations and experiments |
| [`showcase/`](showcase/) | The 3D game and nine page-design styles ([how they're built](showcase/README.md)) |
| [`docs/`](docs/) | [Technical write-up](docs/TECHNICAL.md) · [demo script](docs/DEMO_SCRIPT.md) · [pitch](docs/PITCH.md) · [backtest](docs/BACKTEST.md) · [blind test](docs/BLIND_TEST.md) · [rerun](docs/RERUN.md) · [decision memo](docs/DECISION_MEMO.md) |
| [`media/`](media/) | Cover images and the 65-second reel |

## Run it

Python 3.12, standard library only. No installs, no keys needed for anything below.

```bash
python3 rehearsal/test_world.py              # the 148 checks
cd rehearsal && python3 web.py                # the app at http://localhost:8080 (try /story)
cd rehearsal && python3 run.py --offline --compare
```

Live AI actors use OpenRouter credit (about $0.03–0.05 per three-round run on Claude Haiku). Copy `.env.example` to `.env`, set `OPENROUTER_API_KEY`, then:

```bash
cd rehearsal && python3 run.py --live --spearhead sea --tariff targeted --company llm
```

The game is static. Serve it with `python3 -m http.server -d showcase/site 8000` and open `/game/`.

More options (play an actor yourself, change an assumption, run on vLLM) are in [`docs/TECHNICAL.md`](docs/TECHNICAL.md#run-it).

## Limits

- **It doesn't forecast.** It measures how robust each plan is and what breaks it.
- **The share gain per €1M is invented and labelled.** So the pages talk in ratios and robustness, and the stress test shows how far that number would have to move to flip the answer.
- **The AI actors have known biases,** and the regulator behaves differently on different models. That's why its effect is a labelled assumption, not a guess.
- **One AI CEO plays the leadership table.** The pre-reads are for the real five-to-eight-person team.

## Team

- **Frank:** the engine, web app, watcher, stress test, story and reel (everything in `rehearsal/` except `breakplan.py`).
- **Abderahim:**
  - `breakplan.py` (distance to failure);
  - the 800 live worlds on CSC Roihu and their analysis (`results/`);
  - the 3D game and page styles (`showcase/`).

Built with Claude, Qwen 3.8 on CSC Roihu, Maritime and Vercel. Vireon is fictional, and all case data is Atenos's mock data. The only real series is the ECB USD/EUR rate.
