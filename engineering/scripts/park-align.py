"""Transform local SfM to model coordinates, anchored by level ground and image controls."""

import numpy as np
import json
from pathlib import Path
from scipy.optimize import least_squares

root = Path(".cache/park")
cams = json.load(open(root / "cameras.json"))


def align(idx, name, key, pts):
    d = json.load(open(root / (idx + ".json")))
    ar = np.load(root / (idx + ".npy"))
    P, c = d["images"][name + ".jpg"]
    P = np.array(P)
    f, cx, cy, k = c
    f *= 0.75
    q = ar[:, :3] @ P[:, :3].T + P[:, 3]
    cam = np.array(cams[key][:5])

    def basis(v):
        a, b = np.radians(v[3:5])
        return np.array(
            [
                [np.cos(a), -np.sin(a), 0],
                [-np.sin(a) * np.sin(b), -np.cos(a) * np.sin(b), -np.cos(b)],
                [np.sin(a) * np.cos(b), np.cos(a) * np.cos(b), -np.sin(b)],
            ]
        )

    def err(v):
        a = np.array(pts)
        p = (a[:, :3] - v[:3]) @ basis(v).T
        n = p[:, :2] / p[:, 2:]
        return (
            n * f * (1 + k * (n * n).sum(1)[:, None]) + [600, 337.5] - a[:, 3:]
        ).ravel()

    v = least_squares(err, cam, loss="soft_l1", f_scale=6).x
    print(key, v.round(2), np.round(err(v)))
    rel = q @ basis(v)
    depth = -rel[:, 2]
    good = (ar[:, 6] < 1.6) & (ar[:, 7] >= 3) & (depth > 0)
    mode = np.histogram(depth[good], bins=250, range=(0, 20))
    peak = mode[1][mode[0].argmax()] + 0.04
    scale = (v[2] + 5.4) / peak
    world = rel * scale + v[:3]
    print(
        "depth",
        np.percentile(depth[good], [5, 25, 50, 75, 95]),
        peak,
        "height",
        np.percentile(world[good, 2], [5, 25, 50, 75, 95]),
    )
    np.save(root / (key + "-xyz.npy"), np.c_[world[good], ar[good, 3:]])
    for frame in ["832-0103", "902-0019"]:
        if frame + ".jpg" not in d["images"]:
            continue
        R = np.array(d["images"][frame + ".jpg"][0])
        center = (-R[:, :3].T @ R[:, 3]) @ P[:, :3].T + P[:, 3]
        axes = R[:, :3] @ P[:, :3].T @ basis(v)
        a, b, z = axes[2]
        pose = [
            *(center @ basis(v) * scale + v[:3]),
            np.degrees(np.arctan2(a, b)),
            np.degrees(np.arcsin(-z)),
            f,
            1200,
            675,
        ]
        print(frame, np.round(pose, 2))
        if frame.startswith("832"):
            cams["west"] = pose
    cams[key] = [*v, f, 1200, 675]


align(
    "park/0",
    "831-0822",
    "axis",
    [
        (0, 519, 5.9, 621, 333),
        (-18, 512, 2, 546, 364),
        (18, 512, 2, 697, 364),
        (-75, 510, 0, 302, 367),
        (75, 510, 0, 945, 367),
        (0, 642, -5, 614, 131),
        (-25, 642, -5, 537, 132),
        (25, 642, -5, 690, 132),
        (0, 462, -5, 625, 572),
        (0, 448, -5, 627, 634),
        (0, 476, -5, 625, 518),
    ],
)
align(
    "park/1",
    "901-0519",
    "skyline",
    [
        (0, 519, 6, 571, 510),
        (0, 642, -5, 576, 418),
        (0, 738, 10, 578, 334),
        (64, 989, 14, 660, 260),
        (-160, 620, -5, 138, 440),
        (161, 746, 7, 859, 336),
        (0, 462, -5, 560, 639),
        (-75, 510, 1, 338, 542),
        (75, 510, 1, 804, 535),
    ],
)
json.dump(cams, open(root / "aligned.json", "w"))
