"""Blender 4.5, run from repository root on a fresh copy of the indicated stage."""

import json
import random
import shutil
import sys
from pathlib import Path

import bpy as b

root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(root / "archive/legacy-scripts/route-one"))
sys.path.insert(0, str(Path(__file__).parent))
from fabric import D, Kit, V, mat  # noqa: E402

stage = sys.argv[sys.argv.index("--") + 1]
# Replays always start from a new copy, never write to the reviewed snapshots.

source = {
    "street": "before-route-two",
    "review": "route-two-street",
    "finish": "route-two-review",
    "portals": "route-two-finish",
}[stage]
folder = root / ".cache" / "r2-replay" / stage
if folder.exists():
    raise FileExistsError(folder)
shutil.copytree(root / "archive/historical-projects" / source, folder)
zones = folder / "zones"
assembly = folder / "campus-assembly.blend"
random.seed(127)


def ground(y):
    return (
        max(-0.03 - 0.0125 * y, min(3.77, -2.135 - 0.04545 * y)) if y > -400 else 3.77
    )


def save(path):
    b.context.preferences.filepaths.save_version = 0
    b.ops.wm.save_as_mainfile(filepath=str(path), compress=True)


def load(path):
    b.ops.wm.open_mainfile(filepath=str(path))


def audit():
    load(assembly)
    s = b.context.scene
    assert (s.frame_start, s.frame_end, s.camera.name) == (1, 432, "X5 · YifuAir")
    assert all(
        library.filepath.startswith("//")
        and not library.is_missing
        and Path(b.path.abspath(library.filepath, library=library.parent))
        .resolve()
        .is_relative_to(folder)
        for library in D.libraries
    )
    assert not [
        i for i in D.images if i.users and i.source == "FILE" and not i.packed_file
    ]
    report = dict(
        objects=len(s.objects),
        cameras=sum(o.type == "CAMERA" for o in s.objects),
        libraries=len(D.libraries),
        packed=sum(bool(i.packed_file) for i in D.images),
        zones={
            c.name: len(c.objects)
            for c in s.collection.children
            if c.name.startswith("R2")
        },
    )
    print("AUDIT", report, flush=True)
    assert len(report["zones"]) == len(parts) + (stage in ("review", "portals"))
    (folder / "verification.json").write_text(json.dumps(report, indent=2) + "\n")


def street(k):

    road = mat("aggregate", "898887", tex="asphalt_01")
    red = mat("track", "b95550", 0.85, tex="asphalt_02")
    yellow = mat("stripe", "f7c445", 0.63, tex="concrete_pavement_02")
    stone = mat(
        "flags", "c5bfb5", tile=(0.6, 0.32, 0.004, 0.5, (0, 1)), tex="concrete_tiles_02"
    )
    soil = mat("soil", "625244", tex="grass_ground")

    def lane(x, w, y, end, h, m):
        for j in range(int(y), int(end)):
            # Continuous slope along each panel, including the break south of the library.
            k.box(x, j + 0.5, h - 0.095, w, 1, 0.19, m)
            for v in k.v[-8:]:
                v.z += ground(v.y)

    lane(-154, 9, -148, 419, 0.146, road)
    for start, end in [
        (-147, -70),
        (-61, 0),
        (6, 90),
        (102, 188),
        (194, 235),
        (245, 275),
        (282, 302),
        (309, 387),
        (395, 414),
    ]:
        for side in [-1, 1]:
            lane(-154 + side * 6.6, 4.2, start, end, 0.257, stone)
            lane(-154 + side * 4.59, 0.18, start, end, 0.275, k.gr)
        if end <= 235:
            lane(-161.12, 1.67, start, end, 0.266, red)
            for u in [-0.88, 0.88]:
                lane(-161.12 + u, 0.104, start, end, 0.268, yellow)
    k.flush("gridded paving and two verge lines", 0)
    with D.libraries.load(str(zones / "wenzhi-street.blend"), link=False) as (src, out):
        out.objects = [next(n for n in src.objects if "路侧法桐" in n)]
    me = out.objects[0].data
    for side in [-1, 1]:
        for j in range(66):
            y = -141 + j * 8.42 + random.uniform(-0.72, 0.72)
            if any(
                a < y < c
                for a, c in [
                    (-72, -59),
                    (-2, 8),
                    (89, 103),
                    (186, 196),
                    (232, 247),
                    (272, 284),
                    (300, 311),
                    (385, 397),
                ]
            ):
                continue
            if side == -1 and (
                abs(y - 212) < 4 or abs(y - 287) < 4 or abs(y + 117) < 1.6
            ):
                continue
            x = -154 + side * 5.47
            o = D.objects.new("R2 plane", me)
            k.c.objects.link(o)
            o.location = (x, y, ground(y) + 0.24)
            size = random.uniform(0.63, 0.86)
            o.scale = (size * 0.84, size, size * 1.15)
            o.rotation_euler.z = random.random() * 6.28
            k.box(x, y, ground(y) + 0.254, 1.41, 1.48, 0.049, soil)
            for sign in [-1, 1]:
                k.box(x + 0.73 * sign, y, ground(y) + 0.28, 0.075, 1.55, 0.085, k.gr)
                k.box(x, y + 0.74 * sign, ground(y) + 0.28, 1.4, 0.075, 0.085, k.gr)
    k.flush("plane tree collars")
    from edges import streetscape

    streetscape(k, zones, ground, lane, road, stone)
    for i in D.images:
        if i.users and i.source == "FILE" and not i.packed_file:
            i.pack()


if stage == "portals":
    from fronts import parts
elif stage in ("street", "finish"):
    parts = {"wutong-west": street}
    for name in ["campus-core", "perimeter-vegetation"]:
        path = zones / (name + ".blend")
        load(path)
        for o in b.context.scene.objects:
            if o.library:
                continue
            if o.name.startswith("乔木"):
                x, y, z = o.matrix_world @ (sum((V(v) for v in o.bound_box), V()) / 8)
                if (
                    (-165 < x < -143 and -147 < y < 418)
                    or (-176 < x < -162 and (-145 < y < -102 or -32 < y < 11))
                    or (-145 < x < -132 and (309 < y < 365 or 8 < y < 87))
                ):
                    o.hide_render = o.hide_viewport = True
        save(path)
else:
    from fronts import parts

    path = zones / "campus-core.blend"
    load(path)
    hall = D.objects["17 校园建筑 / 中三1300"]
    hall.hide_viewport = hall.hide_render = True
    save(path)
if stage == "finish":
    from fronts import parts as fronts

    parts.update(fronts)
for name, fn in parts.items():
    path = zones / (name + ".blend")
    b.ops.wm.read_factory_settings(use_empty=True)
    k = Kit(name)
    k.c.name = "R2 · " + name
    fn(k)
    for o in k.c.objects:
        if o.name.startswith("R1"):
            o.name = "R2" + o.name[2:]
    for m in D.materials:
        if not m.library and m.name.startswith("R1"):
            m.name = "R2" + m.name[2:]
    save(path)
if stage in ("finish", "portals"):
    audit()
    raise SystemExit(0)
load(assembly)
for name in parts:
    with D.libraries.load(str(zones / (name + ".blend")), link=True, relative=True) as (
        src,
        out,
    ):
        out.collections = ["R2 · " + name]
    b.context.scene.collection.children.link(out.collections[0])
save(assembly)
audit()
