"""Render camera motion directly in Blender Workbench, no image transforms."""

import bpy, sys, json
from pathlib import Path
from mathutils import Vector
from collections import Counter

s = bpy.context.scene
r = s.render
r.engine = "BLENDER_WORKBENCH"
r.resolution_x = 960
r.resolution_y = 408
r.resolution_percentage = 100
r.use_compositing = r.use_sequencer = False
r.film_transparent = False
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGB"
r.image_settings.compression = 8
s.display.render_aa = "FXAA"
sh = s.display.shading
sh.light = "STUDIO"
sh.color_type = "SINGLE"
sh.single_color = (0.73, 0.75, 0.78)
sh.show_shadows = False
sh.show_cavity = True
sh.cavity_type = "SCREEN"
sh.curvature_ridge_factor = 1.4
sh.curvature_valley_factor = 1.6
sh.show_specular_highlight = False
s.view_settings.view_transform = "Standard"
s.view_settings.look = "None"
s.view_settings.exposure = 0
s.world.color = (0.14, 0.185, 0.24)
root = Path("engineering/film-work/solid-v2")
root.mkdir(exist_ok=True, parents=True)
args = sys.argv[sys.argv.index("--") + 1 :]
cut = json.loads(Path("gallery/film/motion-cut.json").read_text())
objects = []
for o in s.objects:
    if o.hide_render or o.type not in {"MESH", "FONT", "CURVE", "EMPTY"}:
        continue
    p, q = [o.matrix_world @ Vector(o.bound_box[i]) for i in (0, 6)]
    objects.append((o, (p + q) / 2, (p - q).length / 2))
print(
    "MESHES",
    len(objects),
    Counter({m.name: len(m.polygons) * m.users for m in bpy.data.meshes}).most_common(
        30
    ),
    flush=True,
)
for shot in cut:
    name = shot["name"]
    if "all" not in args and name not in args:
        continue
    start = shot["start"]
    end = start + shot["frames"] - 1
    probes = []
    for i in (start, (start + end) // 2, end):
        s.frame_set(i)
        probes.append(
            (
                s.camera.location.copy(),
                s.camera.rotation_quaternion @ Vector((0, 0, -1)),
            )
        )
    total = 0
    for o, c, rad in objects:
        visible = False
        for a, f in probes:
            v = c - a
            if v.length < rad + 28 or (
                v.length < rad + (430 if a.z > 40 else 190)
                and v.dot(f) > 0.52 * v.length - rad - 12
            ):
                visible = True
                break
        if o.name.startswith("City · Bays"):
            visible = False
        if visible and o.type == "MESH":
            total += len(o.data.polygons)
        if o.hide_render == visible:
            o.hide_render = not visible
    print("SHOT", name, total, flush=True)
    r.filepath = str(root.resolve() / "####")
    if "scout" in args:
        for i in (start, (start + end) // 2, end):
            s.frame_set(i)
            r.filepath = str((root / f"{i:04}.png").resolve())
            bpy.ops.render.render(write_still=True)
    else:
        s.frame_start = start
        s.frame_end = min(end, start + 5) if "test" in args else end
        r.use_overwrite = "redo" in args
        bpy.ops.render.render(animation=True)
