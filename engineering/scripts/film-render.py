"""Run with Blender 4.5 in background on an isolated campus copy."""

import sys, math, ast, os
from pathlib import Path
import bpy
from mathutils import Vector

s = bpy.context.scene
work = Path(os.environ.get("FILM_WORK", "engineering/film-work"))
work.mkdir(exist_ok=True, parents=True)
args = sys.argv[sys.argv.index("--") + 1 :]
w, samples = map(int, args[:2])
r = s.render
r.engine = "CYCLES"
r.use_persistent_data = True
r.use_compositing = r.use_sequencer = False
r.resolution_percentage = 100
r.resolution_x = w
r.resolution_y = int(w * 0.52)
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGB"
r.image_settings.color_depth = "8"
s.cycles.samples = samples
s.cycles.max_bounces = 3
s.cycles.diffuse_bounces = 2
s.cycles.use_denoising = True
s.cycles.device = "CPU"
assert not bpy.data.libraries and all(
    i.packed_file for i in bpy.data.images if i.source == "FILE" and i.users
)
cam = bpy.data.objects.new("Film", bpy.data.cameras.new("Film"))
s.collection.objects.link(cam)
s.camera = cam
cam.data.clip_end = 1800
cache = []
excluded = {
    o
    for c in bpy.data.collections
    if "步行与小憩" in c.name or "校园 · 汽车" in c.name
    for o in c.objects
}
for o in s.objects:
    if (
        o.hide_render
        or o.type == "CAMERA"
        or (o.type == "LIGHT" and o.data.type == "SUN")
    ):
        continue
    if "师生" in o.name or o in excluded or "行人" in o.name:
        o.hide_render = True
        continue
    p, q = [o.matrix_world @ Vector(o.bound_box[i]) for i in (0, 6)]
    cache.append((o, (p + q) / 2, (p - q).length / 2))
views = ast.literal_eval(
    next(
        n.value
        for n in ast.parse(
            Path(__file__).with_name("december-review.py").read_text("utf8")
        ).body
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "views"
    )
)
views.update(
    {
        "Field": ((18, -577, 149), (139, -438, 4), 36),
        "Hall": ((-4, -558, 7.2), (0, -494, 14.7), 30),
        "Museum": ((50, -511, 6.08), (63, -510, 8.05), 25),
    }
)


def pose(name, u):
    if name == "AtriumRun":
        a = Vector((185 + 2 * u, -199 - 12 * u, 15.7 - 6.1 * u))
        t = Vector((179 + 6 * u, -209 - 10 * u, 9.6 - 2 * u))
        return a, (t - a).to_track_quat("-Z", "Y"), 17, 51
    if name == "Flight":
        y = -186 - 113 * u
        a = Vector((1.3 * math.cos(math.pi * u), y, 76.1 + 1.9 * math.cos(math.pi * u)))
        t = Vector((0, y - 25, 75.7 - 48 * (min(1, max(0, (u - 0.30) / 0.58)) ** 2)))
        return a, (t - a).to_track_quat("-Z", "Y"), 19, 288
    if name == "Skyline":
        a = Vector((-22 + 29 * u, -305, 96))
        return a, (Vector((3, -638, 15)) - a).to_track_quat("-Z", "Y"), 38, 378
    if name == "Orbit":
        phi = math.radians(25 + 10 * u)
        a = Vector((161 * math.sin(phi), -239 - 161 * math.cos(phi), 128 - 15 * u))
        return a, (Vector((0, -239, 43)) - a).to_track_quat("-Z", "Y"), 25, 333
    if name == "Dive":
        y = -184 - 109 * u
        a = Vector((1.4 * math.cos(math.pi * u), y, 76 + 2.3 * math.cos(math.pi * u)))
        t = Vector((0, y - 26, 75.8 - 16 * max(0, 2 * u - 1) ** 2))
        return a, (t - a).to_track_quat("-Z", "Y"), 18, 270
    views.update(
        {
            "Track": ((151, -131, 171), (224, -44, 0), 38),
            "Hill": ((77, -307, 104), (6, -385, 6), 40),
            "Dining": ((194, -197, 7), (188, -212, 5), 23),
            "Ring": ((1, -329, 72), (0, -242, 33), 30),
            "Court": ((121, -417, 192), (134, -431, 4), 32),
        }
    )
    views[34] = ((230.146, -236.622, 5.66), (225.42, -227.808, 10.406), 33.462)
    if name == "Portal":
        o = bpy.data.objects["X4 · North"]
        q = o.matrix_world.to_quaternion()
        return Vector((2 * u - 1, o.location.y, 3.3)), q, 30, 132
    key = int(name) if name.isdigit() else name
    if key in views:
        a, t, f = views[key]
        a, t = Vector(a), Vector(t)
        if key in (30, 31, 32):
            a += Vector((189, -207.7, 3.96))
            t += Vector((189, -207.7, 3.96))
        rot = (t - a).to_track_quat("-Z", "Y")
    else:
        o = bpy.data.objects.get("X5 · " + name) or bpy.data.objects["X4 · " + name]
        a, rot, f = o.location.copy(), o.matrix_world.to_quaternion(), o.data.lens
    d = (
        52
        if name in ("Dining", "23", "25", "30", "31", "32")
        else 310
        if a.z > 40
        else 145
    )
    span = 11 if a.z > 40 else 0.45 if d == 52 else 1.35
    a += rot @ Vector((span * (u - 0.5), 0, -span * 0.48 * (u - 0.5)))
    return a, rot, f, d


for spec in args[2:]:
    name, count = spec.split(":")
    count = int(count)
    mid, _, _, distance = pose(name, 0.5)
    for o, c, radius in cache:
        hide = (c - mid).length > distance + radius
        if name in ("Flight", "Skyline") and c.y < -420 and abs(c.x) < 450:
            hide = False
        if (
            name == "Orbit"
            and -500 < c.x < 185
            and -110 < c.y < 360
            and (o.name.startswith("17 ") or "乔木" in o.name)
        ):
            hide = False
        if hide != o.hide_render:
            o.hide_render = hide
    for i in range(count):
        out = work / f"{name}-{i:03}.png"
        if out.exists():
            continue
        u = i / (count - 1) if count > 1 else 0.5
        if os.environ.get("FILM_NATIVE") == "1":
            u = 0.65 * u + 0.35 * u * u * (3 - 2 * u)
        a, rot, f, _ = pose(name, u)
        cam.location = a
        cam.rotation_euler = rot.to_euler()
        cam.data.lens = f
        r.filepath = str(out.resolve())
        bpy.ops.render.render(write_still=True)
