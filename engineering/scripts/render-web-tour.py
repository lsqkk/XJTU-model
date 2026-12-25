"""Render the web atlas and equirectangular stops from the assembly in memory."""
import argparse
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--only", choices=["atlas", "library", "main"], nargs="+",
                        default=["atlas", "library", "main"])
    parser.add_argument("--samples", type=int, default=16)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    scene.frame_set(1)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = True
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.use_border = False
    scene.render.use_compositing = scene.render.use_sequencer = False

    lens = bpy.data.cameras.new("Web atlas")
    view = bpy.data.objects.new(lens.name, lens)
    scene.collection.objects.link(view)
    for key in args.only:
        if key == "atlas":
            lens.type = "ORTHO"
            lens.ortho_scale = 1120
            view.location = (0, -85, 1400)
            view.rotation_euler = (0, 0, 0)
            width, height = 1920, 1920
        else:
            reference = scene.objects["X5 · " + {"library": "Inside", "main": "Spine"}[key]]
            view.location = reference.matrix_world.translation
            # Camera forward is north, with a level horizon and Blender's +Z as up.
            view.rotation_euler = Vector((0, 1, 0)).to_track_quat("-Z", "Y").to_euler()
            lens.type = "PANO"
            lens.panorama_type = "EQUIRECTANGULAR"
            lens.longitude_min, lens.longitude_max = -math.pi, math.pi
            width, height = 3072, 1536
        lens.clip_end = 8000
        scene.camera = view
        scene.render.resolution_x, scene.render.resolution_y = width, height
        scene.render.filepath = str((args.output / f"{key}.png").resolve())
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
