"""Build a spatially indexed viewport stage of the linked campus assembly."""
from collections import defaultdict
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import hashlib
import json
import math
import shutil
import sys

import bpy
import numpy as np
from mathutils import Vector
from pxr import Gf, Sdf, Usd, UsdGeom, Vt


def sibling(name):
    spec = spec_from_file_location(name, Path(__file__).with_name(name + ".py"))
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


library = sibling("export-library-usd")
CELL_SIZE = 144
# The near clipping extent is the modeled campus and the walkable city edges.
# Surrounding city blocks are retained when authored as broader context.
PLAY_BOUNDS = (-550, 550, -665, 590)
FULL_BOUNDS = (-950, 950, -900, 990)


def cell_for(obj, matrix):
    corners = [matrix @ Vector(point) for point in obj.bound_box]
    lo = tuple(min(p[i] for p in corners) for i in (0, 1))
    hi = tuple(max(p[i] for p in corners) for i in (0, 1))
    x0, x1, y0, y1 = FULL_BOUNDS
    if hi[0] < x0 or lo[0] > x1 or hi[1] < y0 or lo[1] > y1:
        return None
    if max(hi[i] - lo[i] for i in (0, 1)) > CELL_SIZE * 1.6:
        return "global"
    return f"{math.floor((lo[0]+hi[0]) / (2*CELL_SIZE))}/{math.floor((lo[1]+hi[1]) / (2*CELL_SIZE))}"


def optional_cameras(scene):
    existing = library.get_cameras(scene)
    landmarks = {
        "main-hall": (-25, -191, 66, 0, -190, 16),
        "north-axis": (-21, 289, 49, 2, 262, 12),
        "south-gate": (-16, -540, 36, 0, -575, 8),
        "campus-overview": (88, -320, 122, -6, -80, 14),
    }
    for key, (x, y, z, tx, ty, tz) in landmarks.items():
        camera = bpy.data.cameras.new("Campus " + key)
        camera.lens = 24 if key == "campus-overview" else 28
        camera.clip_end = 5600
        obj = bpy.data.objects.new(camera.name, camera)
        scene.collection.objects.link(obj)
        obj.location = (x, y, z)
        obj.rotation_euler = (Vector((tx, ty, tz)) - obj.location).to_track_quat("-Z", "Y").to_euler()
        existing[key] = obj
    bpy.context.view_layer.update()
    return existing


def context_asset(obj):
    path = library.library_file(obj)
    return path.endswith(("/city-exterior.blend", "/xingqing-palace.blend", "/perimeter-vegetation.blend"))


def simplify(mesh, budget, scene, architectural=False, min_ratio=None):
    if not budget or len(mesh.polygons) <= budget:
        return mesh
    if architectural and len(mesh.polygons) <= (4500 if min_ratio is None else 1200):
        # Already compact architectural mesh: keep walls, eaves, and roof ridges 100% intact.
        return mesh
    item = bpy.data.objects.new("Simplification source", mesh)
    scene.collection.objects.link(item)
    floor_ratio = min_ratio if min_ratio is not None else (0.30 if architectural else 0.02)
    if architectural and len(mesh.polygons) <= 18000:
        # Preserve rectangular walls, roof ridges, UV seams, and material boundaries
        # using fast planar dissolve only on medium-sized architectural meshes.
        dissolve = item.modifiers.new("Planar dissolve", "DECIMATE")
        dissolve.decimate_type = "DISSOLVE"
        dissolve.angle_limit = math.radians(4.5 if min_ratio is None else 6.0)
        dissolve.use_dissolve_boundaries = False
        dissolve.delimit = {"UV", "MATERIAL", "SHARP"}
        depsgraph = bpy.context.evaluated_depsgraph_get()
        clean = bpy.data.meshes.new_from_object(
            item.evaluated_get(depsgraph), preserve_all_data_layers=True, depsgraph=depsgraph)
        bpy.data.objects.remove(item, do_unlink=True)
        if not clean.polygons:
            return mesh
        if len(clean.polygons) <= max(budget, 4800 if min_ratio is None else budget):
            return clean
        item = bpy.data.objects.new("Architecture collapse", clean)
        scene.collection.objects.link(item)
        modifier = item.modifiers.new("Viewport density", "DECIMATE")
        modifier.ratio = max(floor_ratio, budget / len(clean.polygons))
        modifier.delimit = {"UV", "MATERIAL", "SHARP"}
        depsgraph = bpy.context.evaluated_depsgraph_get()
        candidate = bpy.data.meshes.new_from_object(
            item.evaluated_get(depsgraph), preserve_all_data_layers=True, depsgraph=depsgraph)
        bpy.data.objects.remove(item, do_unlink=True)
        return candidate if candidate.polygons else clean
    modifier = item.modifiers.new("Viewport density", "DECIMATE")
    modifier.ratio = max(floor_ratio, budget / len(mesh.polygons))
    modifier.delimit = {"UV", "MATERIAL", "SHARP"} if architectural else {"UV", "MATERIAL"}
    depsgraph = bpy.context.evaluated_depsgraph_get()
    candidate = bpy.data.meshes.new_from_object(
        item.evaluated_get(depsgraph), preserve_all_data_layers=True, depsgraph=depsgraph)
    bpy.data.objects.remove(item, do_unlink=True)
    return candidate if candidate.polygons else mesh


