"""Private 0127 rectification. Coordinates are on a 768 x 432 proxy."""

from pathlib import Path

import cv2 as cv
import numpy as np

root = Path(__file__).resolve().parents[3]
out = root / ".cache/r2"
out.mkdir(parents=True, exist_ok=True)
v = cv.VideoCapture(str(next((root / "videos/actual-shooting").glob("*0127*.MP4"))))


def take(name, w, h, points):
    dst = np.float32([(0, 0), (w, 0), (w, h), (0, h)])
    a = cv.warpPerspective(
        frame,
        cv.getPerspectiveTransform(np.float32(points).reshape(4, 2) * 5, dst),
        (w, h),
    )
    cv.imencode(".png", a)[1].tofile(out / (name + ".png"))


def read(t):
    global frame
    v.set(0, t * 1000)
    ok, frame = v.read()
    assert ok and frame.shape[:2] == (2160, 3840)


read(39)
read(118)
take("masonry", 490, 414, [115, 47, 213, 50, 208, 132, 111, 129])
read(140)
take("panel", 424, 1200, [118, 108, 201, 109, 172, 353, 80, 352])
read(305)
take("materials", 134, 1130, [454, 147, 474, 154, 484, 375, 462, 378])
take("granite", 180, 768, [411, 152, 446, 145, 448, 303, 412, 305])
read(335)
take(
    "white",
    139,
    906,
    [2265 / 5, 1126 / 5, 2375 / 5, 1152 / 5, 2467 / 5, 2017 / 5, 2335 / 5, 2007 / 5],
)
take("brass", 110, 620, [415, 245, 435, 249, 442, 370, 421, 369])
read(340)
read(380)
take("mba", 1450, 450, [240, 131, 512, 146, 525, 237, 227, 227])
take("centre", 240, 112, [632, 42, 672, 45, 677, 69, 637, 66])
take("round", 360, 360, [344, 102, 418, 103, 418, 173, 344, 172])

read(16)
take("shop", 790, 163, [278, 373, 409, 397, 414, 424, 276, 409])
read(138)
take("panel-left", 328, 967, [311, 220, 353, 209, 352, 409, 298, 409])
read(118)
take("panel-mid", 245, 1170, [628, 67, 664, 70, 686, 305, 647, 305])
read(380)
take("render", 393, 256, [26, 179, 112, 180, 108, 228, 23, 229])
read(340)
take("west", 135, 78, [65, 245, 84, 237, 80, 253, 59, 259])
read(340)
take("glass", 211, 352, [525, 181, 563, 171, 581, 253, 542, 262])
read(305)
take("centre-signs", 1360, 264, [37, 12, 393, 127, 391, 184, 20, 90])
read(380)
take("directory", 245, 499, [457, 289, 499, 291, 509, 382, 465, 381])
read(39)
take("store-end", 1320, 204, [349, 264, 641, 269, 651, 313, 400, 310])
read(28)
take("way", 135, 1100, [453, 206, 472, 201, 483, 424, 462, 421])
read(305)
take("foyer", 1480, 945, [7, 145, 349, 195, 355, 404, 5, 429])
take("canopy", 415, 702, [428, 0, 508, 0, 516, 145, 479, 159])
read(380)
take("passage", 215, 525, [328, 328, 369, 329, 369, 431, 326, 431])
read(410)
take("step", 410, 51, [228, 351, 309, 351, 309, 360, 228, 360])
