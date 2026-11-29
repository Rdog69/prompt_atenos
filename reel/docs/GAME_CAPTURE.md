# Game footage for the Rehearse film: instructions for the agent who records it

The film (`reel/film.js`) has five game shots. Until real footage exists, each shows a dashed **GAME FOOTAGE** placeholder card naming the clip. Your job: capture those five clips from the live game as **genuine 60 fps** frame sequences and drop them in. You don't need to touch the edit: the shots are already timed to the voice-over.

The game: https://rehearse-styles.vercel.app/game/ (Abdo's "The Board", three.js). Use **Make the call** mode, move **€6M into Southeast Asia** + **Hold US prices**, and at round 2 choose **"Realign the 2027 pay plan with the spearhead market"**.

## What to capture

| clip | length | what's on screen |
|---|---|---|
| `g_pick` | 2.9 s | the move picker: cursor glides to "€6M into Southeast Asia", clicks, then "Hold US prices", then "Lock in the move" |
| `g_round1` | 10.0 s | round 1 on the wheel: actors' reply cards landing one after another, lines firing from the actors to the AI CEO |
| `g_orbit` | 6.75 s | mid-round, a slow drag-orbit of the wheel while replies land; the "Value of the plan" bar visibly moving |
| `g_round2` | 3.9 s | round 2: the pay plan lands, the sales director's reply ("…SEA effort…") on screen |
| `g_call` | 3.4 s | the round-2 panel "The pay plan just landed. What do you do?", the cursor moving to card 6 "Realign…", clicking |

Exact times in the film are in `PLANNED_SHOTS` in `reel/film.js` (`[clip, filmStart, filmEnd, clipStart, speed]`). Capture each clip a little longer than listed (+1 s) so the edit can trim.

## Output format

```
reel/assets/clips/<clip>/00001.jpg, 00002.jpg, ...     1920x1080 JPEG (quality ~90), 60 fps, numbered from 00001
reel/assets/clips/clips.json
```

`clips.json`:

```json
{ "clips": { "g_pick": { "frames": 234 }, "g_round1": { "frames": 660 }, "g_orbit": { "frames": 465 },
             "g_round2": { "frames": 294 }, "g_call": { "frames": 264 } },
  "shots": [] }
```

`frames` is the number of JPEGs in the folder. Leave `shots` empty to keep the planned edit; fill it (same 5-tuple format) only to change which part of a clip plays where. **Note: `clipFrame()` in film.js reads frames at 30 fps (`t * 30`). If you capture at 60 fps, change that line to `t * 60` in the same commit.**

## How: genuine 60 fps, not screen recording

Playwright's `recordVideo` is capped at 25 fps and was choppy here. Use a **virtual clock**: the game runs on Playwright's clock API (timers, `Date`, `performance.now`, `requestAnimationFrame`), you step it exactly 1000/60 ms, pause and seek every CSS animation to the same virtual time, then screenshot. Every frame is a true frame however slowly the browser renders. A working draft of this is `reel/capture_game.mjs`: it drives the whole playthrough (glides the mouse, clicks, drag-orbits, fast-forwards the dull parts with `skip()`, waits for `#ovDecide` / `#ovResult` to get class `on`) and shoots the clips with `shoot(name, seconds, perFrame)`.

**The blocker we hit:** on this Windows laptop, `page.screenshot()` of a WebGL page in Playwright's default headless shell with `--use-angle=d3d11` took about 10 s per frame (and sometimes timed out); SwiftShader (software) renders the game far too slowly. Before running the full capture, measure one screenshot and try, in order:
1. **Measured fix:** `chromium.launch({ channel: 'chromium', args: ['--use-angle=d3d11', '--ignore-gpu-blocklist'] })` (full Chromium in new headless mode). On this laptop it screenshots a WebGL page on the Intel GPU in **~0.29 s per frame**, where the default headless shell times out and SwiftShader takes ~0.63 s. Change the `chromium.launch(...)` line in `reel/capture_game.mjs` to this and run it.
2. Headed: `headless: false` with the same args (a window opens; leave it alone while it runs).
3. Capture the canvas directly instead of the page: `page.evaluate(() => document.querySelector('canvas').toDataURL('image/jpeg', 0.9))` after each step. Overlays (the reply cards, panels) are HTML, so composite them yourself or prefer option 1/2.
4. On a machine with a discrete GPU or a Mac (ANGLE Metal), the draft script as written should run at a few frames a second.

Target: under 1 s per frame (the five clips are ~2,200 frames).

## Finish

1. Put the five folders and `clips.json` in `reel/assets/clips/`, fix `clipFrame()` to 60 fps if needed.
2. Check a few stills: `node reel/tools/render.mjs --film reel --at 24,30,38,54,58 --gpu` (see the render notes in `reel/docs/RENDER.md`).
3. Re-render the film and remix: see `reel/docs/RENDER.md`.
4. Don't commit the JPEG folders (they're large). They're ignored by `.gitignore` (`reel/assets/clips/g_*/`).