def canopy_slots(mesh, sources):
    result = set()
    for slot, material in enumerate(mesh.materials):
        graph = sources.get(material.name, {}).get("graph") if material else None
        if graph and any(node["type"] == "BSDF_TRANSLUCENT" for node in graph["nodes"]):
            result.add(slot)
    return result


def copy_faces(positions, faces, records, mesh, chosen, expansion=1):
    uv = mesh.uv_layers.active
    existing = {}
    for index in chosen:
        polygon = mesh.polygons[int(index)]
        local = []
        for vertex_index in polygon.vertices:
            if expansion > 1:
                vertex = mesh.vertices[vertex_index].co
                local.append(len(positions))
                positions.append(tuple(polygon.center + (vertex - polygon.center) * expansion))
            else:
                if vertex_index not in existing:
                    existing[vertex_index] = len(positions)
                    positions.append(tuple(mesh.vertices[vertex_index].co))
                local.append(existing[vertex_index])
        faces.append(local)
        records.append((polygon.material_index, polygon.use_smooth,
                        [tuple(uv.data[i].uv) for i in polygon.loop_indices] if uv else []))


def finish_faces(mesh, materials, positions, faces, records, uv_name):
    mesh.from_pydata(positions, [], faces)
    for material in materials:
        mesh.materials.append(material)
    uv = mesh.uv_layers.new(name=uv_name) if any(record[2] for record in records) else None
    for polygon, (index, smooth, coordinates) in zip(mesh.polygons, records, strict=True):
        polygon.material_index = index
        polygon.use_smooth = smooth
        if uv:
            for loop, coord in zip(polygon.loop_indices, coordinates):
                uv.data[loop].uv = coord
    mesh.update()
    return mesh


def vegetation_lod(source, budget, scene, foliage):
    if not foliage or len(source.polygons) <= budget:
        return simplify(source, budget, scene)
    indices = np.empty(len(source.polygons), dtype=np.int32)
    source.polygons.foreach_get("material_index", indices)
    shell = ~np.isin(indices, list(foliage))
    shell_indices = np.flatnonzero(shell)
    if not np.any(~shell):
        return simplify(source, budget, scene)
    uv_name = source.uv_layers.active.name if source.uv_layers.active else "UVMap"
    bark = None
    if len(shell_indices):
        p, f, r = [], [], []
        copy_faces(p, f, r, source, shell_indices)
        temp = finish_faces(bpy.data.meshes.new("Woody surfaces"), source.materials, p, f, r, uv_name)
        # Keep higher bark fidelity so branches never collapse into giant hanging origami triangles.
        bark = simplify(temp, max(480, round(budget * .42)), scene)
    p, f, r = [], [], []
    if bark:
        copy_faces(p, f, r, bark, range(len(bark.polygons)))
    leaf_budget = max(48, round(budget * .72))
    for slot in sorted(foliage):
        candidates = np.flatnonzero(indices == slot)
        if not len(candidates):
            continue
        count = min(len(candidates), max(12, round(leaf_budget * len(candidates) / np.count_nonzero(~shell))))
        selection = ((np.arange(count) + .5) * len(candidates) / count).astype(np.int32)
        # Cap leaf expansion to 1.85x (was 4.8x) to prevent giant flat floating leaf cards up close.
        expansion = min(1.85, math.sqrt(len(candidates) / count) * 1.05)
        copy_faces(p, f, r, source, candidates[selection], expansion)
    return finish_faces(bpy.data.meshes.new(source.name + " canopy LOD"), source.materials, p, f, r, uv_name)


