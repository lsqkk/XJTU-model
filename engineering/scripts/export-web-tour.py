"""Export the editable assembly and its overview to intermediate web GLBs."""
import argparse
from pathlib import Path
import sys

import bpy
from mathutils import Vector

BOUNDS = (-455, -645, 455, 475)
DETAILS = ("campus-core", "perimeter-vegetation", "campus-canteens", "qian-xuesen-library", "main-buildings", "campus-south", "teaching-buildings", "city-exterior", "xingqing-palace")


def output_gltf(path, scene, normals=True):
    bpy.context.window.scene = scene
    bpy.ops.export_scene.gltf(
        filepath=str(path), export_format="GLB", export_cameras=False,
        use_active_scene=True, export_animations=False, export_normals=normals, export_extras=True,
        export_image_format="AUTO",
        export_yup=True, export_lights=False,
    )


def in_campus(obj, matrix):
    corners = [matrix @ Vector(point) for point in obj.bound_box]
    return (max(p.x for p in corners) >= BOUNDS[0]
            and max(p.y for p in corners) >= BOUNDS[1]
            and min(p.x for p in corners) <= BOUNDS[2]
            and min(p.y for p in corners) <= BOUNDS[3])


def export_overview(folder):
    scene = bpy.context.scene
    for obj in list(scene.objects):
        if obj.type != "MESH" or obj.name in {"xingqing-palace", "vegetation", "city-exterior", "vehicles"}:
            for collection in list(obj.users_collection):
                collection.objects.unlink(obj)
    for material in bpy.data.materials:
        if not material.name.startswith("Layout · "):
            continue
        color = material.diffuse_color[:]
        material.use_nodes = True
        nodes = material.node_tree.nodes
        nodes.clear()
        shader = nodes.new('ShaderNodeBsdfPrincipled')
        output = nodes.new('ShaderNodeOutputMaterial')
        material.node_tree.links.new(shader.outputs[0], output.inputs['Surface'])
        shader.inputs["Base Color"].default_value = color
        shader.inputs["Roughness"].default_value = 0.82
    output_gltf(folder / "campus.raw.glb", scene, normals=False)


def export_details(folder, requested):
    source = bpy.context.scene
    source.frame_set(1)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    included = set()
    stack = [bpy.context.view_layer.layer_collection]
    while stack:
        layer = stack.pop()
        if not layer.exclude and not layer.collection.hide_render:
            included.update(layer.collection.objects)
            stack.extend(layer.children)

    scenes = {name: bpy.data.scenes.new(name) for name in requested}
    meshes = {}
    for instance in depsgraph.object_instances:
        obj = instance.object
        if obj.type not in {"MESH", "CURVE", "FONT"} or obj.original.hide_render:
            continue
        owner = instance.parent.original if instance.is_instance and instance.parent else obj.original
        library = owner.library or obj.original.library
        if not library or owner not in included:
            continue
        name = Path(bpy.path.abspath(library.filepath)).stem
        if name not in scenes:
            continue
        matrix = instance.matrix_world.copy()
        if name not in {"city-exterior", "xingqing-palace"} and not in_campus(obj, matrix):
            continue
        material_slots = tuple(slot.material for slot in obj.material_slots)
        key = (obj.data.as_pointer(), material_slots)
        if key not in meshes:
            mesh = bpy.data.meshes.new_from_object(obj, preserve_all_data_layers=True, depsgraph=depsgraph)
            if not len(mesh.polygons):
                continue
            for index, material in enumerate(material_slots):
                if index < len(mesh.materials):
                    mesh.materials[index] = material
            meshes[key] = mesh
        copy = bpy.data.objects.new(obj.original.name, meshes[key])
        copy.matrix_world = matrix
        scenes[name].collection.objects.link(copy)

    for name, scene in scenes.items():
        if not scene.objects:
            raise RuntimeError(f"Zone {name} has no exportable objects")
        output_gltf(folder / f"{name}.raw.glb", scene)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--overview", action="store_true")
    parser.add_argument("--zones", nargs="+", choices=DETAILS, default=DETAILS)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    folder = args.output.resolve()
    folder.mkdir(parents=True, exist_ok=True)
    if args.overview:
        export_overview(folder)
    else:
        if not bpy.data.libraries or any(lib.is_missing for lib in bpy.data.libraries):
            raise RuntimeError("Open the complete campus assembly with its linked libraries")
        export_details(folder, args.zones)


if __name__ == "__main__":
    main()
