"""Encode the ordered PNG sequence with no transforms or interpolation."""

import json
from pathlib import Path
import subprocess, sys

cut = json.loads(Path("motion-cut.json").read_text("utf8"))
width, samples = map(int, sys.argv[1:3]) if len(sys.argv) > 1 else (1920, 16)
root = Path("engineering/film-work/frames") / f"{width}-{samples}"
files = [root / q["name"] / f"{k:04d}.png" for q in cut for k in range(q["frames"])]
for f in files:
    if not f.exists() or f.stat().st_size < 3000:
        raise RuntimeError(f"Missing {f}")
height = round(width * 17 / 80) * 2
cmd = [
    "ffmpeg",
    "-v",
    "error",
    "-y",
    "-framerate",
    "24",
    "-f",
    "image2pipe",
    "-c:v",
    "png",
    "-i",
    "-",
    "-loop",
    "1",
    "-framerate",
    "24",
    "-t",
    "4",
    "-i",
    "end.png",
    "-i",
    "music.wav",
    "-filter_complex",
    f"[0:v]setsar=1,format=yuv420p[a];[1:v]scale={width}:{height},setsar=1,format=yuv420p,fade=in:d=0.5,fade=out:st=3.4:d=0.6[b];[a][b]concat=n=2:v=1:a=0[v]",
    "-map",
    "[v]",
    "-map",
    "2:a",
    "-c:v",
    "libx264",
    "-preset",
    "fast",
    "-crf",
    "16",
    "-c:a",
    "aac",
    "-b:a",
    "224k",
    "-movflags",
    "+faststart",
    "xingqing-motion.mp4",
]
with subprocess.Popen(cmd, stdin=subprocess.PIPE) as p:
    for f in files:
        p.stdin.write(f.read_bytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError("Encoding failed")
