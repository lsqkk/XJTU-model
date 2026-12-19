"""Native camera film. Run on a Blender 4.5 project copy in background."""

from pathlib import Path
import bpy as b
import sys, math, json
from mathutils import Vector
from math import sin, cos, pi, radians

args = sys.argv[sys.argv.index("--") + 1 :]
work = Path("engineering/film-work")
work.mkdir(exist_ok=True)
fps = 24
s = b.context.scene
r = s.render
s.timeline_markers.clear()
r.fps = fps
r.fps_base = 1
r.engine = "CYCLES"
r.use_persistent_data = True
r.use_compositing = False
r.use_sequencer = False
r.use_motion_blur = False
r.resolution_x = int(args[0])
r.resolution_y = round(r.resolution_x * 17 / 80) * 2
r.resolution_percentage = 100
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGB"
r.image_settings.color_depth = "8"
r.image_settings.compression = 10
s.cycles.samples = int(args[1])
s.cycles.max_bounces = 2
s.cycles.diffuse_bounces = 1
s.cycles.glossy_bounces = 1
s.cycles.use_denoising = True
s.cycles.use_animated_seed = False
s.cycles.device = "CPU"
if "gpu" in args:
    prefs = b.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.refresh_devices()
    cards = [d for d in prefs.devices if d.type == "OPTIX"]
    if not cards:
        raise RuntimeError(
            "OptiX unavailable. Check driver, libnvoptix.so.1 and GPU visibility."
        )
    pick = int(args[args.index("gpu") + 1])
    if pick >= len(cards):
        raise RuntimeError("Requested GPU is not visible")
    for d in prefs.devices:
        d.use = d.id == cards[pick].id and d.type == "OPTIX"
    s.cycles.device = "GPU"
    s.cycles.denoiser = "OPTIX"
    print("Rendering on", cards[pick].name, cards[pick].id, flush=True)

