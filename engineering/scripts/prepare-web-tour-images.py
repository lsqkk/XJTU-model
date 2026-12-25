"""Prepare browser images from project renders and generated Cycles views."""
import argparse
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]
PUBLIC = ROOT / "engineering/web-tour/public/media"
GALLERY = {
    "campus": ("doneCampus.png", 1800, 85),
    "library": ("doneLibrary.png", 720, 82),
    "main": ("doneSpine.png", 720, 82),
    "south": ("doneSouth.png", 720, 82),
    "tower": ("donePool.png", 720, 82),
    "math": ("doneMath.png", 720, 82),
    "yifu": ("doneYifuAir.png", 720, 82),
}


def convert(source, name, width, quality):
    with Image.open(source) as img:
        image = ImageOps.exif_transpose(img).convert("RGB")
        image.thumbnail((width, width), Image.Resampling.LANCZOS)
        image.save(PUBLIC / f"{name}.webp", quality=quality, method=6)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("renders", type=Path)
    args = parser.parse_args()
    PUBLIC.mkdir(parents=True, exist_ok=True)
    for name, (file, width, quality) in GALLERY.items():
        convert(ROOT / "gallery/x5" / file, name, width, quality)
    if (args.renders / "atlas.png").is_file():
        convert(args.renders / "atlas.png", "atlas", 1920, 86)
        convert(args.renders / "atlas.png", "atlas-mini", 480, 78)
    for name in ("library", "main"):
        source = args.renders / f"{name}.png"
        if source.is_file():
            convert(source, f"pano-{name}", 3072, 87)


if __name__ == "__main__":
    main()
