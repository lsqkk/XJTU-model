"""Linux GPU rental runner. Use with motion.py, motion-cut.json, xingqing-campus.blend."""

import argparse
import json
from pathlib import Path
import os
import subprocess
import concurrent.futures

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("action", choices=["test", "render", "plan"])
p.add_argument("--cards", type=int, choices=[1, 2, 3, 4], default=1)
p.add_argument("--width", type=int, default=1920)
p.add_argument("--samples", type=int, default=16)
p.add_argument("--blender", default="blender")
args = p.parse_args()


def file(name, sub):
    return next(path for path in (Path(name), Path(sub) / name) if path.exists())


scene = file("xingqing-campus.blend", ".")
script = file("motion.py", "engineering/scripts")
cut = json.loads(file("motion-cut.json", "gallery/film").read_text("utf8"))
jobs = sorted(cut, key=lambda q: -q["frames"])
if args.action == "test":
    jobs = [q for q in jobs if q["name"] in ("passage", "court", "atrium", "bridge")]
groups = [[] for _ in range(args.cards)]
loads = [0] * args.cards
for q in jobs:
    i = loads.index(min(loads))
    groups[i].append(q["name"])
    loads[i] += q["frames"]
print("Frame allocation", loads, flush=True)


def worker(i):
    cmd = [
        args.blender,
        "-b",
        str(scene),
        "-t",
        str(max(2, len(os.sched_getaffinity(0)) // args.cards))
        if hasattr(os, "sched_getaffinity")
        else "0",
        "--python-exit-code",
        "1",
        "-P",
        str(script),
        "--",
        str(args.width),
        str(args.samples),
        "gpu",
        str(i),
    ]
    if args.action == "test":
        cmd.append("bench")
    cmd.extend(groups[i])
    if args.action == "plan":
        print(cmd)
        return
    log = Path(f"{args.action}-gpu-{i}.log")
    with log.open("w", encoding="utf8") as f:
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
        )
        for line in proc.stdout:
            f.write(line)
            if line.startswith(
                ("RESULT", "Rendering on", "Saved:", "Error:", "RuntimeError:")
            ):
                print(i, line.rstrip(), flush=True)
                f.flush()
        if proc.wait():
            raise RuntimeError(f"See {log}")


with concurrent.futures.ThreadPoolExecutor(args.cards) as pool:
    list(pool.map(worker, range(args.cards)))
if args.action == "render":
    root = Path("engineering/film-work/frames") / f"{args.width}-{args.samples}"
    for job in cut:
        for i in range(job["frames"]):
            path = root / job["name"] / f"{i:04d}.png"
            if not path.exists() or path.stat().st_size < 3000:
                raise RuntimeError(f"Missing {path}")
    print("Complete", sum(loads), "frames")
