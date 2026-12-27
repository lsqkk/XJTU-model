"""Render local review frames only. No changes are saved to the assembly."""

import math
import sys
from pathlib import Path

import bpy as b
from mathutils import Vector as V

root = Path(__file__).resolve().parents[3]
args = sys.argv[sys.argv.index("--") + 1 :]
stage = args.pop(0)
assert stage in ("court", "walk", "proof", "check", "winter", "parallax")
out = root / ("gallery/review/route-two-" + stage)
out.mkdir(parents=True, exist_ok=True)
b.ops.wm.open_mainfile(
    filepath=str(
        root / f"archive/historical-projects/route-two-{stage}/campus-assembly.blend"
    )
)
D = b.data
s = b.context.scene
s.render.engine = "CYCLES"
s.use_nodes = False
s.render.use_compositing = False
s.render.use_sequencer = False
s.render.resolution_percentage = 100
s.render.resolution_x = 640
s.render.resolution_y = 360
s.render.image_settings.file_format = "JPEG"
s.render.image_settings.quality = 94
s.render.use_persistent_data = True
s.render.film_transparent = False
s.cycles.samples = 7
s.cycles.max_bounces = 4
s.cycles.use_denoising = True
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium Low Contrast"
s.view_settings.exposure = 0.78
s.world = D.worlds.new("Review")
s.world.use_nodes = True
nodes = s.world.node_tree.nodes
sky = nodes.new("ShaderNodeTexSky")
sky.sky_type = "NISHITA"
sky.sun_disc = False
sky.sun_elevation = 0.51
sky.sun_rotation = 3.84
sky.dust_density = 2.2
s.world.node_tree.links.new(
    sky.outputs[0], next(q for q in nodes if q.type == "BACKGROUND").inputs[0]
)
shots = {
    109: ((-160, -25.8, 2.0), (-169, -27.25, 3.84), 26),
    117: ((-160, -19.65, 1.95), (-169, -22.48, 3.4), 24),
    132: ((-161.12, -0.6, 1.92), (-129, -0.8, 6.02), 21),
    179: ((-161.28, 53.47, 1.22), (-159.53, 54.7, 0.64), 19),
    198: ((-158, 72, 0.96), (-137, 74, 8.57), 20),
    402: ((-151, 355, -2.6), (-164, 364, 1.3), 18),
    440: ((-150.3, 400.1, -3.03), (-161, 405.5, 4.5), 20),
    487: ((-106.45, 407.6, -3.19), (-107.15, 389, 0.42), 19),
    380: ((-148, 318.2, -2.11), (-140, 318.9, -0.29), 20),
    340: ((-154, 283.3, -1.61), (-161, 287, 1.84), 19),
    410: ((-146.72, 356.05, -2.43), (-135, 356, -0.48), 17),
    305: ((-158.85, 209.6, -0.72), (-162, 212, 0.03), 21),
    245: ((-161.1, 145, 0.08), (-161, 191, 0.45), 21),
    39: ((-160.42, -120.3, 5.36), (-171, -119, 8.72), 16),
    140: ((-158, 0.1, 1.92), (-172, -0.24, 4.3), 22),
    163: ((-156, 30, 1.61), (-136, 29, 9.64), 20),
    19: ((-161, -140, 5.64), (-164, -116, 5.7), 19),
    365: ((-154, 301, -1.96), (-139, 317, 1.21), 18),
}
if stage in ("winter", "parallax"):
    shots[100] = ((-160, -38.6, 2.35), (-139, -26.2, 7.95), 21)
    shots[120] = ((-160, -15.6, 1.95), (-169, -18.5, 3.75), 24)

    next(q for q in nodes if q.type == "BACKGROUND").inputs[1].default_value = 0.48
    s.view_settings.look = "AgX - Medium High Contrast"
    s.view_settings.exposure = 0.93
selected = [int(t) for t in args] or list(shots)
lo = min(shots[t][0][1] for t in selected) - 80
hi = max(shots[t][0][1] for t in selected) + 105
for o in s.objects:
    if o.type == "LIGHT":
        o.hide_render = True
    if o.type != "MESH" or o.hide_render:
        continue
    a = [o.matrix_world @ V(c) for c in o.bound_box]
    if (
        min(v.x for v in a) > -55
        or max(v.x for v in a) < -250
        or min(v.y for v in a) > hi
        or max(v.y for v in a) < lo
    ):
        o.hide_render = True
sun = D.lights.new("Review sun", "SUN")
sun.energy = 6.1 if stage in ("winter", "parallax") else 3.15
sun.angle = math.radians(0.53) if stage in ("winter", "parallax") else 0.019
o = D.objects.new("Review sun", sun)
s.collection.objects.link(o)
o.rotation_euler = V((0.36, 0.86, -0.54)).to_track_quat("-Z", "Y").to_euler()
cam = D.objects.new("Review", D.cameras.new("Review"))
s.collection.objects.link(cam)
cam.data.clip_end = 180
s.camera = cam
for t in selected:
    p, q, lens = shots[t]
    # Approximate solar vector, local civil time from filename, longitude from OSM.
    hour = 13 + 36 / 60 + 47 / 3600 + t / 3600
    lat, dec, H = map(
        math.radians, [34.246, -23.42, (hour - 12) * 15 + 108.979 - 120 + 0.17]
    )
    east = -math.cos(dec) * math.sin(H)
    north = math.cos(lat) * math.sin(dec) - math.sin(lat) * math.cos(dec) * math.cos(H)
    up = math.sin(lat) * math.sin(dec) + math.cos(lat) * math.cos(dec) * math.cos(H)
    sky.sun_elevation = math.asin(up)
    sky.sun_rotation = math.atan2(-east, north)
    o.rotation_euler = V((-east, -north, -up)).to_track_quat("-Z", "Y").to_euler()
    cam.location = p
    cam.data.lens = lens
    cam.rotation_euler = (V(q) - V(p)).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = str(out / f"{t:03}.jpg")
    b.ops.render.render(write_still=True)
