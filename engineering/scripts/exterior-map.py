"""OSM ground masks and planting plan. Run from the project root."""

import os
import json
import sys
import cv2 as cv
import numpy as np

sys.path.insert(0, "engineering/scripts")
os.chdir("engineering/maps")
from geo import r, ways  # noqa: E402

os.chdir("../..")
rng = np.random.default_rng(901)
a = np.zeros((2500, 2200), np.uint8)
park = a.copy()
routes = []
banks = []
structures = []
for e, (p, t) in zip(r.findall("way"), ways):
    p = p + [2.4, -260]
    x, y = p.mean(0)
    q = np.int32(np.round(p + [1100, 850]))
    key = e.get("id")
    if t.get("leisure") == "park" and y > 500 and abs(x) < 300:
        cv.fillPoly(park, [q], 1)
    if (
        key == "142432437"
        or key
        in "482218970 1256857017 1256857045 1273989307 1273989306 1273989305 1273989312".split()
    ):
        banks.append(p.tolist())
    if "building" in t:
        cv.fillPoly(a, [q], 1)
        if 1290 < y < 1570 and abs(x) < 775 and len(p) > 3:
            structures.append(
                [
                    p.tolist(),
                    int(t.get("building:levels", "0"))
                    if t.get("building:levels", "").isdigit()
                    else 0,
                ]
            )
    if "highway" in t:
        h = t["highway"]
        w = {
            "primary": 14,
            "secondary": 11,
            "tertiary": 8,
            "footway": 2.5,
            "path": 2,
            "steps": 3,
        }.get(h, 5.4)
        cv.polylines(a, [q], False, 1, int(w + 2))
        if (abs(x) > 385 or y > 449 or y < -630) and (
            w >= 8 or t.get("bridge") == "yes" or (y > 490 and abs(x) < 390)
        ):
            routes.append([p.tolist(), w, t.get("bridge") == "yes"])
water = a * 0
assert len(banks) == 8 and max(map(len, banks)) == 224
cv.fillPoly(water, [np.int32(np.array(max(banks, key=len)) + [1100, 850])], 1)
for p in banks:
    if len(p) != 224:
        cv.fillPoly(water, [np.int32(np.array(p) + [1100, 850])], 0)
a |= water
cv.rectangle(a, (1087, 1340), (1113, 1607), 1, -1)
cv.rectangle(a, (1015, 1328), (1185, 1376), 1, -1)
cv.rectangle(a, (985, 1387), (1029, 1432), 1, -1)
cv.ellipse(a, (1100, 1492), (41, 25), 0, 0, 360, 1, -1)
cv.line(a, (1028, 1492), (1172, 1492), 1, 7)
d = cv.distanceTransform(1 - a, 1, 5)
trees = []
for i in range(80000):
    x, y = rng.integers([-770, -620], [770, 1430])
    if abs(x) < 395 and y < 492:
        continue
    if d[y + 850, x + 1100] < 3:
        continue
    inside = bool(park[y + 850, x + 1100])
    if not inside and (abs(x) < 390 and y < 1160 or rng.random() < 0.76):
        continue
    if inside and np.sin(x / 25) + np.cos(y / 32) < -1 and rng.random() < 0.84:
        continue
    h = rng.uniform(7, 19) if inside else rng.uniform(8, 15)
    trees.append([int(x), int(y), round(h, 2), inside])
    cv.circle(d, (1100 + int(x), 850 + int(y)), int(h * 0.53) if inside else 10, 0, -1)
print(len(trees), len(structures), len(routes), [len(p) for p in banks], park.sum())
json.dump([banks, routes, trees, structures], open("exterior-map.json", "w"))
