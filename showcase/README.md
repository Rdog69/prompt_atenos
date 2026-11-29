# Showcase: the 3D game and nine page styles

Live: **https://rehearse-styles.vercel.app/** (picker) · **https://rehearse-styles.vercel.app/game/** (the game). The main app serves the same files at **https://rehearse-ochre.vercel.app/styles/** and **/game/**.

Everything here is static HTML built from the engine's own outputs. No LLM calls, no API keys.

## The Board (`site/game/`)

**Two modes (Sun 29 Nov):**
- **Make the call** is the default: Frank's recorded Claude Haiku branches, all 20 moves including US final assembly. The AI CEO plays round 1; round 2 is the player's call; round 3 is the recorded branch for that call. The end screen charts every call: where it ended, what it looked like before anyone reacted, and the floor. You can rewind to round 2 and try another call. Data comes from `src/export_branches.py`, one compact file per move in `site/game/branches/`, about 30 KB each.
- **Beat the odds** is the 800 Qwen worlds with the guess, as before.
- **Demo preset: `/game/?demo`** for the judge's 1:30 slot.
  - It opens straight on "pick a move" (Make the call), at 4× speed with auto rounds on.
  - Rounds are condensed: the board reacts at once and one "at a glance" panel lists every actor's move. Only the key voices speak in full: the AI CEO's reasoning and the sales director in rounds 2 and 3.
  - Measured: about 22 s from the move to the round-2 call, and about 16 s from the call to the result.

**3D:**
- A miniature diorama: figurines for people, buildings for organisations, one model per customer sector. The regulator is a see-through hologram while its effect is switched off.
- Studio lighting, soft shadows, sharp anti-aliased edges and a radar sweep. A spotlight follows the speaker, and snow falls from December.
- If a machine renders under 30 fps, the game automatically drops resolution and shadow detail, then the glow.
- **Performance (Sun 29 Nov, ~03:00)**, measured in Chromium on an M1 Pro with uncapped frame rate while a game plays at 4×:
  - 1440×900 Retina: 54 fps → 124 fps, slow frames 140 → 0, worst frame 300 ms → 16 ms;
  - 2560×1440 Retina: 23 fps → 100 fps.

  How:
  - a pixel budget of about 3.4M rendered pixels, at most 1.5× device pixel ratio;
  - each piece's static meshes merged into one draw call per material;
  - soft shadows re-rendered only while something moves;
  - every effect's shader compiled and every card texture uploaded at load;
  - no live blur behind the HUD; hover hit-testing against invisible cylinders;
  - a 3 KB `meta.json` to start, with the 1.5 MB Qwen worlds loaded only for Watch mode.


**Beat the odds, in detail:** pick where the €6M goes (4 options) and how to answer the tariff (4 options), guess how often that move falls 25% short, then watch three rounds while the 18 actors and the AI CEO react. The points below apply to both modes unless they mention the Qwen worlds.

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
python3 src/export_branches.py <rehearsal dir on frank/rehearsal-engine> site/game/branches
```

`export_game.py` needs the 16 `replay-noreg` files from the Roihu runs, which are not in git (about 80 MB).
