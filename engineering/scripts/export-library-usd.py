"""Export the library and adjacent campus meshes from the frame-one assembly."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import json
import math
import re
import sys

import bpy
from mathutils import Matrix, Vector
from pxr import Gf, Sdf, Usd, UsdGeom, UsdShade, UsdUtils, Vt

from importlib.util import spec_from_file_location, module_from_spec

audit_spec = spec_from_file_location("material_audit", Path(__file__).with_name("audit-web-materialx.py"))
audit = module_from_spec(audit_spec)
audit_spec.loader.exec_module(audit)
surface_spec = spec_from_file_location("surface_graphs", Path(__file__).with_name("library-surface-graphs.py"))
surface_graphs = module_from_spec(surface_spec)
surface_spec.loader.exec_module(surface_graphs)

WIDTH, HEIGHT = 1280, 800
Y_UP = Matrix.Rotation(math.radians(-90), 4, 'X')
ZONE = "qian-xuesen-library.blend"
CONTEXT = (-105, 105, -120, 162)
TREES = re.compile(r"chestnut|alder|birch|beech|pine|plane|willow|maple|poplar|shrub|cedar|cypress|ginkgo|^tree|leaf|新老叶|树冠|灌木|柳树", re.I)


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")


def library_file(datablock):
    return datablock.library.filepath.replace("\\", "/") if datablock.library else ""


def camera_data(camera, scene):
    projection = camera.calc_matrix_camera(
        bpy.context.evaluated_depsgraph_get(), x=WIDTH, y=HEIGHT,
        scale_x=scene.render.pixel_aspect_x, scale_y=scene.render.pixel_aspect_y,
    )
    return {
        "matrix": [list(row) for row in Y_UP @ camera.matrix_world],
        "projection": [list(row) for row in projection],
        "near": camera.data.clip_start, "far": camera.data.clip_end,
        "name": camera.name,
    }


def get_cameras(scene):
    lens = bpy.data.cameras.new("Library exterior comparison")
    lens.lens = 23
    lens.clip_end = 8000
    exterior = bpy.data.objects.new(lens.name, lens)
    scene.collection.objects.link(exterior)
    exterior.location = (-49, -80, 43)
    exterior.rotation_euler = (Vector((0, -7, 18)) - exterior.location).to_track_quat("-Z", "Y").to_euler()
    auxiliary = {}
    for key, position, target, focal_length in (
        ("ground", (-14, -65, 3.5), (0, -50, 1), 25),
        ("roof", (-11, -17, 46), (5, -36, 11), 26),
    ):
        camera_data = bpy.data.cameras.new("Library " + key + " comparison")
        camera_data.lens, camera_data.clip_end = focal_length, 8000
        camera = bpy.data.objects.new(camera_data.name, camera_data)
        scene.collection.objects.link(camera)
        camera.location = position
        camera.rotation_euler = (Vector(target) - camera.location).to_track_quat("-Z", "Y").to_euler()
        auxiliary[key] = camera
    bpy.context.view_layer.update()
    return {
        **auxiliary,
        "exterior": exterior,
        "interior": scene.objects["X5 · Inside"],
        "entrance": scene.objects["X5 · Library"],
        "north": scene.objects["X4 · Entry"],
    }


def near_library(obj, matrix):
    x0, x1, y0, y1 = CONTEXT
    corners = [matrix @ Vector(point) for point in obj.bound_box]
    return (min(p.x for p in corners) < x1 and max(p.x for p in corners) > x0
            and min(p.y for p in corners) < y1 and max(p.y for p in corners) > y0)


def light_data(obj):
    light = obj.data
    return {
        "name": obj.name, "type": light.type, "color": list(light.color),
        "power": light.energy, "matrix": [list(row) for row in Y_UP @ obj.matrix_world],
        "size": getattr(light, "size", 0), "sizeY": getattr(light, "size_y", 0),
        "shape": getattr(light, "shape", ""), "angle": getattr(light, "angle", 0),
    }


def brick_preview(nodes):
    brick = next((n for n in nodes if n.type == "TEX_BRICK"), None)
    if not brick or not brick.inputs["Vector"].links:
        return None
    combine = brick.inputs["Vector"].links[0].from_node
    if combine.type != "COMBXYZ":
        return None

    def direction(output):
        node = output.node
        if node.type == "SEPXYZ" and node.inputs[0].links:
            source = node.inputs[0].links[0].from_socket
            if source.node.type == "NEW_GEOMETRY" and source.name == "Position":
                return Vector(tuple(float(axis == output.name) for axis in "XYZ"))
        if node.type == "MATH" and node.operation in {"ADD", "SUBTRACT"} and all(s.links for s in node.inputs[:2]):
            a, b = (direction(s.links[0].from_socket) for s in node.inputs[:2])
            if a is not None and b is not None:
                return a + b if node.operation == "ADD" else a - b
        return None

    axes = [direction(socket.links[0].from_socket) if socket.links else None for socket in combine.inputs[:2]]
    if any(axis is None for axis in axes):
        return None
    colors = []
    for name in ("Color1", "Color2"):
        socket = brick.inputs[name]
        ramp = socket.links[0].from_node if socket.links else None
        colors.extend([list(item.color[:3]) for item in ramp.color_ramp.elements]
                      if ramp and ramp.type == "VALTORGB" else [list(socket.default_value[:3])])
    if any(brick.inputs[name].is_linked for name in ("Scale", "Mortar Size", "Brick Width", "Row Height", "Mortar")):
        return None
    value = lambda name: brick.inputs[name].default_value
    return {
        "axes": [list((Y_UP @ axis.to_4d()).xyz) for axis in axes],
        "size": [value("Brick Width") / value("Scale"), value("Row Height") / value("Scale")],
        "joint": value("Mortar Size") / value("Scale"),
        "offset": brick.offset, "frequency": brick.offset_frequency,
        "colors": [colors[0], colors[-1]], "mortar": list(value("Mortar")[:3]),
    }


def material_source(material):
    nodes = material.node_tree.nodes if material.use_nodes else []
    principled = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
    parameters = {}
    if principled:
        for name in ("Base Color", "Roughness", "Metallic", "Alpha", "Transmission Weight", "IOR"):
            socket = principled.inputs[name]
            if not socket.is_linked:
                value = socket.default_value
                parameters[name] = value if isinstance(value, float) else list(value[:3])
    surface = next((n for n in nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
    return {
        "parameters": parameters,
        "brick": brick_preview(nodes),
        "usesTransparentBSDF": any(n.type == "BSDF_TRANSPARENT" for n in nodes),
        "surfaceType": surface.inputs["Surface"].links[0].from_node.type
        if surface and surface.inputs["Surface"].links else "",
    }


def export_scene(source, output, metadata):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    excluded = set()
    for collection in bpy.data.collections:
        if collection.hide_render:
            excluded.update(collection.all_objects)
    zone_objects = {
        obj for col in source.collection.children if library_file(col).endswith("/" + ZONE)
        for obj in col.all_objects
    }
    scene = bpy.data.scenes.new("Library web export")
    graph_assets = surface_graphs.SurfaceGraphs(output)
    materials, meshes, simplify = {}, {}, {}
    counts = Counter()
    repeated = defaultdict(list)
    for instance in depsgraph.object_instances:
        evaluated = instance.object
        obj = evaluated.original
        if obj.hide_render or obj in excluded or (
            instance.is_instance and (instance.parent.original.hide_render or instance.parent.original in excluded)
        ):
            continue
        matrix = instance.matrix_world.copy()
        if obj.type == "LIGHT":
            if obj.data.type == "SUN" or (-110 < matrix.translation.x < 110 and -115 < matrix.translation.y < 150):
                metadata["lights"].append(light_data(evaluated))
                copy = bpy.data.objects.new(obj.name, obj.data)
                scene.collection.objects.link(copy)
                copy.matrix_world = matrix
            continue
        if obj.type not in {"MESH", "CURVE", "FONT", "SURFACE"}:
            continue
        is_library = obj in zone_objects or (
            instance.is_instance and instance.parent.original in zone_objects
        )
        if not is_library and (
            library_file(obj).endswith(("/city-exterior.blend", "/xingqing-palace.blend"))
            or not near_library(evaluated, matrix)
        ):
            continue
        data_name = evaluated.data.name
        tree = TREES.search(data_name) or any(TREES.search(slot.material.name) for slot in evaluated.material_slots if slot.material)
        if tree and not is_library and (
            abs(matrix.translation.x) > 68 or not -105 < matrix.translation.y < 150
        ):
            continue

        slots = tuple(slot.material for slot in evaluated.material_slots)
        key = (evaluated.data, slots)
        if key not in meshes:
            mesh = bpy.data.meshes.new_from_object(evaluated, preserve_all_data_layers=True, depsgraph=depsgraph)
            meshes[key] = mesh
            for i, material in enumerate(slots):
                if material is None:
                    continue
                if material not in materials:
                    copied, converted, skipped = audit.migrate_mix_material(material)
                    if copied == material:
                        copied = material.copy()
                    identity = library_file(material) + "\n" + material.name
                    copied.name = "Surface_" + hashlib.sha256(identity.encode()).hexdigest()[:16]
                    materials[material] = copied
                    metadata["materials"][copied.name] = {
                        "name": material.name, "library": library_file(material),
                        "legacyMixConverted": converted, "legacyMixSkipped": skipped,
                        **material_source(material),
                        "graph": graph_assets.material(material),
                        "sourceNodes": dict(Counter(node.type for node in material.node_tree.nodes))
                        if material.use_nodes else {},
                    }
                if i < len(mesh.materials):
                    mesh.materials[i] = materials[material]
        mesh = meshes[key]
        if not mesh.polygons:
            continue
        if tree and len(mesh.polygons) > 4200:
            simplify[mesh] = 4200
        elif not is_library and re.search(r"student|pedestrian|jacket|hoodie|young.man|woman|walking|shirt", data_name, re.I) and len(mesh.polygons) > 3800:
            simplify[mesh] = 3800
        elif not is_library and len(mesh.polygons) > 85000:
            simplify[mesh] = 85000
        if tree and not is_library and matrix.to_3x3().determinant() > 0:
            repeated[mesh].append(matrix)
            counts["context"] += 1
            counts["faces"] += len(mesh.polygons)
            continue
        copy = bpy.data.objects.new(obj.name, mesh)
        scene.collection.objects.link(copy)
        copy.matrix_world = matrix
        counts["library" if is_library else "context"] += 1
        counts["faces"] += len(mesh.polygons)

    if not counts["library"]:
        raise RuntimeError("No library meshes found in linked assembly")
    print("WEB GEOMETRY", dict(counts), "unique meshes", len(meshes), flush=True)
    metadata["objects"] = dict(counts)
    prototypes = {}
    for index, (mesh, matrices) in enumerate(repeated.items()):
        name = f"Vegetation_{index:04d}"
        copy = bpy.data.objects.new(name, mesh)
        scene.collection.objects.link(copy)
        if len(matrices) == 1:
            copy.matrix_world = matrices[0]
        else:
            prototypes[name] = matrices
    bpy.context.window.scene = scene
    for mesh, target in simplify.items():
        temporary = bpy.data.objects.new("Decimation input", mesh)
        scene.collection.objects.link(temporary)
        modifier = temporary.modifiers.new("Preview polygon budget", "DECIMATE")
        modifier.ratio = target / len(mesh.polygons)
        graph = bpy.context.evaluated_depsgraph_get()
        evaluated = temporary.evaluated_get(graph)
        reduced = bpy.data.meshes.new_from_object(evaluated, preserve_all_data_layers=True, depsgraph=graph)
        bpy.data.objects.remove(temporary, do_unlink=True)
        mesh.user_remap(reduced)
        bpy.data.meshes.remove(mesh)
    metadata["sourceImages"] = {"exported": len(graph_assets.images), "missing": sorted(graph_assets.missing)}
    metadata["simplifiedMeshes"] = len(simplify)
    metadata["objects"]["exportFaces"] = sum(len(o.data.polygons) for o in scene.objects if o.type == "MESH")
    for camera in get_review_cameras(source):
        copy = bpy.data.objects.new(camera.name, camera.data)
        scene.collection.objects.link(copy)
        copy.matrix_world = camera.matrix_world
    raw = output / "library.usdc"
    result = bpy.ops.wm.usd_export(
        filepath=str(raw), export_materials=True, generate_materialx_network=True,
        generate_preview_surface=True, export_textures=True, relative_paths=True,
        export_lights=True, export_cameras=True, export_animation=False,
        triangulate_meshes=True, use_instancing=True, export_subdivision='IGNORE',
        convert_world_material=False,
    )
    if result != {'FINISHED'}:
        raise RuntimeError(f"USD export failed: {result}")
    stage = Usd.Stage.Open(str(raw))
    if not stage or not stage.GetDefaultPrim():
        raise RuntimeError("USD stage has no default prim")
    point_count = 0
    if prototypes:
        instancer = UsdGeom.PointInstancer.Define(stage, "/root/NearbyVegetation")
        targets, indices, positions, orientations, scales = [], [], [], [], []
        for name, matrices in prototypes.items():
            path = Sdf.Path(f"/root/{name}")
            if not stage.GetPrimAtPath(path):
                raise RuntimeError(f"Missing vegetation prototype {path}")
            indices.extend([len(targets)] * len(matrices))
            targets.append(path)
            for matrix in matrices:
                pos, rot, scale = matrix.decompose()
                positions.append(Gf.Vec3f(*pos))
                orientations.append(Gf.Quath(rot.w, Gf.Vec3h(rot.x, rot.y, rot.z)))
                scales.append(Gf.Vec3f(*scale))
        instancer.CreatePrototypesRel().SetTargets(targets)
        instancer.CreateProtoIndicesAttr(Vt.IntArray(indices))
        instancer.CreatePositionsAttr(Vt.Vec3fArray(positions))
        instancer.CreateOrientationsAttr(Vt.QuathArray(orientations))
        instancer.CreateScalesAttr(Vt.Vec3fArray(scales))
        point_count = len(indices)
        stage.GetRootLayer().Save()
    types = Counter()
    shaders = Counter()
    connected = set()
    bound = Counter()
    missing = set()
    textures = set()
    for prim in stage.Traverse():
        types[str(prim.GetTypeName())] += 1
        if prim.IsA(UsdShade.Material):
            if UsdShade.Material(prim).GetSurfaceOutput("mtlx").HasConnectedSource():
                connected.add(prim.GetName())
        if prim.IsA(UsdShade.Shader):
            shaders[str(UsdShade.Shader(prim).GetIdAttr().Get())] += 1
        if prim.IsA(UsdGeom.Mesh) or prim.IsA(UsdGeom.Subset):
            material, _ = UsdShade.MaterialBindingAPI(prim).ComputeBoundMaterial()
            if material:
                bound[material.GetPrim().GetName()] += 1
        for attr in prim.GetAttributes():
            if attr.GetTypeName() == Sdf.ValueTypeNames.Asset:
                value = attr.Get()
                if value and value.path:
                    if not value.resolvedPath:
                        missing.add(value.path)
                    textures.add(value.path)
    prims = [prim for prim in stage.Traverse(Usd.TraverseInstanceProxies()) if prim.IsA(UsdGeom.Mesh)]
    if not prims or not connected or not bound or missing:
        raise RuntimeError(f"Stage validation failed: {len(prims)} meshes, {len(connected)} MaterialX networks, missing assets: {sorted(missing)}")
    metadata["usd"] = {
        "meshPrims": len(prims), "pointInstances": point_count, "types": dict(types), "shaders": dict(shaders),
        "materialX": sorted(connected), "bindings": dict(bound),
        "withoutMaterialX": sorted(set(bound) - connected), "textures": sorted(textures),
    }
    if not UsdUtils.CreateNewUsdzPackage(Sdf.AssetPath(str(raw)), str(output / "library.usdz")):
        raise RuntimeError("USDZ packaging failed")
    package = Usd.Stage.Open(str(output / "library.usdz"))
    if not package or not package.GetDefaultPrim():
        raise RuntimeError("Packaged USD failed to reopen")
    bpy.context.window.scene = source


def get_review_cameras(source):
    return [source.objects["Library exterior comparison"], source.objects["X5 · Inside"]]


def set_render(scene, samples):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_percentage = 100
    scene.render.use_border = False
    scene.render.use_compositing = scene.render.use_sequencer = False
    scene.render.use_file_extension = True


def render_environment(source, output):
    scene = bpy.data.scenes.new("Library sky capture")
    bpy.context.window.scene = scene
    scene.world = source.world
    set_render(scene, 2)
    scene.cycles.use_denoising = False
    scene.render.resolution_x, scene.render.resolution_y = 1024, 512
    scene.render.image_settings.file_format = "OPEN_EXR"
    scene.render.image_settings.color_mode = "RGB"
    lens = bpy.data.cameras.new("Sky")
    lens.type = "PANO"
    lens.panorama_type = "EQUIRECTANGULAR"
    camera = bpy.data.objects.new("Sky", lens)
    # Match Three's equirectangular longitude at the antimeridian and +Y zenith.
    camera.rotation_euler = (math.pi / 2, 0, -math.pi / 2)
    scene.collection.objects.link(camera)
    scene.camera = camera
    scene.render.filepath = str(output / "sky.exr")
    bpy.ops.render.render(write_still=True)
    bpy.context.window.scene = source


def render_review(source, cameras, output, samples):
    set_render(source, samples)
    source.render.resolution_x, source.render.resolution_y = WIDTH, HEIGHT
    source.render.image_settings.file_format = "PNG"
    source.render.image_settings.color_mode = "RGB"
    source.render.use_motion_blur = False
    for key in ("interior", "exterior", "north", "ground", "roof"):
        camera = cameras[key]
        camera.data.dof.use_dof = False
        source.camera = camera
        source.render.filepath = str(output / f"blender-{key}.png")
        bpy.ops.render.render(write_still=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--review", action="store_true")
    parser.add_argument("--review-only", action="store_true")
    parser.add_argument("--samples", type=int, default=12)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    source = bpy.context.scene
    source.frame_set(1)
    cameras = get_cameras(source)
    if args.review_only:
        render_review(source, cameras, output, args.samples)
        return
    metadata = {
        "blender": bpy.app.version_string, "frame": 1, "size": [WIDTH, HEIGHT],
        "coordinates": "USD Z up; camera and light matrices converted to Three.js Y up",
        "cameras": {key: camera_data(cam, source) for key, cam in cameras.items()},
        "view": {
            "transform": source.view_settings.view_transform, "look": source.view_settings.look,
            "exposure": source.view_settings.exposure, "world": source.world.name,
        },
        "lights": [], "materials": {},
    }
    export_scene(source, output, metadata)
    render_environment(source, output)
    if args.review:
        render_review(source, cameras, output, args.samples)
    dump(output / "scene.json", metadata)


if __name__ == "__main__":
    main()
