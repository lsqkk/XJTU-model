import bpy as b
import sys
from pathlib import Path

s = b.context.scene
a = sys.argv[sys.argv.index("--") + 1 :]
stage, w, samples = a[:3]
r = s.render
r.engine = "CYCLES"
r.resolution_percentage = 100
r.use_persistent_data = True
r.use_compositing = False
r.use_sequencer = False
r.use_border = False
r.image_settings.file_format = "PNG"
s.cycles.device = "CPU"
s.cycles.samples = int(samples)
s.cycles.max_bounces = 6
s.cycles.transparent_max_bounces = 48
s.cycles.use_denoising = True
s.cycles.use_adaptive_sampling = True
s.cycles.adaptive_threshold = 0.052
s.cycles.adaptive_min_samples = 20
sun = next(o for o in s.objects if o.type == "LIGHT" and o.data.type == "SUN")
for key in a[3:]:
    o = (
        b.data.objects["Exterior · " + key[5:]]
        if key.startswith("city-")
        else b.data.objects["Park · " + key]
    )
    s.camera = o
    r.resolution_x = int(w)
    r.resolution_y = round(int(w) / o.get("aspect", 16 / 9))
    sun.rotation_euler = (0.69, 0, -0.65)
    sun.data.energy = 5.7
    s.view_settings.exposure = 0.26
    if key in ("north", "terrace", "lake", "island", "tower"):
        sun.rotation_euler = (1.11, 0, -1.2)
        sun.data.energy = 4.7
        s.view_settings.exposure = 0.17
    r.filepath = str(Path(stage, key + ".png").resolve())
    b.ops.render.render(write_still=True)
