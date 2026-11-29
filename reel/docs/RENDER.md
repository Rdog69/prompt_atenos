# Rendering the Rehearse film

Run everything from the project root (`C:\Users\frank\source\repos\strategy`). Needs Node, ffmpeg and the dev dependencies (`npm install`).

Fonts (not committed: they're Windows system fonts): copy `C:\Windows\Fonts\pala.ttf` to `reel/fonts/display.ttf`, `palai.ttf` to `display-italic.ttf`, `segoeui.ttf` to `ui.ttf`, `segoeuib.ttf` to `ui-bold.ttf`.

## Picture

```
node reel/tools/render_canvas.mjs --film reel --workers 3 --samples 4        # full film -> out/reel/video_16x9.mp4 (~20 min)
node reel/tools/render_canvas.mjs --film reel --at 24,30,54 --samples 1       # stills  -> out/reel/stills/
node reel/tools/render_canvas.mjs --film reel --every 4 --samples 1           # contact sheet -> out/reel/contact.png
node reel/tools/render_canvas.mjs --film reel --from 22 --to 42 --samples 4   # a section as video
```

`render_canvas.mjs` reads each frame straight from the film's canvas (`toBlob`) instead of taking page screenshots: on this laptop's Intel GPU, Playwright's headless shell can't screenshot a WebGL page (it times out). It launches Chromium with `--use-angle=d3d11` so three.js runs on the GPU (~0.24 s a frame with 4-sample motion blur). The skill's own `reel/tools/render.mjs` (copied from motion-reel, with the D3D11 flag added) still works for 2-D-only films.

## Sound

The voice is ElevenLabs (`reel/voice.mjs`, key in `.env` as `ELEVENLABS_API_KEY`, set up by `npx -y @elevenlabs/cli@latest onboard init`):

```
node reel/voice.mjs voices                                                     # premade voices
node reel/voice.mjs tts JBFqnCBsd6RMkjVDRZzb reel/audio/script.txt reel/audio/vo/take_george.mp3   # George, with timestamps
node reel/voice.mjs music reel/audio/music_prompt.txt 86 reel/audio/score_eleven.mp3              # the score
node reel/voice.mjs stt <audio>                                                # transcribe, to check every word
```

After a new take, rebuild the word timings (`reel/assets/vo_words.json`, voice starts at 2.5 s) and the film re-times itself. The mix (voice delayed 2.5 s, score side-chain ducked under it, mastered to -14 LUFS / -1 dBTP):

```
ffmpeg -y -i reel/audio/vo/take_george.mp3 -af "adelay=2500|2500,aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur=86.04,highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,equalizer=f=3500:t=q:w=1.2:g=2" -t 86.04 reel/audio/vo.wav
ffmpeg -y -i reel/audio/music.wav -i reel/audio/vo.wav -filter_complex "[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.85[m];[1:a]asplit=2[v1][v2];[m][v1]sidechaincompress=threshold=0.02:ratio=6:attack=30:release=400:makeup=1[md];[md][v2]amix=inputs=2:weights='1 1.6':normalize=0,afade=t=out:st=84.3:d=1.7,loudnorm=I=-14:TP=-1:LRA=9[a]" -map "[a]" -ar 48000 -t 86.04 reel/audio/mix.wav
```

## Final

```
ffmpeg -y -i out/reel/video_16x9.mp4 -i reel/audio/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest out/reel/rehearse-film.mp4
```

Then copy it to `media/rehearse-film.mp4` and redeploy (Vercel serves `media/` statically).
