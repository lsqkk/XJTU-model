"""Bundle control for manual landmarks. Pixels measured on 800/1200 previews."""

from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
import cv2 as cv
import json

base = Path(".cache/park")
views = {}


def project(cam, p):
    x, y, z, yaw, pitch, f, w, h = cam
    a, b = np.deg2rad([yaw, pitch])
    X, Y, Z = np.asarray(p).T[:3]
    X, Y, Z = X - x, Y - y, Z - z
    D = X * np.sin(a) + Y * np.cos(a)
    k = f / (D * np.cos(b) - Z * np.sin(b))
    return np.array(
        [
            w / 2 + (X * np.cos(a) - Y * np.sin(a)) * k,
            h / 2 - (Z * np.cos(b) + D * np.sin(b)) * k,
        ]
    ).T


def back(cam, u, v, level=-5.4):
    x, y, z, yaw, pitch, f, w, h = cam
    a, b = np.deg2rad([yaw, pitch])
    dx = (u - w / 2) / f
    dy = (h / 2 - v) / f
    d = np.cos(b) + dy * np.sin(b)
    t = (z - level) / (np.sin(b) - dy * np.cos(b))
    return np.array(
        [
            x + (np.sin(a) * d + dx * np.cos(a)) * t,
            y + (np.cos(a) * d - dx * np.sin(a)) * t,
        ]
    )


def fit(key, guess, pts, ref):
    h, w = cv.imread(str(base / (ref + ".jpg"))).shape[:2]
    pts = np.array(pts)

    def err(q):
        return (project([*q, w, h], pts) - pts[:, 3:]).ravel()

    sol = least_squares(err, guess, loss="soft_l1", f_scale=5)
    cam = [*sol.x, w, h]
    views[key] = cam
    print(
        key,
        np.round(sol.x, 2),
        "rms",
        np.round(np.mean(err(sol.x) ** 2) ** 0.5, 1),
        "dy",
        np.round(err(sol.x)[1::2]),
    )


if __name__ == "__main__":
    for number, path in enumerate(
        sorted(Path("videos/photos/xingqing-palace-park").glob("*.jpg")), 1
    ):
        if number not in (1, 10, 21):
            continue
        a = cv.imread(str(path))
        h, w = a.shape[:2]
        cv.imwrite(
            str(base / f"p{number}.jpg"),
            cv.resize(a, (800, round(800 * h / w)), interpolation=cv.INTER_AREA),
            [1, 98],
        )
        if number == 10:
            cv.imwrite(
                str(base / "p10s.jpg"),
                cv.resize(a, (400, 960), interpolation=cv.INTER_AREA),
                [1, 98],
            )
    for n, i in [(831, 822), (832, 103), (901, 519)]:
        a = cv.imread(str(base / f"{n}-{i}.jpg"))
        cv.imwrite(
            str(base / f"r{n}.jpg"),
            cv.resize(a, (1200, 675), interpolation=cv.INTER_AREA),
            [1, 98],
        )
    fit(
        "terrace",
        [0, 1080, 146, 180, 22, 1050],
        [
            (0, 793, -5, 391, 949),
            (0, 738, 10, 394, 761),
            (0, 642, -5, 397, 664),
            (0, 519, 5, 397, 561),
            (0, 433, 2, 398, 526),
            (0, 0, 43, 402, 407),
            (0, -240, 85, 402, 340),
            (-26, 642, -5, 454, 663),
            (26, 642, -5, 341, 663),
            (15, 738, 3, 351, 802),
            (-15, 738, 3, 440, 802),
        ],
        "p1",
    )
    fit(
        "north",
        [0, 1510, 455, 180, 40, 930],
        [
            (0, 793, -5, 396, 600),
            (0, 738, 10, 398, 532),
            (0, 642, -5, 397, 460),
            (0, 519, 5, 397, 380),
            (0, 433, 2, 397, 326),
            (0, 0, 43, 396, 169),
            (0, -240, 85, 396, 93),
            (64, 990, 17, 302, 833),
            (400, 465, -5, 41, 347),
            (-400, 465, -5, 745, 348),
            (-110, 865, -5, 555, 687),
            (160, 745, 5, 203, 544),
        ],
        "p21",
    )
    fit(
        "axis",
        [-4, 380, 130, 0, 42, 810],
        [
            (0, 519, 6, 621, 334),
            (-18, 512, 1, 546, 365),
            (18, 512, 1, 697, 365),
            (-75, 510, 0, 304, 365),
            (75, 510, 0, 945, 365),
            (0, 642, -5, 614, 130),
            (-25, 642, -5, 537, 132),
            (25, 642, -5, 690, 132),
            (0, 465, -5, 625, 576),
            (0, 448, -5, 627, 634),
        ],
        "r831",
    )
    fit(
        "west",
        [28, 418, 130, -16, 36, 1004],
        [
            (0, 519, 6, 600, 610),
            (-75, 510, 0, 190, 551),
            (0, 642, -5, 738, 258),
            (-25, 642, -5, 642, 243),
            (25, 642, -5, 838, 274),
            (0, 738, 9, 800, 63),
            (-160, 620, -5, 100, 182),
            (0, 537, -5, 640, 528),
            (0, 609, -5, 701, 348),
        ],
        "r832",
    )
    fit(
        "skyline",
        [2, 318, 96, 2, 11, 792],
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
        "r901",
    )
    for name in ["north", "terrace"]:
        for y in [519, 642, 738, 793, 990]:
            print(name, y, project(views[name], [[0, y, -5]]).round())
    (base / "cameras.json").write_text(json.dumps(views))
