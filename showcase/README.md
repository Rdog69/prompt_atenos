# Showcase: the 3D game and nine page styles

Live: **https://rehearse-styles.vercel.app/** (picker) · **https://rehearse-styles.vercel.app/game/** (the game)

Everything here is static HTML built from the engine's own outputs. No LLM calls, no API keys.

## The Board (`site/game/`)

A 3D game where you play Vireon's CEO. You pick where the €6M goes (4 options) and how to answer the tariff (4 options), guess how often that move falls 25% short, then play three rounds while the 18 actors and the AI CEO react.

- **Every line is a recorded reply** from the 800 live worlds (Qwen 3.8 27B on CSC Roihu, `replay-noreg`, regulator effect switched off). Each play draws one of 10 worlds per move, picked across the range of outcomes. The fall-short counts per move match `priors.LIVE_BROKEN` exactly (e.g. `us:hold` 3/50, `sea:hold` 16/50).
- **Reading pace:** one speaker at a time in a dialogue box, timed to the length of the text. Space or click goes to the next speaker, P pauses. A transcript drawer keeps every line.
- **The end screen ends on what to agree, not a score.** It shows the near-miss line (where the value dipped, why, and whether it recovered). Then it shows the pre-agreed response from `/stress` step 3 (owner, deadline, cost, what to watch) and links to `/stress`, `/watch` and `/memo` on `rehearse-ochre.vercel.app`.
- **Second-model results are stated where they disagree:** realigned SEA fell 25% short in 21 of 30 Haiku worlds; on Haiku, 25 of 30 sales directors cut effort.
- **Engine quirk, hidden in the game:** under "hold US prices" the AI CEO is still offered "waive X% of the surcharge" (a no-op). The game shows "No change this round" instead. Fixing the option list in the engine removes it at the source.
- **Achievement badges are off by default** (for a strategy audience). `?badges=1` turns them on.
- **Accessibility:** the option cards form a labelled radio group, the 16-move grid cells are buttons with labels, and the game respects reduced motion.
- **Running it locally:** it needs an http server, because it fetches `game.json`: `python3 -m http.server -d showcase/site 8000`, then open `/game/`.
- **three.js 0.187** is vendored in `site/game/lib/` (MIT, licence included).

## Nine styles (`site/<style>/`)

The same ten-section page (every number from the engine) in nine looks: signal, glass, terrain, editions, boot, wordmark, grid, atenos, chauffeur. Each one carries the standouts in Frank's prominence order:
- the AI sales director's quote and what it saw;
- the 400-world grid;
- the watcher date slider;
- the two-bets tariff slider and the register-row receipt;
- the heatmap, Step 6 and the timeline;
- trust, misses first.

Local fonts in `site/fonts/` are OFL (BBH Bartle, Dela Gothic One, HK Grotesk Wide); the rest load from Google Fonts.

## Rebuilding (`src/`)

```
python3 src/export_content.py <rehearsal dir> src/content.json      # page numbers and quotes from the engine
python3 src/build.py                                                  # writes site/<style>/ and site/index.html
python3 src/export_game.py <rehearsal dir> <runs/replay-noreg> site/game/game.json
```

`export_game.py` needs the 16 `replay-noreg` files from the Roihu runs, which are not in git (about 80 MB).
