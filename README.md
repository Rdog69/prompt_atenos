<div align="center">

<img src="media/brand/banner.webp" alt="Rehearse: see the response before you move" width="100%">

<br>

![Status](https://img.shields.io/badge/status-live%20·%20demo%20ready-d9b45b?style=for-the-badge&labelColor=0b1a33)
![Python](https://img.shields.io/badge/python%203.12-standard%20library%20only-f3efe6?style=for-the-badge&logo=python&logoColor=d9b45b&labelColor=0b1a33)
![AI actors](https://img.shields.io/badge/AI%20actors-Claude%20Haiku%20·%20Qwen%203.8-d9b45b?style=for-the-badge&logo=anthropic&logoColor=white&labelColor=0b1a33)
![Checks](https://img.shields.io/badge/checks-148%20passing-f3efe6?style=for-the-badge&labelColor=0b1a33)
![Hosting](https://img.shields.io/badge/hosted-Vercel%20·%20Maritime-d9b45b?style=for-the-badge&logo=vercel&logoColor=white&labelColor=0b1a33)
![Challenge](https://img.shields.io/badge/Atenos%20challenge-Aaltoes%20Prompt%20Strategy%202026-f3efe6?style=for-the-badge&labelColor=0b1a33)

[**▶ The story**](https://rehearse-ochre.vercel.app/story) · [**🎲 The game**](https://rehearse-ochre.vercel.app/game/?demo) · [**🎬 The film**](https://rehearse-ochre.vercel.app/media/rehearse-film.mp4) · [**Overview**](#-overview) · [**How it works**](#-how-it-works) · [**Findings**](#-what-it-found) · [**Why trust it**](#-why-trust-it) · [**Design**](#-design-system) · [**Repo map**](#-repository-map) · [**Run it**](#-run-it)

</div>

---

### ⏱️ A judge's path (about 5 minutes, no account or key)

| # | Open | What you see |
|:-:|---|---|
| 1 | [**The story**](https://rehearse-ochre.vercel.app/story) | The pitch in 10 one-screen chapters. Step through with → or space. **Start here.** |
| 2 | [**The game**](https://rehearse-ochre.vercel.app/game/?demo) | You are Vireon's CEO. Pick a move, then make the call when the pay plan lands. About 90 seconds. |
| 3 | [**The stress test**](https://rehearse-ochre.vercel.app/stress) | The recommendation, what breaks it, what to agree in advance, and a form to challenge it. |
| 4 | [**The full report**](https://rehearse-ochre.vercel.app) | A replay of a live AI run, the watcher, pre-reads, register rows and board reports. |
| 5 | [**24/7 on Maritime**](https://0d127a27-655d-4810-9ee3-b8227d1803ff.mtm.sh/) | The same app, where the signpost watcher wakes every 6 hours ([time leap to February](https://0d127a27-655d-4810-9ee3-b8227d1803ff.mtm.sh/watch?feed=1&asof=2027-02-15)). |

### 🎬 The film (86 seconds)

<a href="https://rehearse-ochre.vercel.app/media/rehearse-film.mp4"><img src="media/brand/film-poster.webp" alt="Play the 86-second Rehearse film" width="100%"></a>

<sub>Voice-over and score by ElevenLabs; every frame is drawn in code, and the game shots are real 60 fps captures of the board. The file is also in the repo: [`media/rehearse-film.mp4`](media/rehearse-film.mp4).</sub>

The same story also comes in [nine page styles](https://rehearse-ochre.vercel.app/styles/).

## 🎯 Overview

A leadership team of five to eight people has a few weeks, partial information and one or two meetings to make a big call. They only find out how customers, rivals, partners and their own sales people react **after** they've committed. Rehearse runs the decision before it's made.

| | |
|---|---|
| **Problem** | Strategy gets tested against the real world only once it's committed, when changing course is expensive. |
| **The case** | **Vireon**, an industrial pump maker with €520M in revenue, is about to put its **€6M** 2027 budget into Southeast Asia while a **15% US tariff** is still unanswered. |
| **What it does** | 18 AI actors react to the move, each knowing only what they'd really know. Code turns every reaction into euros, factory hours and delivery dates, then compares 20 plans across thousands of worlds. |
| **The twist** | Nobody told the AI that the proposal's own pay plan works against it. The AI sales director read the plan and found that on its own. |
| **Live** | [rehearse-ochre.vercel.app](https://rehearse-ochre.vercel.app) on Vercel · [the same app on Maritime](https://0d127a27-655d-4810-9ee3-b8227d1803ff.mtm.sh/), running around the clock |
| **Built for** | Atenos's challenge "See the response before you move" at the Aaltoes Prompt Strategy Hackathon, Espoo, 28-29 Nov 2026 |
| **Built by** | Team Mi Bomba: [Frank Ponce](https://github.com/FrankPonce) and [Abderahim](https://github.com/Rdog69) |
| **Stack** | Python 3.12 standard library · OpenRouter (Claude Haiku) · Qwen 3.8 on the CSC Roihu supercomputer · three.js for the game · Vercel and Maritime · ElevenLabs for the film's voice and score |

| The story | The game |
|---|---|
| ![The story's title chapter: see the response before you move](docs/screenshots/story.webp) | ![The game board: 18 actors around Vireon, replies landing in round 1](docs/screenshots/game-board.webp) |
| **The round-2 call** | **The recommendation** |
| ![The game's round-2 panel: the pay plan just landed, what do you do?](docs/screenshots/game-call.webp) | ![Story chapter: put the €6M in the US and hold US prices](docs/screenshots/story-trap.webp) |
| **The stress test** | **The full report** |
| ![The stress test: one decision in four steps](docs/screenshots/stress.webp) | ![The full report: rehearse the decision before you make it](docs/screenshots/report.webp) |

<details>
<summary><b>More pages</b></summary>
<br>

| Decision memo | Two companies, one engine |
|---|---|
| ![The decision memo for the leadership meeting](docs/screenshots/memo.webp) | ![Vireon and Linden Quay side by side](docs/screenshots/companies.webp) |

</details>

---

## 🧭 How it works

1. **Pick a move:** where the €6M goes (4 options) and how to answer the tariff (5 options), 20 plans in all.
2. **18 AI actors react, each knowing only what they'd really know.**
   - Outside Vireon: 11 US customers, the distributor, two rivals and a regulator. They see only public moves.
   - Inside Vireon: the sales director, the Singapore team and the Brno plant. They also see internal plans, such as the pay plan.
3. **Code updates the world** from Atenos's 31 data files: margins, duty, factory hours and delivery dates.
4. **An AI CEO responds**, choosing from options that code has already priced in euros.
5. **Three rounds** with surprises: a fitter resigns, a tariff deal lands, a rival poaches sellers.
6. **Compare and strengthen:** which plans break, how easily, and what to agree today.

It produces what the brief asks for: plans, contingencies, dated decision points with owners, risks, opportunities and signals to watch. It also writes new rows for Atenos's own decision register, in its own columns. A watcher then checks those rows every 6 hours and says which rehearsed path reality is on.

```mermaid
%%{init: {'theme':'base','themeVariables':{'background':'#0b1a33','primaryColor':'#10244a','primaryTextColor':'#f3efe6','primaryBorderColor':'#d9b45b','lineColor':'#d9b45b','textColor':'#f3efe6','edgeLabelBackground':'#0b1a33','fontFamily':'Palatino Linotype, Palatino, Georgia, serif'}}}%%
flowchart LR
    M["🎯 Pick a move"] --> R["🎭 18 AI actors react"]
    R --> W["🧮 Code updates the world<br/>euros · hours · dates"]
    W --> C["🧑‍💼 AI CEO responds<br/>from priced options"]
    C --> N["🔁 Next round<br/>+ surprises"]
    N --> R
    N --> O["📋 Plans · contingencies · decision points<br/>risks · signals · register rows"]
    O --> WA["🛰️ Watcher, 24/7<br/>'we are on branch X'"]
```

### AI decides, code computes

| The AI decides | The code computes |
|---|---|
| A customer accepts, shares, delays or cancels | Margins, duty and surcharge pass-through on each order |
| The distributor supports, sets conditions or resists | Brno's day-by-day schedule, including the Christmas dip |
| The sales director sets their effort per market | Share gain, rebate drain, service contract value |
| The AI CEO picks one of the priced options | A check on every number an actor cites against what it was given |

> [!NOTE]
> An actor makes a decision, never a number. It can't invent a 40% churn rate or a €5M loss.

---

## 🔎 What it found

> [!IMPORTANT]
> **The proposal's own pay plan sabotages it.** When the drafted 2027 pay plan is announced, the AI sales director reads it and says *"My pay is therefore highest when I focus on the US"*, then cuts Southeast Asia effort. No rule told it to. It did this in **356 of 400** worlds on Qwen and **25 of 30** on Claude Haiku. Realigning the plan before it's signed in December is the cheapest fix.

- 🟢 **Put the €6M in the US and hold prices.** That plan holds up best once the world reacts: it falls 25% short in **3%** of 2,000 sampled worlds. Every way it fails runs through one partner, the distributor Harbor Ridge, and holding prices keeps it on side. Owner: the CCO and CFO. Decide by **30 November**, when the first order ships.
- 🔴 **The cautious hedge is the trap.** If the team still picks Asia, holding €1M back "in case tariffs end" is what breaks the plan. The AI CEO chose that hedge on its own in **27 of 30** worlds.

---

## ✅ Why trust it

| Check | Result |
|---|---|
| Is the maths right? | **148 automated checks** reproduce the case figures and guard the engine, including a mutation test on 1,836 datasets |
| Do actors stick to the facts? | **98%** of the numbers the AI actors cite match their data or a calculation they show |
| Is it realistic? | Two backtests on the case's own past price moves, each frozen the day before: **direction right 6 of 6** |
| Can it find what's hidden? | On a company an outsider wrote with planted problems, it found **8 of 8**, blind |
| Does it hold on another model? | 800 worlds on Qwen (CSC Roihu supercomputer) and 150 on Claude Haiku. Pages say where the two disagree |
| Where it was wrong | It overstates how much customers blame price, and AI rivals held prices when the real ones raised them. The pages say so |

---

## 🎨 Design system

The site, the game and the film share one look, taken from the film's end card.

| | |
|---|---|
| **Mark** | A gold replay ring around a play triangle ([`media/brand/mark.svg`](media/brand/mark.svg)), on navy as the favicon. The same paths are drawn in the film, the site header and the story. |
| **Palette** | Navy `#0b1a33` · deep navy `#10244a` · gold `#d9b45b` · cream `#f3efe6` · warm paper `#faf7f0` for long tables. Red `#b3261e` and green `#2f7a45` only for status. |
| **Type** | Palatino for the wordmark and headings, the system sans for text, a monospace for labels and method notes. |
| **Motion** | Staggered de-blur entrances and count-up numbers on the story; the 3D board in the game; the film is code-drawn at 60 fps with motion blur, cut to the voice-over word by word. |
| **Voice** | Plain sentences and one number per claim, each with its method, model and sample beside it. |

---

## 📁 Repository map

| Path | What's there |
|---|---|
| [`rehearsal/`](rehearsal/) | The engine and the web app: world model, economics, 18 actors, rounds, stress test, watcher, board reports (Python standard library only) |
| [`vireon_data/`](vireon_data/) | Atenos's fictional mock data: 31 CSVs, unchanged |
| [`results/`](results/) | The 800-world analysis from CSC Roihu, calibrations and experiments |
| [`showcase/`](showcase/) | The 3D game and nine page styles ([how they're built](showcase/README.md)); the web app serves them at `/game/` and `/styles/` |
| [`reel/`](reel/) | The film's source: a code-drawn edit, the ElevenLabs voice-over and score, and the game capture ([how to render](reel/docs/RENDER.md)) |
| [`media/`](media/) | The film, the earlier reel and teaser, covers and the brand mark |
| [`docs/`](docs/) | [Technical write-up](docs/TECHNICAL.md) · [demo script](docs/DEMO_SCRIPT.md) · [pitch](docs/PITCH.md) · [backtest](docs/BACKTEST.md) · [blind test](docs/BLIND_TEST.md) · [rerun](docs/RERUN.md) · [decision memo](docs/DECISION_MEMO.md) |

---

## 🚀 Run it

Python 3.12, standard library only. Nothing below needs an install or a key.

```bash
python3 rehearsal/test_world.py              # the 148 checks
cd rehearsal && python3 web.py                # the app at http://localhost:8080 (try /story, /game/ and /styles/)
cd rehearsal && python3 run.py --offline --compare
```

Live AI actors use OpenRouter credit (about $0.03-0.05 per three-round run on Claude Haiku). Copy `.env.example` to `.env`, set `OPENROUTER_API_KEY`, then:

```bash
cd rehearsal && python3 run.py --live --spearhead sea --tariff targeted --company llm
```

More options (play an actor yourself, change an assumption, run on vLLM) are in [`docs/TECHNICAL.md`](docs/TECHNICAL.md#run-it).

---

## 🚧 Limits

- **It doesn't forecast.** It measures how robust each plan is and what breaks it.
- **The share gain per €1M is invented and labelled.** So the pages talk in ratios and robustness, and the stress test shows how far that number would have to move to flip the answer.
- **The AI actors have known biases,** and the regulator behaves differently on different models. That's why its effect is a labelled assumption, not a guess.
- **One AI CEO plays the leadership table.** The pre-reads are for the real five-to-eight-person team.

---

## 👥 Team

- **Frank:** the engine, web app, watcher, stress test, story and film (everything in `rehearsal/` except `breakplan.py`, plus `reel/`).
- **Abderahim:**
  - `breakplan.py` (distance to failure);
  - the 800 live worlds on CSC Roihu and their analysis (`results/`);
  - the 3D game and page styles (`showcase/`).

<sub>Built with Claude, Qwen 3.8 on CSC Roihu, Maritime, Vercel and ElevenLabs. Vireon is fictional, and all case data is Atenos's mock data. The only real series is the ECB USD/EUR rate.</sub>
