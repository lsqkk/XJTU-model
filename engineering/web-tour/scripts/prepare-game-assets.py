"""Prepare compressed WebP game images and runtime JSON for ChronoLens (时镜 · 交大记忆)."""
from __future__ import annotations

import json
import pathlib
import re
from PIL import Image, ImageOps

ROOT = pathlib.Path(__file__).resolve().parents[3]
SRC_CONTENT = ROOT / "docs" / "campus-memory-game" / "data" / "game-content.json"
SRC_SOURCES = ROOT / "docs" / "campus-memory-game" / "data" / "sources.json"
OUT_BASE = ROOT / "engineering" / "web-tour" / "public" / "game"
OUT_CONTENT = OUT_BASE / "content"
OUT_TARGETS = OUT_BASE / "images" / "targets"
OUT_THUMBS = OUT_BASE / "images" / "thumbs"


def slugify(path_str: str) -> str:
    stem = pathlib.Path(path_str).stem.lower()
    return re.sub(r"[^a-z0-9\-_]+", "-", stem).strip("-")


def convert_image(src_rel: str, cache: dict[str, tuple[str, str]]) -> tuple[str, str]:
    if src_rel in cache:
        return cache[src_rel]
    src_path = ROOT / src_rel
    if not src_path.exists():
        raise FileNotFoundError(f"Missing image: {src_path}")

    slug = slugify(src_rel)
    target_out = OUT_TARGETS / f"{slug}.webp"
    thumb_out = OUT_THUMBS / f"{slug}.webp"

    with Image.open(src_path) as im:
        im = ImageOps.exif_transpose(im)
        if im.mode not in ("RGB", "RGBA"):
            im = im.convert("RGB")
        elif im.mode == "RGBA":
            bg = Image.new("RGB", im.size, (18, 20, 24))
            bg.paste(im, mask=im.split()[3])
            im = bg

        # Target image: max 1400px longest side
        t_im = im.copy()
        t_im.thumbnail((1400, 1400), Image.Resampling.LANCZOS)
        t_im.save(target_out, "WEBP", quality=83, method=5)

        # Thumb image: max 560px longest side
        s_im = im.copy()
        s_im.thumbnail((560, 560), Image.Resampling.LANCZOS)
        s_im.save(thumb_out, "WEBP", quality=76, method=5)

    res = (f"./game/images/targets/{slug}.webp", f"./game/images/thumbs/{slug}.webp")
    cache[src_rel] = res
    return res


def main() -> None:
    OUT_CONTENT.mkdir(parents=True, exist_ok=True)
    OUT_TARGETS.mkdir(parents=True, exist_ok=True)
    OUT_THUMBS.mkdir(parents=True, exist_ok=True)

    content = json.loads(SRC_CONTENT.read_text(encoding="utf-8"))
    sources = json.loads(SRC_SOURCES.read_text(encoding="utf-8"))

    cache: dict[str, tuple[str, str]] = {}

    def rewrite(obj):
        if isinstance(obj, list):
            for item in obj:
                rewrite(item)
        elif isinstance(obj, dict):
            for k in list(obj.keys()):
                v = obj[k]
                if isinstance(v, str) and re.search(r"\.(jpg|jpeg|png|webp)$", v, re.I) and not v.startswith("./game/"):
                    full_url, thumb_url = convert_image(v, cache)
                    obj[k] = full_url
                    if k == "image" and "thumb" not in obj:
                        obj["thumb"] = thumb_url
                elif isinstance(v, (dict, list)):
                    rewrite(v)

    rewrite(content)

    # Write runtime JSONs
    (OUT_CONTENT / "game-content.json").write_text(
        json.dumps(content, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    (OUT_CONTENT / "sources.json").write_text(
        json.dumps(sources, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    total_bytes = sum(p.stat().st_size for p in OUT_BASE.rglob("*") if p.is_file())
    print(f"Prepared {len(cache)} unique images ({len(cache)*2} WebP files).")
    print(f"Total game asset bundle size: {total_bytes / (1024 * 1024):.2f} MB")


if __name__ == "__main__":
    main()
