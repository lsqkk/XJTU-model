"""Read-only route 2 geometry probes. All values are model metres, not survey data."""

import json
import sys
import hashlib
from pathlib import Path

import bpy as b

root = Path(__file__).resolve().parents[3]
stage = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "check"
assert stage in ("check", "profiles", "winter", "parallax")
folder = root / "archive/historical-projects" / ("route-two-" + stage)
b.ops.wm.open_mainfile(filepath=str(folder / "campus-assembly.blend"))
s = b.context.scene
dg = b.context.evaluated_depsgraph_get()
libraries = [
    Path(b.path.abspath(lib.filepath, library=lib.parent)).resolve()
    for lib in b.data.libraries
]
assert all(
    lib.filepath.startswith("//") and not lib.is_missing for lib in b.data.libraries
)
assert all(p.is_file() and p.is_relative_to(folder) for p in libraries)
assert set(folder.rglob("*.blend")) == set(libraries) | {
    folder / "campus-assembly.blend"
}
assert not [
    i for i in b.data.images if i.users and i.source == "FILE" and not i.packed_file
]
assert not [o for o in s.objects if o.is_missing or (o.data and o.data.is_missing)]


def probe(x, y, z, direction):
    hit, p, _, _, ob, _ = s.ray_cast(dg, (x, y, z), direction, distance=45)
    if not hit:
        return None
    return [ob.name, *[round(a, 4) for a in p]]


def below(x, y, z):
    return probe(x, y, z, (0, 0, -1))


def opening(x, y):
    bottom = below(x, y, 1.1)
    top = probe(x, y, 1.1, (0, 0, 1))
    return dict(
        floor=bottom,
        beam=top,
        clearance=round(top[-1] - bottom[-1], 4) if top and bottom else None,
    )


bridge = [opening(-128.54, y) for y in [-6, -3, 0, 3, 6]]
stairs = [below(-135.5 - 0.365 - 0.32 * j, 358.78, 0.05) for j in range(20)]
roof = [probe(-158, 0.1, 1.92, (-14, -0.4, h)) for h in [9.1, 9.35, 9.7]]
grounds = [
    ob.evaluated_get(dg)
    for ob in s.objects
    if any(
        z in ob.name
        for z in ["gridded paving", "Passage across", "North approach", "cross streets"]
    )
]
wheels = []
for o in s.objects:
    if (
        o.type != "MESH"
        or not o.library
        or "street-life.blend" not in o.library.filepath
    ):
        continue
    if not any(i in o.name for i in ["C4", "B4", "S4"]):
        continue
    pts = [o.matrix_world @ v.co for v in o.data.vertices]
    for sign in [-1, 1]:
        low = min(
            (p for p in pts if (p.y - o.location.y) * sign > 0), key=lambda p: p.z
        )
        # Intersection with known road/path meshes only; avoid hitting the wheel itself.
        heights = []
        for terrain in grounds:
            ok, p, _, _ = terrain.ray_cast(
                (low.x, low.y, low.z + 0.32), (0, 0, -1), distance=0.85
            )
            if ok:
                heights.append(p.z)
        if heights:
            wheels.append([o.name, round(low.z - max(heights), 4)])
assert all(q["clearance"] and q["clearance"] > 4.5 for q in bridge)
report = dict(
    stage=folder.name,
    files=len(libraries) + 1,
    bridge=bridge,
    flight=stairs,
    old_gutter_rays=roof,
    wheel_samples=len(wheels),
    wheel_max_gap=max((abs(t[1]) for t in wheels), default=None),
    wheel_outliers=[w for w in wheels if abs(w[1]) > 0.06],
)
output = "route-two-sections"
if stage != "check":

    def hashes(path):
        return {
            f.relative_to(path).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
            for f in sorted(path.rglob("*.blend"))
        }

    base = hashes(folder.with_name("route-two-check"))
    backup = hashes(folder.with_name("before-route-two-winter"))
    current = hashes(folder)
    assert base == backup and base.keys() == current.keys() and len(current) == 36
    prior = hashes(folder.with_name("before-route-two"))
    # After promotion the Route 1 workspace lives in the rollback archive.
    rollback = folder.with_name("campus-workspace-before-route-two-promotion")
    daily = hashes(rollback if rollback.is_dir() else root / "engineering/campus-workspace")
    assert all(daily[k] == v for k, v in prior.items())
    zones = {
        c.name: len(c.objects) for c in s.collection.children if c.name.startswith("R2")
    }
    cameras = sum(o.type == "CAMERA" for o in s.objects)
    assert len(zones) == 12 and cameras == 185 and s.camera.name == "X5 · YifuAir"
    assert (s.frame_start, s.frame_end) == (1, 432)
    assert not any(roof) and all(stairs)
    assert report["wheel_samples"] and not report["wheel_outliers"]
    figures = {}
    for o in s.objects:
        if o.name.startswith("R2 · figure-"):
            figures[o.name] = [round(w, 4) for w in o.dimensions]
    assert len(figures) == 4
    output = "route-two-" + stage
    report.update(
        objects=len(s.objects),
        active=s.camera.name,
        frames=[s.frame_start, s.frame_end],
        cameras=cameras,
        libraries=len(libraries),
        missing=0,
        unpacked=0,
        packed=sum(bool(i.packed_file) for i in b.data.images),
        zones=zones,
        backup_verified=len(base),
        daily_verified=len(prior),
        changed={k: v for k, v in current.items() if base[k] != v},
        figure_xyz=figures,
        portal_rays=[
            probe(-161.8, 211.37, -0.6, (-1, 0, 0)),
            probe(-162.49, 211.37, -0.6, (-1, 0, 0)),
            probe(-141.7, 319.47, -2, (1, 0, 0)),
            probe(-141.7, 319.47, -3.38, (1, 0, 0)),
        ],
    )
    if stage == "parallax":
        glass, screen, eye, foot = report["portal_rays"]
        assert "glass lobby" in glass[0] and "registered screen" in screen[0]
        assert 0.8 < glass[1] - screen[1] < 0.9
        assert eye[0] == foot[0] == "R2 · passage"
(root / "engineering/verification" / (output + ".json")).write_text(
    json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf8"
)
print("CHECK", report)
