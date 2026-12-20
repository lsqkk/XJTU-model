import bpy as b
import sys
from pathlib import Path

s = b.context.scene
args = sys.argv[sys.argv.index("--") + 1 :]
w = int(args[0])
s.render.engine = "CYCLES"
s.cycles.device = "CPU"
s.cycles.samples = int(args[1])
s.cycles.use_adaptive_sampling = False
s.cycles.use_denoising = True
s.cycles.sample_clamp_direct = 0
s.cycles.sample_clamp_indirect = 3
s.cycles.max_bounces = 3
s.cycles.transparent_max_bounces = 48
s.render.use_compositing = False
s.render.use_sequencer = False
s.cycles.use_light_tree = True
r = s.render
r.resolution_x = w
r.resolution_y = w * 9 // 16
r.resolution_percentage = 100
r.use_border = False
r.image_settings.file_format = "PNG"
r.use_persistent_data = True
for o in s.objects:
    if o.type in ("CAMERA", "LIGHT") or o.hide_render:
        continue
    if "848-4" not in args and o.location.y < 230 and o.location.length > 5:
        o.hide_render = True
# Review-only, leaves retain their image texture and original cutout.
sun = next(o for o in s.objects if o.type == "LIGHT" and o.data.type == "SUN")


def season(autumn):
    sun.data.energy = 5.8 if autumn else 6.1
    sun.rotation_euler = (1.02, 0, -0.97) if autumn else (0.58, 0, -0.69)
    s.view_settings.exposure = 0.48 if autumn else 0.36
    for key, tint in [
        ("alder_leaves_0", (2.8, 1.25, 0.64)),
        ("plane_leaves", (4.2, 1.38, 0.55)),
        ("beech_leaves", (1.2, 1.04, 0.91)),
    ]:
        t = b.data.materials[key].node_tree
        p = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
        sock = p.inputs[0]
        if not sock.links:
            continue
        mix = t.nodes.get("Season review")
        if not mix:
            mix = t.nodes.new("ShaderNodeMixRGB")
            mix.name = "Season review"
            mix.blend_type = "MULTIPLY"
            t.links.new(sock.links[0].from_socket, mix.inputs[1])
            t.links.new(mix.outputs[0], sock)
        mix.inputs[0].default_value = 1 if autumn else 0
        mix.inputs[2].default_value = (*tint, 1)


for name in args[2:]:
    season(name.startswith("901"))
    s.camera = b.data.objects["Exterior · " + name]
    r.filepath = str(Path("gallery/review/exterior", name + ".png").resolve())
    b.ops.render.render(write_still=True)
