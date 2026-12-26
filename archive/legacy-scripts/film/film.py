"""Rebuild the campus cut from the current .blend. Run in project venv."""

import argparse
import hashlib
import os
from pathlib import Path
import runpy
import subprocess

root = Path(__file__).resolve().parents[2]
os.chdir(root)
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--blender", default="../大连建模/blender-4.5.3-windows-x64/blender.exe")
p.add_argument("--native", action="store_true", help="Render every frame with Cycles")
p.add_argument("--samples", type=int)
p.add_argument("--width", type=int)
p.add_argument("--output", default="gallery/film/xingqing-recut.mp4")
args = p.parse_args()
width = args.width or (2400 if args.native else 1120)
samples = args.samples or (32 if args.native else 5)
assert width >= 640 and samples > 0
scene = Path("xingqing-campus.blend")
render = Path(__file__).with_name("film-render.py")
edit = render.with_name("film-edit.py")
key = hashlib.sha256()
for src in (scene, render, edit, render.with_name("december-review.py")):
    with src.open("rb") as f:
        for chunk in iter(lambda: f.read(2**20), b""):
            key.update(chunk)
work = (
    Path("engineering/film-work")
    / f"{key.hexdigest()[:12]}-{width}-{samples}-{int(args.native)}"
)
os.environ.update(
    FILM_NATIVE=str(int(args.native)), FILM_WORK=str(work), FILM_OUTPUT=args.output
)
cut = runpy.run_path(str(edit))
spec = []
for name, beats, *_ in cut["shots"]:
    count = beats * cut["fps"] // 2 if args.native else cut["counts"].get(name, 2)
    spec.append(f"{name}:{count}")
subprocess.run(
    [
        args.blender,
        "-b",
        str(scene),
        "--python-exit-code",
        "1",
        "-P",
        str(render),
        "--",
        str(width),
        str(samples),
        *spec,
    ],
    check=True,
)
cut["main"]()
