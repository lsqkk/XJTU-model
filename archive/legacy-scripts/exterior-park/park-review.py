"""Create local side-by-side pairs from original reference files and final Cycles frames."""

from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFont
import cv2 as cv

OUT = Path("gallery/review/park-survey")
PHOTOS = sorted(Path("videos/photos/xingqing-palace-park").glob("*.jpg"))
VIEWS = {
    "city-848-30": ("兴庆路与东侧街区", (848, 374)),
    "city-848-4": ("主楼与东侧楼群", (848, 49)),
    "entry": ("兴庆宫南门", 22),
    "sign": ("南门匾额与檐下构件", 24),
    "axis": ("南门广场与咸宁西路", (831, 822)),
    "road": ("咸宁西路过街区", (902, 19)),
    "west": ("西湾与中轴", (832, 103)),
    "skyline": ("兴庆湖与北侧天际线", (901, 519)),
    "terrace": ("北侧南望 · 临湖平台与交大", 1),
    "north": ("北侧南望 · 全湖与交大", 21),
    "lake": ("北侧高位 · 长竖幅", 10),
    "green": ("绿瓦亭与石栏", 3),
    "round": ("圆亭与游廊", 8),
    "tower": ("临水塔楼", 9),
    "court": ("西侧院落立面", 18),
    "hall": ("临湖双檐殿堂", 11),
    "bridge": ("白石拱桥", 13),
    "island": ("北岸大殿与水面", 23),
}


def frame(source):
    if isinstance(source, int):
        a = ImageOps.exif_transpose(Image.open(PHOTOS[source - 1])).convert("RGB")
        if source == 23:
            a = a.crop((0, 0, a.width, round(a.height * 0.47)))
        return a, f"参考照片 {source:02d}"
    clip, index = source
    video = next(Path("videos/raw").glob(f"*/*0{clip}.MP4"))
    cap = cv.VideoCapture(str(video))
    cap.set(cv.CAP_PROP_POS_FRAMES, index)
    ok, bgr = cap.read()
    cap.release()
    if not ok:
        raise RuntimeError(f"Could not decode {video} frame {index}")
    return Image.fromarray(
        cv.cvtColor(bgr, cv.COLOR_BGR2RGB)
    ), f"DJI_0{clip} · {index} 帧"


def main():
    font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 26)
    for key, (title, source) in VIEWS.items():
        path = OUT / (key + ".png")
        if not path.exists():
            continue
        reference, label = frame(source)
        render = Image.open(path).convert("RGB")
        width, height = render.size
        sheet = Image.new("RGB", (2 * width + 8, height + 64), "#19201f")
        for x, image in ((0, reference), (width + 8, render)):
            thumb = ImageOps.contain(image, (width, height), Image.Resampling.LANCZOS)
            sheet.paste(
                thumb,
                (x + (width - thumb.width) // 2, 64 + (height - thumb.height) // 2),
            )
        draw = ImageDraw.Draw(sheet)
        draw.text((18, 14), f"{title}  /  {label}", font=font, fill="#eeeae1")
        draw.text(
            (width + 26, 14), "Blender Cycles  /  绿色植被", font=font, fill="#c7dec9"
        )
        sheet.save(OUT / (key + ".jpg"), quality=94, subsampling=0)


if __name__ == "__main__":
    main()
