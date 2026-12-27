"""0127. Drawn contours use a 330 x 420 local grid. Store only private build inputs."""

from pathlib import Path

import cv2 as cv
import numpy as np

root = Path(__file__).resolve().parents[3]
out = root / ".cache/r2"
out.mkdir(exist_ok=True, parents=True)
video = cv.VideoCapture(str(next((root / "videos/actual-shooting").glob("*0127*.MP4"))))


def read(t):
    video.set(0, t * 1000)
    ok, a = video.read()
    assert ok and a.shape[:2] == (2160, 3840)
    return a


def put(name, a):
    cv.imencode(".png", a)[1].tofile(out / (name + ".png"))


def rectify(t, points, w, h):
    return cv.warpPerspective(
        read(t),
        cv.getPerspectiveTransform(
            np.float32(points).reshape(4, 2) * 5,
            np.float32([[0, 0], [w, 0], [w, h], [0, h]]),
        ),
        (w, h),
    )


panels = [
    (116, [347, 50, 421, 64, 422, 280, 346, 280]),
    (119, [552, 91, 624, 94, 648, 331, 567, 333]),
    (139, [333, 154, 399, 144, 401, 371, 323, 370]),
    (139, [526, 122, 613, 111, 647, 357, 547, 356]),
]
for i, (t, quad) in enumerate(panels):
    a = rectify(t, quad, 384, 1120)
    if i == 3:
        alt = rectify(137, [299, 183, 375, 194, 375, 401, 301, 404], 384, 1120)

        # Different branches obscure opposite edges. Register common carved details.
        def gray(a):
            return cv.cvtColor(a, cv.COLOR_BGR2GRAY)

        sift = cv.SIFT_create()
        k, d = sift.detectAndCompute(gray(a), None)
        points_alt, e = sift.detectAndCompute(gray(alt), None)
        pairs = [
            m
            for m, n in cv.BFMatcher().knnMatch(e, d, k=2)
            if m.distance < 0.72 * n.distance
        ]
        H, inliers = cv.findHomography(
            np.float32([points_alt[m.queryIdx].pt for m in pairs]),
            np.float32([k[m.trainIdx].pt for m in pairs]),
            cv.RANSAC,
            4,
        )
        assert inliers.sum() > 8
        alt = cv.warpPerspective(alt, H, (384, 1120), borderMode=cv.BORDER_REPLICATE)
        alt = cv.convertScaleAbs(alt, alpha=np.median(a[:300]) / np.median(alt[:300]))
        y, x = np.indices((1120, 384))
        weight = np.clip((x - 100) / 32, 0, 1) * np.clip((y - 275) / 40, 0, 1)
        a = np.uint8(a * (1 - weight[:, :, None]) + alt * weight[:, :, None])
    a = np.clip(a.astype(float) * 160 / np.median(a), 0, 255).astype("uint8")
    put(f"panel-{i}", a)
    # Luminance relief is an appearance aid, not a measured depth.
    gray = cv.cvtColor(a, cv.COLOR_BGR2GRAY)
    z = np.clip(
        (gray.astype(float) - cv.GaussianBlur(gray, (0, 0), 22)) / 100 + 0.5, 0, 1
    )
    np.save(
        out / f"panel-{i}.npy", cv.resize(z, (55, 159), interpolation=cv.INTER_AREA)
    )
figures = [
    (
        109,
        (1700, 566, 2900, 2080),
        """16 44 130 27 136 21 148 20 154 24 283 12 290 7 314 8 319 14 308 24 287 24 282 18 152 31 147 45 150 90 176 114 184 112 183 99 190 86 202 81 212 86 218 100 215 111 226 126 239 130 264 96 268 100 245 135 253 143 261 166 271 191 266 214 247 232 253 280 248 280 251 313 249 348 241 384 253 403 241 410 225 407 227 380 224 334 213 285 209 321 212 376 205 397 181 401 180 395 194 381 185 334 184 280 165 270 177 246 149 271 144 267 167 237 161 225 162 200 132 183 139 168 163 182 164 143 152 158 133 161 120 155 111 161 115 146 128 143 142 145 153 131 132 96 130 44 134 33 16 50""",
    ),
    (
        117,
        (2440, 592, 3168, 1568),
        """21 417 20 383 51 357 65 298 91 239 101 226 100 168 69 160 74 140 114 85 168 79 165 46 178 26 206 15 225 20 235 41 218 91 251 108 259 137 288 137 299 116 306 119 301 136 310 140 310 146 300 146 300 156 320 163 313 184 306 185 313 212 304 227 273 234 311 256 306 285 261 328 261 352 290 376 314 379 315 408 325 417""",
    ),
    (
        138.5,
        (600, 1080, 1464, 2064),
        """9 413 20 346 32 325 21 310 31 269 18 231 31 206 49 172 69 161 81 119 70 109 73 89 91 82 100 90 79 97 89 106 99 82 94 55 86 65 80 59 86 41 104 39 110 48 127 53 126 65 144 53 192 51 238 32 263 23 292 30 274 56 285 67 273 73 238 118 186 118 180 149 200 180 236 263 198 246 203 298 193 403""",
    ),
    (
        140,
        (1630, 840, 2580, 1895),
        """95 418 95 400 119 397 109 372 91 368 95 341 51 340 43 298 59 282 79 229 43 247 35 220 35 163 7 146 6 136 49 149 66 117 81 108 83 139 104 157 110 101 119 84 148 68 138 37 148 13 165 10 178 24 175 69 201 87 214 143 205 180 225 150 240 140 241 120 254 130 261 108 273 125 275 141 300 140 329 129 319 146 290 164 296 225 284 245 259 235 276 287 284 287 272 337 241 341 245 359 229 377 227 397 247 401 248 418""",
    ),
]
for i, (t, (x, y, u, v), points) in enumerate(figures):
    a = cv.resize(read(t)[y:v, x:u], (660, 840))
    mask = np.zeros((420, 330), np.uint8)
    pts = np.fromstring(points, dtype=int, sep=" ").reshape(-1, 2)
    cv.fillPoly(mask, [pts.astype("int32")], 255)
    if i == 1:
        cv.fillPoly(
            mask,
            [np.int32([[257, 147], [292, 146], [277, 157], [277, 178], [264, 180]])],
            0,
        )
    # Preserve narrow details, remove background fringes without painting new markings.
    a = np.clip(
        a.astype(float) * 204 / np.median(a[cv.resize(mask, (660, 840)) > 128]), 0, 250
    ).astype("uint8")
    put(f"figure-{i}", a)
    depth = cv.distanceTransform(mask, cv.DIST_L2, 5)
    depth = np.sqrt(np.maximum(depth, 0)) * 1.4
    depth = cv.GaussianBlur(depth, (0, 0), 1)
    np.save(out / f"figure-{i}.npy", np.where(mask[::2, ::2], depth[::2, ::2], 0))
for t, key, q, w, h in [
    (402, "software", [320, 268, 412, 272, 410, 288, 321, 285], 480, 92),
    (440, "west-one", [416, 300, 430, 307, 430, 318, 417, 313], 99, 68),
    (101, "east-a", [326, 288, 491, 284, 503, 335, 325, 341], 842, 295),
    (101, "east-b", [556, 278, 766, 264, 766, 355, 556, 350], 1024, 398),
    (132, "aqua", [218, 201, 298, 201, 302, 231, 219, 231], 373, 145),
    (118, "bark", [229, 117, 256, 117, 248, 227, 216, 227], 124, 512),
    (116, "plinth", [471, 310, 551, 304, 554, 392, 464, 406], 388, 435),
]:
    put(key, rectify(t, q, w, h))
