"""Sample Blender's saved display settings over scene-linear Rec.709."""
from array import array
import json
from pathlib import Path
import sys

import bpy


RESOLUTION = 64
TILES = 8
LOG_RANGE = 14
SCALE = 256


def main():
    output = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    output.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    scene.frame_set(1)
    dimension = TILES * RESOLUTION
    image = bpy.data.images.new("Web display transfer", dimension, dimension, alpha=True, float_buffer=True)
    image.colorspace_settings.name = "Linear Rec.709"
    pixels = array("f", [0]) * (dimension * dimension * 4)
    levels = [(2 ** (i * LOG_RANGE / (RESOLUTION - 1)) - 1) / SCALE for i in range(RESOLUTION)]
    for blue, b in enumerate(levels):
        x0 = blue % TILES * RESOLUTION
        y0 = blue // TILES * RESOLUTION
        for green, g in enumerate(levels):
            start = ((y0 + green) * dimension + x0) * 4
            span = array("f", (item for red in levels for item in (red, g, b, 1)))
            pixels[start:start + RESOLUTION * 4] = span
    image.pixels.foreach_set(pixels)
    # PNG output is already encoded for the scene's saved display device.
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    image.save_render(str(output / "display-lut.png"), scene=scene)
    (output / "display-lut.json").write_text(json.dumps({
        "resolution": RESOLUTION, "tiles": TILES, "range": LOG_RANGE, "scale": SCALE,
        "displayDevice": scene.display_settings.display_device,
        "transform": scene.view_settings.view_transform, "look": scene.view_settings.look,
        "exposure": scene.view_settings.exposure, "gamma": scene.view_settings.gamma,
    }, indent=2), encoding="utf-8")
    print("Sampled Blender display LUT", scene.view_settings.view_transform, scene.view_settings.look, flush=True)


if __name__ == "__main__":
    main()
