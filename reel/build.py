"""Assemble the long reel: animated story chapters (frame-exact captures), real game footage and product pages,
joined with slides and fades, over the synthesized bed.  py -3 reel/build.py <storyframes dir> <game.webm> <music.wav> <out.mp4>"""
import os
import subprocess
import sys
import tempfile

FR, XF = 30, 0.4
frames, game, music, out = sys.argv[1:5]
S, G = "reel/assets/shots", "reel/assets/game"
work = tempfile.mkdtemp(prefix="reelbuild_")

# (kind, source, seconds)
PLAN = [("ch", 0, 3), ("ch", 1, 3.5), ("ch", 2, 3.5), ("clip", (95, 2), 4), ("still", f"{G}/step_04_tariff.png", 2.5),
        ("ch", 3, 3), ("clip", (360, 2), 4), ("clip", (612, 1), 3), ("ch", 4, 4), ("ch", 5, 4),
        ("still", f"{S}/page_stress_viewport.png", 3), ("clip", (286, 2), 4), ("ch", 6, 4), ("clip", (545, 2), 4),
        ("ch", 7, 3.5), ("ch", 8, 3.5), ("ch", 9, 3), ("ch", 10, 3), ("clip", (466, 2), 4), ("ch", 11, 2.5),
        ("still", "reel/cover/cover_16x9.png", 4)]
ENC = ["-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(FR)]


def run(args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


segs = []
for k, (kind, src, d) in enumerate(PLAN):
    o = os.path.join(work, f"{k:02d}.mp4")
    n = round(d * FR)
    if kind == "ch":
        run(["-framerate", str(FR), "-i", os.path.join(frames, f"ch{src:02d}_%04d.png"), "-frames:v", str(n),
             "-vf", "scale=1920:1080,format=yuv420p", *ENC, o])
    elif kind == "clip":
        start, speed = src
        run(["-ss", str(start), "-t", str(d * speed), "-i", game, "-an", "-vf",
             f"setpts=PTS/{speed},fps={FR},scale=2112:1188,crop=1920:1080:'96*(1-t/{d})':'54*(1-t/{d})',format=yuv420p",
             "-t", str(d), *ENC, o])
    else:
        run(["-loop", "1", "-t", str(d), "-i", src, "-frames:v", str(n), "-vf",
             f"scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,"
             f"zoompan=z='1+0.07*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1920x1080:fps={FR},format=yuv420p",
             *ENC, o])
    segs.append((o, d, kind))

# transitions: page to page slides left; into or out of game footage it's a soft fade; the end card fades through black
inputs, chain, last, t = [], [], "[0:v]", 0.0
for o, _, _ in segs:
    inputs += ["-i", o]
for k in range(1, len(segs)):
    prev_kind, kind = segs[k - 1][2], segs[k][2]
    tr = ("fadeblack" if k == len(segs) - 1 else "fade" if "clip" in (prev_kind, kind) else "smoothleft")
    t += segs[k - 1][1] - XF
    lab = f"[v{k}]"
    chain.append(f"{last}[{k}:v]xfade=transition={tr}:duration={XF}:offset={t:.3f}{lab}")
    last = lab
total = sum(d for _, d, _ in segs) - XF * (len(segs) - 1)
inputs += ["-i", music]
chain.append(f"[{len(segs)}:a]atrim=0:{total:.3f},afade=t=in:d=0.05,afade=t=out:st={total - 2.5:.3f}:d=2.5,"
             f"loudnorm=I=-14:TP=-1[a]")
run([*inputs, "-filter_complex", ";".join(chain), "-map", last, "-map", "[a]", *ENC, "-c:a", "aac", "-b:a", "192k",
     "-t", f"{total:.3f}", out])
print(f"{out}: {total:.1f} s, {len(segs)} segments")
