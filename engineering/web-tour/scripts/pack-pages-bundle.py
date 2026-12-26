"""Package the active campus MaterialX/USD build into .cache/web-tour/campus-web-pages.zip for GitHub Pages."""
from __future__ import annotations

import hashlib
import json
import pathlib
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[3]
ASSETS_DIR = ROOT / "engineering" / "web-tour" / "public" / "library-assets"
OUT_ZIP = ROOT / ".cache" / "web-tour" / "campus-web-pages.zip"


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    pointer = json.loads((ASSETS_DIR / "campus-current.json").read_text(encoding="utf-8"))
    version = pointer["directory"]
    src_dir = ASSETS_DIR / version
    if not src_dir.is_dir():
        raise FileNotFoundError(f"Missing campus bundle dir: {src_dir}")

    # Build deduplication map from textures/ -> surface-maps/ (or unique textures)
    surf_hashes: dict[str, str] = {}
    surf_dir = src_dir / "surface-maps"
    if surf_dir.is_dir():
        for p in sorted(surf_dir.rglob("*")):
            if p.is_file():
                rel = p.relative_to(surf_dir).as_posix()
                surf_hashes[sha256_file(p)] = rel

    tex_map: dict[str, str] = {}
    extra_textures: list[pathlib.Path] = []
    tex_dir = src_dir / "textures"
    if tex_dir.is_dir():
        for p in sorted(tex_dir.rglob("*")):
            if not p.is_file():
                continue
            digest = sha256_file(p)
            rel_tex = p.relative_to(tex_dir).as_posix()
            if digest in surf_hashes:
                tex_map[rel_tex] = surf_hashes[digest]
            else:
                extra_textures.append(p)

    # Prepare lite tiles.json for GitHub Pages (< 1GB limit)
    tiles_data = json.loads((src_dir / "tiles.json").read_text(encoding="utf-8"))
    lite_tiles = {
        "cellSize": tiles_data.get("cellSize", 144),
        "tiles": {},
        "context": tiles_data.get("context", {}),
        "lite": True,
    }

    OUT_ZIP.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        zf.writestr("campus-current.json", json.dumps({"directory": version}))
        zf.writestr(f"{version}/tiles.json", json.dumps(lite_tiles, separators=(",", ":")))
        if tex_map:
            zf.writestr(f"{version}/texture-map.json", json.dumps(tex_map, separators=(",", ":")))

        # Core top-level files (exclude tile-*.usdc local chunks to stay well under Pages 1GB cap)
        for p in sorted(src_dir.iterdir()):
            if not p.is_file():
                continue
            name = p.name
            if name in ("tiles.json", "texture-map.json") or name.startswith("tile-"):
                continue
            zf.write(p, f"{version}/{name}")

        if surf_dir.is_dir():
            for p in sorted(surf_dir.rglob("*")):
                if p.is_file():
                    zf.write(p, f"{version}/surface-maps/{p.relative_to(surf_dir).as_posix()}")

        for p in extra_textures:
            zf.write(p, f"{version}/textures/{p.relative_to(tex_dir).as_posix()}")

    size_mb = OUT_ZIP.stat().st_size / (1024 * 1024)
    print(f"Packed {OUT_ZIP} ({size_mb:.2f} MB) for {version}")
    print(f"Deduplicated {len(tex_map)} textures via texture-map.json; {len(extra_textures)} unique textures kept.")


if __name__ == "__main__":
    main()