def stage_objects(source, output, metadata):
    graph_assets = library.surface_graphs.SurfaceGraphs(output)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    hidden = {o for collection in bpy.data.collections if collection.hide_render for o in collection.all_objects}
    library_objects = {obj for collection in source.collection.children
                       if library.library_file(collection).endswith("/" + library.ZONE)
                       for obj in collection.all_objects}
    export = bpy.data.scenes.new("Campus viewport")
    materials, geometry, registered = {}, {}, {}
    palettes = defaultdict(list)
    totals = defaultdict(int)
    for instance in depsgraph.object_instances:
        obj = instance.object
        original = obj.original
        parent = instance.parent.original if instance.is_instance else None
        if original.hide_render or original in hidden or (parent and (parent.hide_render or parent in hidden)):
            continue
        if obj.type == "LIGHT":
            if obj.data.type == "SUN" or -110 < obj.location.x < 110 and -115 < obj.location.y < 150:
                metadata["lights"].append(library.light_data(obj))
            continue
        if obj.type not in {"MESH", "CURVE", "FONT", "SURFACE"}:
            continue
        matrix = instance.matrix_world.copy()
        cell = cell_for(obj, matrix)
        if cell is None:
            continue
        slots = tuple(slot.material for slot in obj.material_slots)
        source_data = obj.data
        near = original in library_objects or parent in library_objects
        far = context_asset(original) or bool(parent and context_asset(parent))
        tree = library.TREES.search(source_data.name) or any(library.TREES.search(m.name) for m in slots if m)
        # Keep source library hero geometry; aggressively lighten mid/far/context foliage and giant non-near global meshes.
        target = 0
        if tree:
            target = 5200 if near else 680 if far else 3000
        elif far:
            target = 18_000 if cell == "global" else 26_000
        elif not near:
            target = 45_000 if cell == "global" else 100_000
        key = (source_data, slots, target)
        if key not in geometry:
            mesh = bpy.data.meshes.new_from_object(obj, preserve_all_data_layers=True, depsgraph=depsgraph)
            geometry[key] = mesh
            for i, material in enumerate(slots):
                if not material:
                    continue
                if material not in materials:
                    converted, _, _ = library.audit.migrate_mix_material(material)
                    if converted == material:
                        converted = material.copy()
                    identity = library.library_file(material) + "\n" + material.name
                    converted.name = "Surface_" + hashlib.sha256(identity.encode()).hexdigest()[:16]
                    materials[material] = converted
                    metadata["materials"][converted.name] = {
                        "library": library.library_file(material), "name": material.name,
                        **library.material_source(material), "graph": graph_assets.material(material),
                    }
                if i < len(mesh.materials):
                    mesh.materials[i] = materials[material]
        mesh = geometry[key]
        if not mesh.polygons:
            continue
        extent = max(abs(obj.dimensions.x), abs(obj.dimensions.y), abs(obj.dimensions.z))
        palettes[mesh].append((cell, matrix, original.name, target, bool(tree), extent))
        totals["sourceObjects"] += 1
        totals["sourceFaces"] += len(mesh.polygons)

    work = bpy.data.scenes.new("Campus mesh simplification")
    bpy.context.window.scene = work
    placements = defaultdict(list)
    overview = defaultdict(list)
    for index, (authored, matrices) in enumerate(palettes.items()):
        budget = matrices[0][3]
        is_tree = matrices[0][4]
        foliage = canopy_slots(authored, metadata["materials"]) if is_tree else set()
        mesh = vegetation_lod(authored, budget, work, foliage) if foliage else simplify(authored, budget, work)
        # USD PointInstancer uses a TRS decomposition. Mirrored objects retain their authored Xform.
        can_instance = len(matrices) >= 2 and all(row[1].to_3x3().determinant() > 0 for row in matrices)
        if can_instance:
            name = f"Prototype_{index:06d}"
            item = bpy.data.objects.new(name, mesh)
            export.collection.objects.link(item)
            for cell, matrix, *_ in matrices:
                placements[cell].append((name, matrix))
            totals["instances"] += len(matrices)
        else:
            for order, (cell, matrix, source_name, *_) in enumerate(matrices):
                name = f"CampusMesh_{index:06d}_{order:03d}"
                item = bpy.data.objects.new(name, mesh)
                export.collection.objects.link(item)
                item.matrix_world = matrix
                item["sourceName"] = source_name
                registered[name] = cell
        distant = [row for row in matrices if row[0] != "global" and row[5] >= 2.8]
        if distant:
            # Protect landmark facade silhouettes (min_ratio=0.12 for arch) while keeping distant context compact.
            limit = 220 if is_tree else min(2400, max(480, len(mesh.polygons) // 3))
            reduced = vegetation_lod(authored, limit, work, foliage) if foliage else simplify(mesh, limit, work, architectural=not is_tree, min_ratio=0.12)
            name = f"ContextPrototype_{index:06d}"
            prototype = bpy.data.objects.new(name, reduced)
            export.collection.objects.link(prototype)
            for row_number, (cell, matrix, *_) in enumerate(distant):
                if matrix.to_3x3().determinant() > 0:
                    overview[cell].append((name, matrix))
                else:
                    mirrored = f"ContextMesh_{index:06d}_{row_number:03d}"
                    item = bpy.data.objects.new(mirrored, reduced)
                    export.collection.objects.link(item)
                    item.matrix_world = matrix
                    registered[mirrored] = "context/" + cell
            # Only referenced USD prototypes are included in the published parts.
        totals["meshes"] += 1
        if index % 100 == 0:
            print(f"Preparing {index + 1} of {len(palettes)} source meshes", flush=True)

    stage_file = output / "campus.usdc"
    bpy.context.window.scene = export
    print("Campus geometry", dict(totals), "cells", len(set(registered.values()) | placements.keys()), flush=True)
    result = bpy.ops.wm.usd_export(
        filepath=str(stage_file), export_materials=True, generate_materialx_network=True,
        generate_preview_surface=True, export_textures=True, relative_paths=True,
        export_lights=False, export_cameras=False, export_animation=False,
        triangulate_meshes=True, use_instancing=False, export_subdivision="IGNORE",
        convert_world_material=False,
    )
    if result != {"FINISHED"}:
        raise RuntimeError(f"Campus export failed: {result}")
    stage = Usd.Stage.Open(str(stage_file))
    if not stage or not stage.GetDefaultPrim():
        raise RuntimeError("USD stage has no default prim")
    instance_groups = sorted(placements.items()) + [("context/" + key, value) for key, value in sorted(overview.items())]
    for i, (cell, records) in enumerate(instance_groups):
        name = f"CampusInstances_{i:04d}"
        instancer = UsdGeom.PointInstancer.Define(stage, "/root/" + name)
        prototypes = sorted({key for key, _ in records})
        indexes = {name: index for index, name in enumerate(prototypes)}
        targets = [Sdf.Path("/root/" + key) for key in prototypes]
        if not all(stage.GetPrimAtPath(path) for path in targets):
            raise RuntimeError("Campus prototype missing from root")
        instancer.CreatePrototypesRel().SetTargets(targets)
        positions, orientations, scales, indices = [], [], [], []
        for prototype, matrix in records:
            pos, rot, scale = matrix.decompose()
            indices.append(indexes[prototype])
            positions.append(Gf.Vec3f(*pos))
            orientations.append(Gf.Quath(rot.w, Gf.Vec3h(rot.x, rot.y, rot.z)))
            scales.append(Gf.Vec3f(*scale))
        instancer.CreateProtoIndicesAttr(Vt.IntArray(indices))
        instancer.CreatePositionsAttr(Vt.Vec3fArray(positions))
        instancer.CreateOrientationsAttr(Vt.QuathArray(orientations))
        instancer.CreateScalesAttr(Vt.Vec3fArray(scales))
        registered[name] = cell
    stage.GetRootLayer().Save()
    library.dump(output / "spatial-layout.json", {"registered": registered, "meters": CELL_SIZE})
    metadata["objects"] = dict(totals)
    metadata["sourceImages"] = {"exported": len(graph_assets.images), "missing": sorted(graph_assets.missing)}
    bpy.context.window.scene = source


def main():
    output = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    output.mkdir(parents=True, exist_ok=True)
    source = bpy.context.scene
    source.frame_set(1)
    cameras = optional_cameras(source)
    metadata = {
        "blender": bpy.app.version_string, "frame": 1, "size": [library.WIDTH, library.HEIGHT],
        "view": {
            "transform": source.view_settings.view_transform, "look": source.view_settings.look,
            "exposure": source.view_settings.exposure, "world": source.world.name,
        },
        "lights": [], "materials": {}, "scope": "campus", "bounds": list(PLAY_BOUNDS),
        "cameras": {key: library.camera_data(camera, source) for key, camera in cameras.items()},
    }
    stage_objects(source, output, metadata)
    library.render_environment(source, output)
    flags = sys.argv[sys.argv.index("--") + 1:]
    review = "--review" in flags
    if review:
        previous = Path(flags[flags.index("--reuse-review") + 1]) if "--reuse-review" in flags else None
        previous_scene = json.loads((previous / "scene.json").read_text(encoding="utf-8")) if previous else {}
        library.set_render(source, 9)
        source.render.resolution_x, source.render.resolution_y = library.WIDTH, library.HEIGHT
        source.render.image_settings.file_format = "PNG"
        source.render.use_motion_blur = False
        review_keys = ["main-hall", "north-axis", "south-gate", "campus-overview"]
        for key in review_keys:
            name = f"blender-{key}.png"
            if previous and previous_scene.get("cameras", {}).get(key) == metadata["cameras"][key] and (previous / name).is_file():
                shutil.copyfile(previous / name, output / name)
                continue
            source.camera = cameras[key]
            source.camera.data.dof.use_dof = False
            source.render.filepath = str(output / name)
            bpy.ops.render.render(write_still=True)
        metadata["review"] = True
        metadata["reviewCameras"] = review_keys
    library.dump(output / "scene.json", metadata)


if __name__ == "__main__":
    main()
