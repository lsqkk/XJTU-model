"""Edit in half-second beats. Source images are rendered by film-render.py."""

import cv2 as cv
import numpy as np
import subprocess, imageio_ffmpeg, os
from pathlib import Path
from film_score import score
from PIL import Image, ImageFont, ImageDraw

work = Path(os.environ.get("FILM_WORK", "engineering/film-work"))
output = Path(os.environ.get("FILM_OUTPUT", "gallery/film/xingqing.mp4"))
native = os.environ.get("FILM_NATIVE") == "1"
fps = 24
W, H = 1280, 544
if native:
    W, H = 1920, 816
# shot, beats, start/end lens multiplier, horizontal and vertical framing, bank
shots = [
    ("WestPark", 6, 1.6, 1.11, 0.52, 0.5, 9),
    ("Portal", 5, 1.46, 1.61, 0.462, 0.41, 0),
    ("0", 4, 1.16, 1.02, 0.48, 0.5, -2),
    ("Math", 4, 1.04, 1.24, 0.5, 0.48, 0),
    ("EastPark", 5, 1.09, 1.38, 0.49, 0.49, -7),
    ("Bridge", 6, 1.04, 1.14, 0.5, 0.54, 0),
    ("Pool", 6, 1.26, 1.02, 0.49, 0.5, 0),
    ("Front", 4, 1.04, 1.22, 0.5, 0.51, 0),
    ("25", 3, 1.22, 1.04, 0.5, 0.48, 0),
    ("23", 5, 1.04, 1.17, 0.5, 0.54, 2),
    ("Lib", 6, 1.17, 1.02, 0.49, 0.5, 0),
    ("Library", 3, 1.55, 1.72, 0.52, 0.27, 0),
    ("Track", 4, 1.05, 1.21, 0.5, 0.5, -5),
    ("YifuAir", 5, 1.16, 1.02, 0.48, 0.52, 3),
    ("Yifu", 3, 1.02, 1.23, 0.5, 0.49, 0),
    ("Engineering", 4, 1.17, 1.02, 0.5, 0.5, 0),
    ("EEntrance", 3, 1.03, 1.2, 0.5, 0.5, 0),
    ("56", 3, 1.16, 1.02, 0.5, 0.5, 0),
    ("57", 3, 1.43, 1.63, 0.625, 0.5, 0),
    ("42", 4, 1.04, 1.18, 0.5, 0.5, -2),
    ("44", 3, 1.34, 1.21, 0.5, 0.4, 0),
    ("34", 4, 1.04, 1.19, 0.49, 0.53, -2),
    ("30", 4, 1.07, 1.27, 0.46, 0.38, 3),
    ("AtriumRun", 2, 1.06, 1.08, 0.5, 0.5, -3),
    ("11", 3, 1.2, 1.03, 0.5, 0.5, -3),
    ("15", 2, 2.11, 2.25, 0.43, 0.82, 0),
    ("Wenzhi", 4, 1.03, 1.16, 0.5, 0.5, 4),
    ("Compass", 3, 1.12, 1.03, 0.5, 0.48, 0),
    ("Print", 2, 1.31, 1.42, 0.579, 0.5, -2),
    ("Fire", 2, 1.12, 1.02, 0.5, 0.5, 2),
    ("Paper", 5, 1.04, 1.21, 0.5, 0.5, 0),
    ("Orbit", 11, 1.47, 1.29, 0.50, 0.675, -2),
    ("Ring", 3, 1.16, 1.34, 0.5, 0.58, -3),
    ("Flight", 5, 1.72, 1.09, 0.5, 0.5, 5),
    ("Hill", 5, 1.44, 1.22, 0.56, 0.59, -5),
    ("Field", 5, 1.39, 1.2, 0.47, 0.45, 4),
    ("Museum", 4, 1.05, 1.18, 0.5, 0.48, 0),
    ("Hall", 4, 1.29, 1.15, 0.5, 0.37, 0),
    ("South", 8, 1.16, 1.02, 0.5, 0.55, 0),
]
counts = {"Flight": 32, "AtriumRun": 10, "Orbit": 12}
cv.setNumThreads(4)


def source(name, i):
    p = work / f"{name}-{i:03}.png"
    im = cv.imread(str(p))
    if im is None:
        raise FileNotFoundError(p)
    return im


def parallax(a, b):
    # Camera moves along local +X, -Z. Estimate a smooth inverse-depth
    # field from the stereo pair. Reproject only the first exposure so
    # disocclusions never dissolve across facade details or typography.
    h, w = a.shape[:2]

    def grey(im):
        return cv.resize(
            cv.cvtColor(im, cv.COLOR_BGR2GRAY), (512, 266), interpolation=cv.INTER_AREA
        )

    dis = cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
    v = dis.calc(grey(a), grey(b), None)[:, :, 0]
    # Suppress unreliable matches on repeated grids and nearby occluders.
    v = np.clip(-v, 0, 36)
    v = cv.GaussianBlur(
        cv.resize(v, (48, 25), interpolation=cv.INTER_AREA), (9, 9), 2.2
    )
    return cv.resize(v, (w, h), interpolation=cv.INTER_CUBIC) * w / 512


def orbit_flow(a, b):
    # Small baseline between actual camera positions. Smooth motion over
    # repeated window grids, reserving the unwarped frames for key positions.
    dis = cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)

    def gray(im):
        return cv.cvtColor(im, cv.COLOR_BGR2GRAY)

    a, b = gray(a), gray(b)
    return [
        cv.GaussianBlur(dis.calc(x, y, None), (9, 9), 2) for x, y in ((a, b), (b, a))
    ]


