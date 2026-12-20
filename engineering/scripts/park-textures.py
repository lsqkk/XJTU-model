"""Rectified local material samples. Coordinates refer to 800 px photos and 1200 px UAV previews."""

import cv2 as cv
import numpy as np
from pathlib import Path

out = Path(".cache/park")
files = sorted(Path("videos/photos/xingqing-palace-park").glob("*.jpg"))


def sample(name, src, quad, w, h):
    path = files[src - 1] if isinstance(src, int) else out / (src + ".jpg")
    a = cv.imread(str(path))
    p = np.float32(quad) * a.shape[1] / (800 if isinstance(src, int) else 1200)
    t = cv.getPerspectiveTransform(
        p, np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]])
    )
    crop = cv.warpPerspective(a, t, (w, h), flags=cv.INTER_CUBIC)
    cv.imwrite(str(out / (name + ".png")), crop)


sample("tablet", 24, [(241, 264), (551, 252), (559, 385), (250, 391)], 640, 260)
sample("ribbon", 24, [(39, 149), (737, 114), (736, 182), (40, 212)], 1024, 94)
sample("bracket", 24, [(566, 225), (712, 221), (735, 381), (550, 386)], 300, 274)
sample("beam", 22, [(228, 337), (362, 347), (359, 410), (229, 406)], 308, 136)
sample("rail", 22, [(226, 410), (364, 416), (364, 451), (224, 447)], 384, 94)
sample("door", 22, [(318, 455), (356, 455), (356, 576), (319, 576)], 110, 320)
sample("pavilion", 11, [(364, 459), (423, 458), (423, 491), (364, 492)], 174, 94)
sample("pantile", 22, [(13, 250), (357, 282), (382, 331), (14, 306)], 720, 112)
sample("roof", "831-822", [(570, 334), (675, 334), (680, 363), (565, 363)], 340, 96)
sample("lotus", "832-103", [(50, 130), (141, 103), (147, 118), (57, 148)], 300, 51)
sample("granite", "831-822", [(470, 422), (509, 422), (510, 437), (467, 437)], 130, 85)
sample("lawn", "832-103", [(196, 350), (270, 362), (251, 410), (165, 390)], 260, 170)
sample("flower", "831-822", [(597, 404), (647, 404), (647, 437), (597, 437)], 160, 103)
for i, (left, t, r, b) in enumerate(
    [
        (480, 151, 511, 210),
        (601, 149, 629, 218),
        (86, 203, 113, 282),
        (334, 146, 349, 206),
        (177, 194, 203, 268),
        (748, 156, 777, 220),
        (864, 171, 882, 218),
        (543, 151, 565, 194),
    ]
):
    sample(
        "facade" + str(i),
        "901-519",
        [(left, t), (r, t), (r, b), (left, b)],
        int((r - left) * 3.2),
        int((b - t) * 3.2),
    )
board = np.full((640, 800, 3), 45, np.uint8)
for i, f in enumerate(sorted(out.glob("*.png"))[:25]):
    a = cv.imread(str(f))
    h, w = a.shape[:2]
    k = min(156 / w, 108 / h)
    a = cv.resize(a, None, fx=k, fy=k)
    x = i % 5 * 160
    y = i // 5 * 128
    board[y : y + a.shape[0], x : x + a.shape[1]] = a
    cv.putText(board, f.stem, (x, y + 122), 0, 0.45, (215, 230, 240))
cv.imwrite(str(out / "samples.jpg"), board)

sample("doorway", 18, [(285, 347), (411, 348), (411, 472), (284, 472)], 332, 325)
sample("upper", 18, [(278, 200), (429, 200), (429, 253), (275, 253)], 402, 145)
sample("carving", 18, [(224, 314), (439, 315), (438, 340), (222, 339)], 496, 57)
sample("gable", 18, [(300, 142), (406, 142), (406, 182), (300, 182)], 290, 110)
sample("blue", 3, [(274, 681), (481, 698), (478, 731), (274, 712)], 460, 76)
sample("cloud", 3, [(399, 981), (574, 983), (573, 1036), (398, 1034)], 340, 102)
sample("blue-sign", 3, [(377, 566), (466, 583), (454, 623), (365, 609)], 228, 105)
sample("round", 14, [(365, 414), (414, 436), (400, 542), (348, 526)], 147, 323)
sample("round-truss", 14, [(101, 372), (250, 376), (252, 441), (96, 441)], 310, 143)
sample("round-window", 14, [(57, 839), (103, 839), (102, 976), (51, 975)], 117, 345)
sample("carved-walk", 2, [(368, 799), (424, 800), (280, 1031), (121, 1021)], 264, 752)
sample("courtyard", 2, [(509, 812), (712, 820), (791, 994), (436, 987)], 661, 456)
sample("relief", 12, [(132, 320), (521, 314), (723, 502), (94, 541)], 756, 385)
sample("eave-end", 14, [(75, 599), (269, 604), (268, 646), (74, 646)], 454, 106)
sample("slate", 18, [(628, 257), (730, 259), (759, 320), (642, 317)], 276, 140)
sample("railing", 13, [(327, 625), (384, 592), (385, 623), (326, 660)], 160, 90)
sample("air", 1, [(0, 0), (799, 0), (799, 298), (0, 298)], 1536, 574)
sample("mountains", 10, [(0, 0), (799, 0), (799, 390), (0, 390)], 1080, 526)
sample("tiles2", 22, [(222, 271), (425, 288), (452, 338), (246, 319)], 404, 102)
sample("concrete", 15, [(579, 1136), (726, 1136), (795, 1311), (555, 1311)], 456, 389)
