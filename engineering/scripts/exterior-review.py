"""Create private comparison boards directly from the indexed source clips."""

import cv2 as cv
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

out = Path("gallery/review/exterior")


def ssim(x, y):
    def blur(z):
        return cv.GaussianBlur(z, (11, 11), 1.5)[5:-5, 5:-5]

    a, b = [cv.cvtColor(z, cv.COLOR_BGR2GRAY).astype(float) for z in (x, y)]
    u, v = blur(a), blur(b)
    return np.mean(
        (2 * u * v + 6.5025)
        * (2 * (blur(a * b) - u * v) + 58.5225)
        / (
            (u * u + v * v + 6.5025)
            * (blur(a * a) + blur(b * b) - u * u - v * v + 58.5225)
        )
    )


font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 20)
for name, title in [
    ("831-97", "兴庆宫南门与咸宁西路"),
    ("832-15", "西南水湾与椭圆池"),
    ("901-79", "兴庆湖与北侧天际线"),
    ("848-30", "兴庆路沿线与东侧楼群"),
    ("848-4", "校园东侧街区与主楼"),
]:
    i, t = map(int, name.split("-"))
    cap = cv.VideoCapture(str(next(Path("videos/raw").glob(f"*/*0{i}.MP4"))))
    frame = int(cap.get(7) * t / 100)
    sec = frame / cap.get(5)
    cap.set(1, frame)
    ok, raw = cap.read()
    cap.release()
    assert ok
    render = cv.imread(str(out / (name + ".png")))
    h, w = render.shape[:2]
    ref = cv.resize(raw, (w, h), interpolation=cv.INTER_AREA)
    score = ssim(ref, render)
    print(name, frame, round(sec, 3), round(score, 5))
    sheet = Image.new("RGB", (2 * w + 6, h + 62), "#152325")
    for j, a in enumerate([ref, render]):
        sheet.paste(Image.fromarray(a[:, :, ::-1]), (j * (w + 6), 62))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (17, 16), f"{title}    /    DJI_0{i}    {sec:.2f} s", font=font, fill="#f4f3ee"
    )
    draw.text(
        (w + 23, 16),
        f"Blender   /   Cycles        SSIM   {score:.3f}",
        font=font,
        fill="#afdcce",
    )
    sheet.save(out / (name + ".jpg"), quality=96, subsampling=0)
