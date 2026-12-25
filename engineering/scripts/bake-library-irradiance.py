"""Bake scene-linear diffuse irradiance with the authored Cycles scene."""
import argparse
from array import array
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector


# Points are authored in the same meter-based Z-up space as the assembly.
DOMAINS = (
    ("campus", (-108, -126), (108, 165), (27, 36),
     (-4, -1, 1.2, 3.5, 7.5, 13, 22, 37, 59, 91)),
    ("north-lobby", (-15, 79), (14, 119), (16, 21),
     (-1.9, -.3, .8, 2, 3.6, 5.3, 7.2, 9.5, 13, 18)),
)
AXES = tuple(Vector(axis) for axis in ((1, 0, 0), (-1, 0, 0), (0, 1, 0),
                                       (0, -1, 0), (0, 0, 1), (0, 0, -1)))


CAMPUS_DOMAIN = ("full-campus", (-580, -690), (580, 620), (39, 44),
                 (-5, -.4, 1.8, 5, 10, 17, 29, 49, 90, 170))


def create_meter(scene, regions):
    vertices = []
    faces = []
    domains = []
    cards = []
    for direction in AXES:
        side = direction.cross(Vector((0, 0, 1) if abs(direction.z) < .9 else (0, 1, 0))).normalized()
        upward = direction.cross(side).normalized()
        cards.append((direction * .041 - side * .008 - upward * .005,
                      direction * .041 + side * .008 - upward * .005,
                      direction * .041 + upward * .010))
    for name, start, end, shape, levels in regions:
        nx, ny = shape
        first = len(faces)
        for card in cards:
            for z in levels:
                for j in range(ny):
                    y = start[1] + (end[1] - start[1]) * j / (ny - 1)
                    for i in range(nx):
                        x = start[0] + (end[0] - start[0]) * i / (nx - 1)
                        center = Vector((x, y, z))
                        length = len(vertices)
                        vertices.extend(tuple(center + corner) for corner in card)
                        faces.append((length, length + 1, length + 2))
        domains.append({
            "name": name, "min": start, "max": end, "size": [nx, ny, len(levels)],
            "levels": levels, "offset": first, "count": len(faces) - first,
        })
    mesh = bpy.data.meshes.new("Diffuse meters")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    colors = mesh.color_attributes.new(name="Irradiance", type="FLOAT_COLOR", domain="CORNER")
    mesh.color_attributes.active_color = colors
    material = bpy.data.materials.new("Calibrated white Lambertian")
    material.use_nodes = True
    tree = material.node_tree
    tree.nodes.clear()
    surface = tree.nodes.new("ShaderNodeBsdfDiffuse")
    surface.inputs["Color"].default_value = (1, 1, 1, 1)
    output = tree.nodes.new("ShaderNodeOutputMaterial")
    tree.links.new(surface.outputs[0], output.inputs["Surface"])
    mesh.materials.append(material)
    meter = bpy.data.objects.new("Web irradiance meters", mesh)
    scene.collection.objects.link(meter)
    for prop in ("visible_shadow", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
        setattr(meter, prop, False)
    for obj in bpy.context.selected_objects:
        obj.select_set(False)
    meter.select_set(True)
    bpy.context.view_layer.objects.active = meter
    return meter, colors, domains


def bake_pass(colors, channel):
    if bpy.ops.object.bake(type="DIFFUSE", target="VERTEX_COLORS", pass_filter={channel}) != {"FINISHED"}:
        raise RuntimeError(f"Diffuse {channel} bake failed")
    data = array("f", [0]) * (len(colors.data) * 4)
    colors.data.foreach_get("color", data)
    rgb = array("f")
    # Average the three independently offset corners of each measurement card.
    for i in range(0, len(data), 12):
        rgb.extend(max(0., (data[i+k] + data[i+k+4] + data[i+k+8]) / 3.) for k in range(3))
    return rgb


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--samples", type=int, default=12)
    parser.add_argument("--campus", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    scene = bpy.context.scene
    scene.frame_set(1)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = False
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 5
    scene.render.bake.use_selected_to_active = False
    meter, colors, domains = create_meter(scene, (CAMPUS_DOMAIN,) if args.campus else DOMAINS)
    print(f"Baking {len(meter.data.polygons)} directional measurements", flush=True)
    bounced = bake_pass(colors, "INDIRECT")
    changed = []
    for light in scene.objects:
        if light.type == "LIGHT" and not light.hide_render:
            light.hide_render = True
            changed.append(light)
    try:
        sky = bake_pass(colors, "DIRECT")
    finally:
        for light in changed:
            light.hide_render = False
    values = array("f", (a + b for a, b in zip(sky, bounced, strict=True)))
    if sys.byteorder != "little":
        values.byteswap()
    args.output.mkdir(parents=True, exist_ok=True)
    stem = "campus-irradiance" if args.campus else "irradiance"
    with (args.output / (stem + ".bin")).open("wb") as stream:
        values.tofile(stream)
    (args.output / (stem + ".json")).write_text(json.dumps({
        "frame": 1, "samples": args.samples, "domains": domains,
        "basis": "+x,-x,+y,-y,+z,-z", "encoding": "linear RGB float32",
        "pass": "Cycles direct world plus indirect world and authored lights",
    }, indent=2), encoding="utf-8")
    print("Irradiance saved", len(values) // 3, "cards", flush=True)


if __name__ == "__main__":
    main()