Y, X = np.mgrid[:H, :W].astype("f")
X -= W / 2
Y -= H / 2


def sequence(shot):
    name, beats, z0, z1, cx, cy, roll = shot
    length = beats * fps // 2
    motion = name in counts
    a = source(name, 0)
    h, w = a.shape[:2]
    if (
        not native
        and not motion
        and name
        not in (
            "Portal",
            "Print",
            "57",
            "15",
            "Library",
            "44",
            "34",
            "Front",
            "Math",
            "Museum",
            "EEntrance",
        )
    ):
        depth = parallax(a, source(name, 1))
    else:
        depth = None
    last = -1
    for k in range(length):
        t = k / (length - 1)
        u = 0.65 * t + 0.35 * t * t * (3 - 2 * t)
        z = z0 + (z1 - z0) * u
        if native:
            a = source(name, k)
        elif name == "Orbit":
            pos = u * (counts[name] - 1)
            j = min(int(pos), counts[name] - 2)
            f = pos - j
            if j != last:
                a, b = source(name, j), source(name, j + 1)
                ab, ba = orbit_flow(a, b)
                last = j
        elif motion:
            # Continuous native frames during the actual traversal. Optical
            # push into frame zero, accelerating to the recorded flight.
            n = counts[name]
            lead = length - n
            j = max(0, k - lead)
            a = source(name, j)
            if k < lead:
                z = z0 * (0.87 + 0.13 * (k / lead) ** 2) if name == "Flight" else z0
            else:
                z = z0 + (z1 - z0) * j / (n - 1)
            if name == "Flight":
                cy = 0.48 + 0.08 * min(1, j / 18)
        angle = np.deg2rad(roll * (2 * u - 1))
        scale = w / (W * z)
        c, d = np.cos(angle) * scale, np.sin(angle) * scale
        mx = (X * c - Y * d).astype("f")
        my = (X * d + Y * c).astype("f")
        pan = 0.033 * (2 * u - 1) if not motion else 0
        mx += np.clip((cx + pan) * w, -mx.min() + 1, w - mx.max() - 2)
        my += np.clip(cy * h, -my.min() + 1, h - my.max() - 2)
        if depth is not None:
            delta = cv.remap(depth, mx, my, cv.INTER_LINEAR) * (0.31 * (u - 0.5))
            my -= delta * (my / h - 0.5) * 0.29
            mx += delta
        if name == "Orbit" and not native:

            def move(im, v, fraction):
                field = cv.remap(v, mx, my, cv.INTER_LINEAR)
                return cv.remap(
                    im,
                    mx - field[:, :, 0] * fraction,
                    my - field[:, :, 1] * fraction,
                    cv.INTER_CUBIC,
                    borderMode=cv.BORDER_REFLECT,
                )

            yield cv.addWeighted(move(a, ab, f), 1 - f, move(b, ba, 1 - f), f, 0)
        else:
            yield cv.remap(a, mx, my, cv.INTER_CUBIC, borderMode=cv.BORDER_REFLECT)


def main():
    output.parent.mkdir(exist_ok=True, parents=True)
    total = sum(q[1] for q in shots) * 0.5
    starts = np.cumsum([0] + [q[1] * 0.5 for q in shots])
    accents = [
        starts[i]
        for i, q in enumerate(shots)
        if q[0]
        in (
            "Portal",
            "Pool",
            "Lib",
            "Track",
            "AtriumRun",
            "Orbit",
            "Flight",
            "Hill",
            "South",
        )
    ]
    score(work / "music.wav", total + 4, accents)
    card = Image.new("RGB", (W * 2, H * 2), (6, 10, 14))
    draw = ImageDraw.Draw(card)
    font = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 53)
    draw.text(
        (W, H),
        "github.com/lsqkk/XJTU-model",
        fill=(236, 237, 232),
        font=font,
        anchor="mm",
    )
    logo = np.array(card.resize((W, H), Image.Resampling.LANCZOS))[:, :, ::-1].copy()
    cmd = [
        imageio_ffmpeg.get_ffmpeg_exe(),
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "-s",
        f"{W}x{H}",
        "-r",
        str(fps),
        "-i",
        "-",
        "-i",
        str(work / "music.wav"),
        "-c:v",
        "libx264",
        "-threads",
        "4",
        "-preset",
        "veryfast",
        "-crf",
        "16",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "224k",
        "-movflags",
        "+faststart",
        str(output),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as enc:
        for i, shot in enumerate(shots):
            print(starts[i], shot[0], flush=True)
            for k, frame in enumerate(sequence(shot)):
                fade = min(
                    1,
                    (k + 1) / 16 if i == 0 else 1,
                    (shot[1] * 12 - k) / 24 if i == len(shots) - 1 else 1,
                )
                if fade < 1:
                    frame = cv.convertScaleAbs(frame, alpha=fade)
                enc.stdin.write(frame.tobytes())
        for k in range(96):
            enc.stdin.write(
                cv.convertScaleAbs(logo, alpha=min(1, k / 12, (95 - k) / 15)).tobytes()
            )
        enc.stdin.close()
        assert enc.wait() == 0
    cap = cv.VideoCapture(str(output))
    assert cap.get(7) == int(fps * (total + 4))
    print(total + 4, "seconds", output.stat().st_size)


if __name__ == "__main__":
    main()