s.cycles.use_adaptive_sampling = False
s.cycles.use_light_tree = False
assert not b.data.libraries and all(
    i.packed_file for i in b.data.images if i.source == "FILE" and i.users
)
cam = b.data.objects.new("Cinema • Xingqing", b.data.cameras.new("Cinema • 36mm gate"))
s.collection.objects.link(cam)
s.camera = cam
cam.rotation_mode = "QUATERNION"
cam.data.clip_start = 0.07
cam.data.clip_end = 2200
cam.data.sensor_width = 36
cache = []
excluded = {
    o
    for c in b.data.collections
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


def flight(t):
    # Variable airspeed, level below the suspended drum. Tilt begins only near exit.
    u = t + 0.046 * sin(2 * pi * t)
    y = -196 - 86 * u
    k = max(0, (t - 0.57) / 0.43)
    a = Vector(
        (2.4 * (1 - t) ** 3 - 0.75 * t * t, y, 76.0 + 3.5 * (1 - t) ** 4 - 9 * k * k)
    )
    pitch = radians(-5.8 * (1 - t) ** 3 - 38 * k * k * (3 - 2 * k))
    return a, a + Vector((-1.25 * (1 - t) ** 2, -24, 24 * math.tan(pitch)))


def ease(t):
    return t - 0.055 * sin(2 * pi * t)


def bez(p, t):
    a, b, c = map(Vector, p)
    return (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c


def track(a, b, c, focus, finish=None):
    def run(t):
        u = ease(t)
        return bez((a, b, c), u), Vector(focus).lerp(Vector(finish or focus), u)

    return run


def arc(center, radius, angles, height, aim):
    def run(t):
        u = ease(t)
        theta = radians(angles[0] + u * (angles[1] - angles[0]))
        x, y = center
        r = radius[0] + (radius[1] - radius[0]) * u
        return (
            x + r * cos(theta),
            y + r * sin(theta),
            height[0] + (height[1] - height[0]) * u,
        ), (x, y, aim[0] + (aim[1] - aim[0]) * u)

    return run


shots = [
    # Low skimming water, then a gate reveal and north-to-south crossing.
    (
        "water",
        4,
        18,
        147,
        track(
            (-6, 148, -0.3), (-3, 161, 0.5), (7.5, 174, 10), (0, 206, 6), (0, 206, 14.5)
        ),
    ),
    (
        "north",
        3,
        32,
        135,
        track(
            (-17, 466, -2.8),
            (-9, 461, -1.9),
            (2, 459, 0.5),
            (-5, 435, 0),
            (3, 435, 0.2),
        ),
    ),
    (
        "math",
        2.5,
        48,
        106,
        track((-5, 258, -2.2), (-1, 263, -1.8), (3.4, 268, -1.45), (0, 285, -1.5)),
    ),
    ("west", 3, 32, 193, arc((-117, 203), (47, 36), (-49, 2), (63, 48), (1, 0))),
    ("east", 3, 29, 195, arc((101, 190), (55, 43), (-121, -75), (74, 57), (1, 0))),
    (
        "bridge",
        3,
        29,
        119,
        track((92, 154, -0.1), (90, 158, 0.5), (86, 162, 1.75), (100, 166, 0.65)),
    ),
    (
        "front",
        3,
        30,
        156,
        track((-14, 140, 2), (-7, 135, 4), (4, 133, 6.8), (0, 99, 8), (0, 99, 9)),
    ),
    (
        "lobby",
        3,
        18,
        49,
        track(
            (5.8, 92.5, 6.35),
            (3, 94, 5.8),
            (0.5, 94, 4.6),
            (-4, 99, 3.4),
            (-6, 98, 2.5),
        ),
    ),
    (
        "library",
        4,
        31,
        205,
        track(
            (-36, -92, 12), (-20, -81, 23), (3, -85, 33), (-2, -17, 24), (0, -16, 21)
        ),
    ),
    (
        "engineering",
        3,
        23,
        118,
        track(
            (-61, -14, 1.8),
            (-58, -8, 2.75),
            (-62, -1, 4.1),
            (-78, -14, 8),
            (-77, -12, 7),
        ),
    ),
    ("science", 4, 33, 260, arc((94, -82), (84, 76), (152, 114), (70, 51), (21, 24))),
    (
        "stone",
        2,
        21,
        92,
        track(
            (-385, 229, -2.25),
            (-380, 228, -1.9),
            (-375, 230, -0.95),
            (-383.5, 245, 0.15),
            (-376, 245, 0.55),
        ),
    ),
    (
        "wutong",
        2.5,
        24,
        100,
        track(
            (-162.6, -226, 5.65),
            (-160.3, -221, 6),
            (-159, -215.6, 6.4),
            (-169, -216, 9.4),
        ),
    ),
    (
        "kangqiao",
        2.5,
        28,
        124,
        track((233, -236, 5.6), (232, -231, 5.7), (231, -225, 6.4), (222, -222, 11)),
    ),
    (
        "atrium",
        4,
        19,
        55,
        track(
            (195, -201, 15.6),
            (191, -205, 13.5),
            (186, -211, 10.4),
            (181, -206, 11),
            (181, -211, 8),
        ),
    ),
    (
        "southeast",
        2.5,
        25,
        105,
        track(
            (354, -157.6, 5.8),
            (360, -156.9, 5.7),
            (366, -156.7, 5.5),
            (377, -156.5, 6.45),
        ),
    ),
    (
        "paper",
        2,
        36,
        130,
        track((-33, -125, 5.2), (-29, -122, 5.8), (-26, -120, 6.2), (-37, -110, 6.9)),
    ),
    (
        "print",
        2,
        30,
        125,
        track((25, -118, 5.5), (25, -114, 5.7), (26, -111, 6.7), (35, -112, 7.4)),
    ),
    ("court", 5, 22, 440, arc((0, -239), (164, 141), (-77, -43), (140, 105), (44, 46))),
    ("passage", 10, 23, 330, flight),
    (
        "hill",
        2.5,
        31,
        265,
        track(
            (61, -323, 90), (51, -345, 85), (31, -361, 73), (13, -367, 8), (6, -385, 12)
        ),
    ),
    (
        "field",
        3,
        30,
        312,
        arc((135, -415), (134, 106), (-135, -109), (141, 113), (5, 5)),
    ),
    (
        "museum",
        2,
        26,
        104,
        track((49, -516, 5.7), (48, -512, 6.1), (50, -508, 6.7), (63, -510, 8.3)),
    ),
    (
        "hall",
        3,
        34,
        178,
        track((-19, -553, 7), (-6, -551, 11), (9, -545, 16), (0, -483, 13)),
    ),
    (
        "south",
        4,
        32,
        180,
        track(
            (10, -604, 5.8), (0, -610, 8), (-10, -616, 12), (0, -577, 6), (0, -560, 8)
        ),
    ),
]


def pose(fn, i, n):
    a, t = fn(i / (n - 1))
    return Vector(a), (Vector(t) - Vector(a)).to_track_quat("-Z", "Y")


start = 1
manifest = []
for name, seconds, lens, distance, fn in shots:
    n = round(seconds * fps)
    s.timeline_markers.new(name, frame=start)
    manifest.append(dict(name=name, start=start, frames=n, lens=lens))
    last = None
    for i in range(n):
        a, q = pose(fn, i, n)
        if last is not None and q.dot(last) < 0:
            q.negate()
        last = q.copy()
        cam.location = a
        cam.rotation_quaternion = q
        cam.keyframe_insert("location", frame=start + i)
        cam.keyframe_insert("rotation_quaternion", frame=start + i)
        if i in (0, n - 1):
            cam.data.lens = lens
            cam.data.keyframe_insert("lens", frame=start + i)
    start += n
s.frame_start = 1
s.frame_end = start - 1
for owner in (cam, cam.data):
    for curve in owner.animation_data.action.fcurves:
        for point in curve.keyframe_points:
            point.interpolation = "LINEAR"
s.frame_set(1)
if "save" in args:
    b.context.preferences.filepaths.save_version = 0
    Path("gallery/film").mkdir(exist_ok=True, parents=True)
    (work / "cut.json").write_text(json.dumps(manifest, indent=2))
    r.filepath = "//frames/"
    b.ops.wm.save_as_mainfile(
        filepath=str(Path("gallery/film/xingqing-motion.blend").resolve()),
        compress=True,
    )
for (name, seconds, lens, distance, fn), meta in zip(shots, manifest):
    if name not in args and "all" not in args:
        continue
    base = meta["start"]
    n = meta["frames"]
    mid = Vector(fn(0.5)[0])
    for o, c, radius in cache:
        hide = (c - mid).length > distance + radius
        if name == "passage" and c.y < -420 and abs(c.x) < 450:
            hide = False
        if (
            name == "court"
            and -530 < c.x < 170
            and -110 < c.y < 365
            and o.name.startswith(("17 ", "乔木", "列植乔木"))
        ):
            hide = False
        if hide != o.hide_render:
            o.hide_render = hide
    kind = "bench" if "bench" in args else "scout" if "scout" in args else "frames"
    folder = work / kind / f"{r.resolution_x}-{s.cycles.samples}" / name
    folder.mkdir(exist_ok=True, parents=True)
    indices = [0, n // 2, n - 1] if "scout" in args else range(n)
    if "bench" in args:
        indices = range(n // 2 - 5, n // 2 + 5)
    import time

    timing = []
    for i in indices:
        path = folder / f"{i:04d}.png"
        if path.exists() and path.stat().st_size > 3000:
            continue
        s.frame_set(base + i)
        assert (
            s.camera == cam
            and (cam.location - Vector(fn(i / (n - 1))[0])).length < 0.001
        )
        r.filepath = str(path.resolve())
        tick = time.monotonic()
        b.ops.render.render(write_still=True)
        timing.append(time.monotonic() - tick)
    if len(timing) > 1:
        print(
            "RESULT",
            name,
            "first",
            round(timing[0], 3),
            "seconds per subsequent frame",
            round(sum(timing[1:]) / (len(timing) - 1), 3),
            flush=True,
        )
