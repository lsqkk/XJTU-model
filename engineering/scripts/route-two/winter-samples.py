"""Local 4K evidence only. Proxy coordinates 768 by 432."""

from pathlib import Path
import cv2 as cv
import numpy as np

root = Path(__file__).resolve().parents[3]
out = root / ".cache/winter"
out.mkdir(exist_ok=True, parents=True)
v = cv.VideoCapture(str(next((root / "videos/actual-shooting").glob("*0127*.MP4"))))
cv.setRNGSeed(127)


def frame(t):
    v.set(0, t * 1000)
    ok, a = v.read()
    assert ok and a.shape[:2] == (2160, 3840)
    return a


def put(name, a):
    cv.imencode(".png", a)[1].tofile(out / (name + ".png"))


def transform(q, w, h):
    return cv.getPerspectiveTransform(
        np.float32(q).reshape(4, 2) * 5, np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    )


# Exclude trunks, bicycles, pedestrians, bench and wall top. Keep uncovered stone blank.
def sample(t, rects):
    a = frame(t)
    mask = np.zeros(a.shape[:2], np.uint8)
    for x, y, u, z in rects:
        mask[5 * y : 5 * z, 5 * x : 5 * u] = 255
    pts, d = cv.SIFT_create(contrastThreshold=0.022).detectAndCompute(
        cv.cvtColor(a, cv.COLOR_BGR2GRAY), mask
    )
    return a, mask, np.float32([p.pt for p in pts]), d


a, m, p, d = sample(
    100,
    [
        (217, 289, 237, 326),
        (288, 283, 406, 320),
        (306, 320, 365, 334),
        (402, 282, 448, 329),
        (440, 307, 455, 338),
        (496, 273, 550, 314),
        (504, 314, 557, 331),
        (540, 272, 704, 351),
        (647, 266, 703, 333),
        (695, 284, 741, 351),
    ],
)
for t, rects in [
    (
        101.5,
        [
            (362, 296, 397, 330),
            (461, 289, 546, 333),
            (525, 286, 647, 335),
            (616, 284, 668, 342),
            (656, 304, 678, 349),
        ],
    ),
    (
        98,
        [
            (313, 294, 399, 323),
            (369, 292, 435, 322),
            (412, 290, 443, 330),
            (498, 283, 610, 336),
            (548, 281, 609, 351),
        ],
    ),
    (
        92,
        [
            (428, 265, 483, 304),
            (461, 274, 504, 303),
            (481, 280, 513, 320),
            (579, 280, 661, 321),
            (608, 254, 661, 301),
            (684, 247, 764, 288),
        ],
    ),
]:
    b, n, q, e = sample(t, rects)
    matches = [
        i
        for i, j in cv.BFMatcher().knnMatch(e, d, k=2)
        if i.distance < 0.72 * j.distance
    ]
    x = np.float32([q[i.queryIdx] for i in matches])
    y = np.float32([p[i.trainIdx] for i in matches])
    H, good = cv.findHomography(x, y, cv.RANSAC, 4)
    print(t, len(matches), good.sum(), flush=True)
    if good.sum() < 12:
        continue
    keep = cv.warpPerspective(n, H, (3840, 2160)) == 255
    b = cv.warpPerspective(b, H, (3840, 2160))
    overlap = keep & (m > 0)
    gain = np.median(a[overlap]) / np.median(b[overlap])
    sel = keep & (m == 0)
    a[sel] = np.clip(b[sel] * gain, 0, 255)
    m[sel] = 255
H = transform([213, 286, 748, 259, 751, 355, 208, 351], 2410, 360)
mask = cv.warpPerspective(m, H, (2410, 360))
wall = cv.warpPerspective(a, H, (2410, 360))
mask[:28] = 0
mask[280:, 1360:1660] = 0
mask[:55, 925:1110] = 0
mask[170:, 300:600] = 0
mask[248:, 860:1210] = 0
mask[:, 2350:] = 0
alpha = np.minimum(
    cv.distanceTransform((mask == 255).astype("uint8"), cv.DIST_L2, 5) / 24, 1
)[:, :, None]
wall = (wall * alpha + (1 - alpha) * [74, 68, 64]).astype("uint8")
put("frieze", wall)
np.save(
    out / "height.npy",
    cv.resize(
        cv.GaussianBlur(cv.cvtColor(wall, cv.COLOR_BGR2GRAY), (0, 0), 4),
        (482, 72),
        interpolation=cv.INTER_AREA,
    ),
)
put(
    "lobby",
    cv.warpPerspective(
        frame(307),
        transform([217, 201, 676, 192, 683, 427, 206, 429], 1850, 1050),
        (1850, 1050),
    ),
)
# The panel is stationary. Handles move across it as the camera walks north.
size = (1230, 930)


def panel(t, q):
    return cv.warpPerspective(frame(t), transform(q, *size), size)


front = panel(307, [310, 216, 554, 214, 568, 416, 299, 412])
left = panel(305, [66, 183, 288, 216, 282, 373, 24, 403])


# Match corners of the text, never synthesize missing strokes.
def register(a):
    sift = cv.SIFT_create(contrastThreshold=0.015)
    m = np.zeros(front.shape[:2], np.uint8)
    m[265:750] = 255
    i, d = sift.detectAndCompute(a, m)
    j, e = sift.detectAndCompute(front, m)
    matches = [
        (i[p.queryIdx].pt, j[p.trainIdx].pt)
        for p, q in cv.BFMatcher().knnMatch(d, e, k=2)
        if p.distance < 0.74 * q.distance
    ]
    x, y = np.float32(matches).transpose(1, 0, 2)
    h, keep = cv.findHomography(x, y, cv.RANSAC, 3)
    print("panel", keep.sum())
    assert keep.sum() >= 20
    return cv.warpPerspective(a, h, size)


a = register(left)
b = register(panel(308, [196, 227, 432, 225, 448, 431, 174, 431]))
for x, u, y, z, im in [(175, 278, 149, 363, a), (267, 316, 149, 363, b)]:
    mask = np.zeros(front.shape[:2], "uint8")
    mask[round(2.5 * y) : round(2.5 * z), round(2.5 * x) : round(2.5 * u)] = 255
    alpha = cv.GaussianBlur(mask, (0, 0), 6)[:, :, None] / 255
    delta = np.percentile(front[mask > 0], 80, axis=0) - np.percentile(
        im[mask > 0], 80, axis=0
    )
    front[:] = np.clip((1 - alpha) * front + alpha * (im + delta), 0, 255)
put("screen", front)
