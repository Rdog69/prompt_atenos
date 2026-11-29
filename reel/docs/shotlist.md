# Rehearse: the film (v2, Apple-grade)
~75 s · 16x9 1920x1080 · 60 fps · voice-led
Voice: ElevenLabs `eleven_v4`, calm narrator (script: docs/vo_script.md), words aligned to the frame
Score: ElevenLabs `music_v2_5`, instrumental, composed to the cut; beat grid measured from the track (beats.py --track)
Rule of the look: one idea per shot. Black-navy space, a single gold accent, the story's serif for every line the viewer
reads, real product only (the story, the stress test, Abdo's 3-D board). Camera moves are slow, precise and eased in
log space; nothing pops, everything lands. Type appears as the voice says it, then gets out of the way.

## Look
- Ground: `#05080f` → `#0b1a33` radial, very fine film grain in post. Accent `#d9b45b` only. Ink `#f3efe6`.
- Type: Iowan Old Style / Palatino (display), system sans (UI). Headlines 96-140 px, tracked -1 %.
- 3-D: three.js sets with one key light, soft rim, RoomEnvironment reflections, bloom only on gold emissives.
- Product screens float as glass cards (rounded 28 px, 0.6 % edge highlight, soft contact shadow, shallow depth of field).

| # | VO (section) | Shot | Picture | Motion | Out |
|---|---|---|---|---|---|
| 1 | Hook: "Every big move gets an answer…" | **The constellation** | 3-D: a gold core in darkness; 18 nodes ignite one by one as the VO lists customers / rivals / your own people | camera dollies in on a slow arc; nodes spring on, lines draw from the core | "Usually after you've committed." The lines snap taut, everything dims to the core |
| 2 | Problem: "Vireon has one meeting…" | **Two markets** | extruded USA and Southeast Asia slabs (real outlines), lit from above; "€6M" counts up in serif; "15%" stamps onto the US slab | camera glides from the US across the Pacific to Asia (one continuous move) | the slabs drop away, the core rises |
| 3 | Product: "Rehearse plays the move before you make it…" | **The product** | the wordmark, then the story's product chapter on a glass card; "18 AI actors · code computes every euro" as two clean supers | card tilts up from 12° to 0° and settles; supers land on "eighteen" and "every euro" | push through the card into the board |
| 4 | Game: "You're the CEO. Round one… round two, it's your call." | **The board** | Abdo's real 3-D board (Playwright footage) on a large glass card: replies landing, the wheel orbiting, then the round-2 panel | slow push-in; on "your call" cut to the panel | the panel's "Realign" card highlights in gold |
| 5 | Finding: "And the AI found what nobody told it…" | **The quote** | black frame; the sales director's line types on in serif: "My pay is therefore highest when I focus on the US."; then "356 of 400" counts up, the Asia map draws behind | words appear on their spoken syllables; count-up eases out | the number shrinks to a footnote |
| 6 | Recommendation: "Put the money in the US, and hold prices…" | **The answer** | the stress-test page on a glass card; the line "Put the €6M in the US. Hold prices." isolated in serif; the distributor's node pulses on the constellation | card slides in from right, type de-blurs | wipe by the constellation |
| 7 | Surprise: "The cautious hedge? That's the trap." | **3 → 2** | huge serif "3", an arrow draws, "2" drops with weight; a link in the constellation snaps | hold, then a single hit on "trap" | cut on the hit |
| 8 | Trust: "We tested it on Vireon's own past price moves…" | **Proof** | four numbers in a row on black: 6 of 6 · 8 of 8 · 2 models · 148 checks, each landing on the VO; "and we publish where it's wrong" in mute ink | counters roll, one per beat | fade to the core |
| 9 | Close: "Rehearse. See the response before you move." | **End card** | the logo assembles from the constellation; "See the response *before* you move." (gold "before"); rehearse-ochre.vercel.app | the 18 nodes converge into the mark | hold 2.5 s, music resolves |

Sound: the score dips 8-10 dB under the voice (mix.mjs ducking); soft hits on the node ignitions, the "15%" stamp, the "3 → 2" drop and the end card.
Delivery: final.mp4 (16x9, 60 fps, -14 LUFS), poster.png, contact sheets; hosted at /media/rehearse-film.mp4.
