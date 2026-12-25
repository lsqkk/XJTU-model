"""Deduplicate identical image files between surface-maps/ and textures/ in a built web-tour folder.

Usage:
    python engineering/scripts/dedupe-surface-maps.py <asset-dir> [--apply]

By default runs in dry-run mode and reports how many bytes can be saved.
With --apply, rewrites matching paths in scene.json to point to textures/<name>
and removes the duplicate copies from surface-maps/.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    args = sys.argv[1:]
    if not args or args[0].startswith("-"):
        print(__doc__.strip())
        return 1
    apply = "--apply" in args
    root = Path(args[0]).resolve()
    tex_dir = root / "textures"
    surf_dir = root / "surface-maps"
    scene_path = root / "scene.json"

    if not tex_dir.is_dir() or not surf_dir.is_dir() or not scene_path.is_file():
        print(f"Error: expected textures/, surface-maps/, and scene.json inside {root}", file=sys.stderr)
        return 1

    tex_by_hash: dict[str, str] = {}
    for p in sorted(tex_dir.iterdir()):
        if p.is_file():
            tex_by_hash.setdefault(sha256(p), p.name)

    replacements: dict[str, str] = {}
    saved_bytes = 0
    for p in sorted(surf_dir.iterdir()):
        if not p.is_file():
            continue
        digest = sha256(p)
        if digest in tex_by_hash:
            replacements[f"surface-maps/{p.name}"] = f"textures/{tex_by_hash[digest]}"
            saved_bytes += p.stat().st_size

    print(
        f"{'APPLY' if apply else 'DRY-RUN'}: {len(replacements)} exact duplicates found "
        f"({saved_bytes / 1024 / 1024:.2f} MB)"
    )

    if not apply or not replacements:
        return 0

    raw = scene_path.read_text(encoding="utf-8")
    updated_refs = 0
    for old, new in replacements.items():
        if old in raw:
            updated_refs += raw.count(old)
            raw = raw.replace(old, new)

    scene_path.write_text(raw, encoding="utf-8")
    removed = 0
    for old in replacements:
        target = root / old
        if target.is_file():
            target.unlink()
            removed += 1

    # Sanity check valid JSON after rewrite
    json.loads(scene_path.read_text(encoding="utf-8"))
    print(f"Updated {updated_refs} references in scene.json and removed {removed} duplicate files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
