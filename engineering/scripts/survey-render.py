import bpy as b, sys
from mathutils import Vector
from pathlib import Path

s = b.context.scene
views = {
    42: ((-163.346, -225.548, 5.689), (-168.227, -219.04, 10.68), 23.104),
    46: ((-159, -216, 5.53), (-177, -226, 11), 23),
    58: ((-372.8, 253, -2.01), (-372.8, 245, 1.5), 23),
    1: ((154, 343, -2.81), (173, 329, -1.69), 25),
    2: ((193, 342, -2.77), (177, 356, 0.26), 25),
    11: ((350, -159, 5.75), (361, -139, 20), 19),
    22: ((309, -185, 5.68), (333, -186, 9.7), 26),
    40: ((-154, -348, 5.53), (-154, -243, 7.45), 27),
    55: ((-173, -224, 5.54), (-154, -222, 7.46), 24),
    28: ((155, -188, 5.75), (163, -205, 10), 18),
    30: ((4, 8, 10.35), (-7, -2, 9.3), 17),
    31: ((16, -17, 1.56), (-6, -32, 2.14), 19),
    32: ((6, 10, 12), (-4, -6, 15), 16),
    25: ((-1.45, 90.7, 3.44), (0.13, 101, 3.53), 21),
    23: ((3.98, 91, 5.58), (-5.8, 98.26, 2.46), 19),
    13: ((353, -156.5, 5.6), (378, -156.5, 7.81), 29),
    15: ((371.61, -158.13, 5.43), (377, -158.13, 5.45), 24),
    21: ((368, -156.6, 5.52), (369.7, -161.8, 4.99), 19),
    121: ((374.45, -163.04, 5.56), (369, -162.15, 4.9), 18),
    129: ((5, 0, 10), (-9, 0, 9.2), 19),
    29: ((6, 6, 10), (-8, -1, 9.2), 20),
    5: ((317, -189, 5.7), (347, -183, 27), 17),
    44: ((-158.6, -214.45, 5.59), (-168.6, -214.45, 8.68), 23.7),
    49: ((-162.809, -233.476, 5.588), (-168.64, -225.517, 7.217), 33.41),
    0: ((154, 343, -2.6), (164, 354, 0.08), 22),
    3: ((158.1, 338.7, -2.57), (167, 327, -1.6), 22),
    35: ((105.5, 96, 1.02), (110, 90, 4.42), 26),
    36: ((126.48, 97.35, 1), (126, 90, 2.02), 27),
    37: ((-269, -485, 5.53), (-284, -490, 10.35), 21),
    57: ((-381, 237, -2.08), (-383.37, 245, 0.48), 25),
    56: ((-372.8, 233, -1.96), (-372.8, 245, 0.12), 29),
    33: ((233, -211, 5.57), (216, -214, 10), 28),
    34: ((150, -183, 5.6), (161, -196, 13), 20),
}
views.update(
    {
        5: ((315.9, -179.61, 5.53), (333, -180.1, 18.91), 16.82),
        11: ((333.78, -155.59, 5.61), (355.15, -134.11, 22.28), 21.29),
        22: ((316.79, -180.49, 5.49), (333.3, -183.8, 6.34), 21.3),
        23: ((4.68, 92.86, 5.74), (-8.65, 96.89, 0.47), 24.87),
        24: ((4.55, 92.36, 5.75), (-8.71, 91.87, 0.41), 24.74),
        25: ((-0.9, 89.31, 3.44), (-0.21, 101, 3.955), 24.6),
        28: ((227.841, -217.761, 6.027), (220.078, -211.459, 7.337), 20.532),
        33: ((235.4, -213.75, 5.68), (216, -212.92, 10.18), 32.8),
        34: ((230.146, -236.622, 5.66), (225.42, -227.808, 10.406), 33.462),
        42: ((-163.0, -225.26, 5.695), (-169.4, -216.36, 13.41), 21.57),
        55: ((-149.83, -219.25, 5.57), (-103, -214.36, 10.19), 26.44),
    }
)
out = Path("gallery/review/recheck")
out.mkdir(exist_ok=True, parents=True)
cam = b.data.objects.new("Review", b.data.cameras.new("Review"))
s.collection.objects.link(cam)
s.camera = cam
s.render.engine = "CYCLES"
s.cycles.device = "CPU"
s.cycles.max_bounces = 3
s.cycles.diffuse_bounces = 2
s.cycles.use_denoising = True
s.render.use_compositing = False
s.render.use_sequencer = False
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
args = [v for v in sys.argv[sys.argv.index("--") + 1 :] if v != "--save-survey"]
w = int(args[0])
s.cycles.samples = int(args[1])
s.render.resolution_percentage = 100
base = [
    o
    for o in s.objects
    if not o.hide_render and o.type in ("MESH", "FONT", "EMPTY", "CURVE", "LIGHT")
]
cache = []
for o in base:
    v = [o.matrix_world @ Vector(p) for p in o.bound_box]
    c = sum(v, Vector()) / 8
    if o.type in ("EMPTY", "LIGHT"):
        c = o.matrix_world.translation
    cache.append((o, c, (v[0] - v[6]).length / 2 if o.type in ("MESH", "CURVE") else 1))
for arg in args[2:]:
    i = int(arg)
    a, t, f = views[i]
    a = Vector(a)
    t = Vector(t)
    if i in (30, 31, 32, 29, 129):
        a += Vector((189, -207.7, 3.96))
        t += Vector((189, -207.7, 3.96))
    for o, c, r in cache:
        if o.type == "LIGHT" and o.data.type == "SUN":
            continue
        hide = (c - a).length > r + (45 if i in (30, 31, 32, 29, 129, 23, 25) else 116)
        if hide != o.hide_render:
            o.hide_render = hide
    cam.location = a
    cam.rotation_euler = (t - a).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = f
    cam.data.shift_y = {
        34: -0.03,
        28: 0.033,
        11: -0.01,
        42: -0.093,
        5: 0.009,
        49: 0.008,
    }.get(i, 0)
    w = (
        int(args[0])
        if i in (42, 44, 49, 11, 34, 28, 33, 23, 25, 24, 55, 0, 3, 22, 5)
        else min(560, int(args[0]))
    )
    s.cycles.samples = int(args[1]) if w > 560 else min(6, int(args[1]))
    s.render.resolution_x = w
    s.render.resolution_y = int(
        w
        * (
            1.333
            if i in (23, 24, 30, 35, 36, 37, 42, 46, 58, 44, 15, 56, 57, 11, 40)
            else (0.80 if i == 28 else 0.754)
        )
    )
    s.render.filepath = str((out / (arg + ".png")).resolve())
    b.ops.render.render(write_still=True)
