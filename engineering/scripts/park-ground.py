"""Enforce ground masks and derive local canopy heights and an orthorectified ground material."""

import numpy as np
import cv2 as cv
import json
import sys
import os
from pathlib import Path
from scipy.optimize import least_squares

root = Path(".cache/park")
cams = json.load(open(root / "aligned.json"))
old = json.load(open(root / "cameras.json"))
cams["skyline"] = old["skyline"]


def fitphoto(name, key, points, guess):
    a = cv.imread(str(root / (name + ".jpg")))
    h, w = a.shape[:2]

    def err(q):
        x, y, z, ya, p, f = q
        A, B = np.radians([ya, p])
        X, Y, Z, u, v = np.array(points).T
        X = X - x
        Y = Y - y
        Z = Z - z
        d = X * np.sin(A) + Y * np.cos(A)
        k = f / (d * np.cos(B) - Z * np.sin(B))
        return np.r_[
            w / 2 + (X * np.cos(A) - Y * np.sin(A)) * k - u,
            h / 2 - (Z * np.cos(B) + d * np.sin(B)) * k - v,
        ]

    sol = least_squares(err, guess, loss="soft_l1")
    print(key, sol.x, err(sol.x))
    cams[key] = [*sol.x, w, h]


fitphoto(
    "p10s",
    "lake",
    [
        (0, 790, -5, 197, 550),
        (0, 737, 10, 197, 526),
        (0, 642, -5, 199, 494),
        (0, 462, -5, 200, 450),
        (0, 0, 43, 201, 350),
        (0, -240, 85, 201, 312),
        (64, 990, 14, 141, 662),
        (0, 1190, 0, 200, 897),
        (-160, 620, -5, 270, 490),
        (400, 460, -5, 10, 449),
    ],
    [0, 1470, 420, 180, 27, 530],
)
json.dump(cams, open(root / "review.json", "w"))
sys.path.insert(0, str(Path("engineering/scripts").resolve()))
os.chdir("engineering/maps")
from geo import r, ways  # noqa: E402

os.chdir("../..")
a = np.zeros((910, 900), np.uint8)
water = a.copy()
coast = []
for e, (p, t) in zip(r.findall("way"), ways):
    p = p + [2.4, -260]
    q = np.int32(p + [450, -350])
    key = e.get("id")
    if (
        key == "142432437"
        or key
        in "482218970 1256857017 1256857045 1273989307 1273989306 1273989305 1273989312".split()
    ):
        coast.append(p.tolist())
    if "building" in t:
        cv.fillPoly(a, [q], 1)
    if "highway" in t:
        cv.polylines(a, [q], False, 1, 3 if t["highway"] in ["path", "footway"] else 7)
for i, p in enumerate(sorted(coast, key=len, reverse=True)):
    cv.fillPoly(water, [np.int32(np.array(p) + [450, -350])], int(i == 0))
a |= water
cv.rectangle(a, (432, 140), (468, 447), 1, -1)
cv.rectangle(a, (369, 126), (531, 171), 1, -1)
cv.ellipse(a, (450, 292), (39, 24), 0, 0, 360, 1, -1)
shore = cv.distanceTransform(1 - water, 2, 5)
space = cv.distanceTransform(1 - a, 2, 5)
rng = np.random.default_rng(822)
trees = []


def plant(x, y, h, k, r):
    X, Y = round(x) + 450, round(y) - 350
    if not (0 < X < 900 and 0 < Y < 910) or space[Y, X] < 1.5:
        return
    trees.append([float(x), float(y), float(h), k])
    cv.circle(space, (X, Y), r, 0, -1)


pts = np.load(root / "axis-xyz.npy")
for x, y, z, R, G, B, e, n in sorted(pts, key=lambda p: -p[2]):
    if (
        500 < y < 798
        and -244 < x < 150
        and -2 < z < 19
        and G > R * 1.035
        and G > B * 1.08
        and e < 1.1
        and n >= 3
    ):
        plant(x, y, np.clip(z + 6, 4, 21), "survey", 6)
print("survey", len(trees))
for i in range(24000):
    x, y = rng.integers([-367, 500], [368, 1168])
    d = shore[y - 350, x + 450]
    if 1.8 < d < 6.2 and rng.random() < 0.37:
        plant(x, y, rng.uniform(7.5, 14), "willow", 10)
    elif d > 1.6 and (d < 18 or (abs(x) < 173 and y < 777)) and rng.random() < 0.43:
        plant(x, y, rng.uniform(1.2, 4.2), "shrub", 4)
for i in range(14500):
    x, y = rng.integers([-385, 499], [386, 1160])
    d = shore[y - 350, x + 450]
    if 1 < d < 7:
        plant(x, y, rng.uniform(0.7, 2.1), "shrub", 2)
print("all", len(trees))
json.dump([trees, coast], open(root / "plants.json", "w"))
# Rectify aerial pixels onto paved ground only; reject grass, shadows, cars, people and roofs.
for key, img, box in [
    ("forecourt", "831-822", (-76, 76, 482, 509)),
    ("walk", "832-103", (-8, 8, 528, 615)),
]:
    x, y, z, yaw, pit, f, w, h = cams["axis" if key == "forecourt" else "west"]
    left, r, b, t = box
    W, H = int((r - left) * 12), int((t - b) * 12)
    X, Y = np.meshgrid(np.linspace(left, r, W), np.linspace(t, b, H))
    X -= x
    Y -= y
    A, B = np.deg2rad([yaw, pit])
    D = X * np.sin(A) + Y * np.cos(A)
    Z = -5.33 - z
    k = f / (D * np.cos(B) - Z * np.sin(B))
    dx = (X * np.cos(A) - Y * np.sin(A)) * k
    dy = -(Z * np.cos(B) + D * np.sin(B)) * k
    K = 1 + 0.02835 * (dx * dx + dy * dy) / f**2
    src = cv.imread(str(root / (img + ".jpg")))
    a = cv.remap(
        src,
        np.float32((600 + dx * K) * 3.2),
        np.float32((337.5 + dy * K) * 3.2),
        cv.INTER_CUBIC,
    )
    hsv = cv.cvtColor(a, cv.COLOR_BGR2HSV)
    ok = (hsv[:, :, 1] < 43) & (hsv[:, :, 2] > 144)
    base = cv.resize(cv.imread(str(root / "granite.png"))[:47, :100], (W, H))
    base = cv.addWeighted(base, 0.52, cv.GaussianBlur(base, (5, 5), 0), 0.48, 0)
    base[ok] = a[ok]
    cv.imwrite(str(root / (key + ".png")), base)
    print(key, ok.mean())
