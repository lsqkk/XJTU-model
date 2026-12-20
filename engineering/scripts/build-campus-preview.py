"""Build a standalone Workbench layout from the current campus assembly."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

import bpy
from mathutils import Vector
import numpy as np


PREVIEW_KEY = "campus_layout_preview"
# Framing box in project metres, spanning the campus gates and access roads.
# The terrain mesh extends several kilometres beyond the campus.
CAMPUS_BOUNDS = ((-425, -628, -6), (430, 455, 80))
PALETTE = {
    "building": (0.70, 0.62, 0.49, 1),
    "roof": (0.52, 0.32, 0.24, 1),
    "glass": (0.25, 0.46, 0.51, 1),
    "asphalt": (0.27, 0.31, 0.32, 1),
    "paving": (0.65, 0.62, 0.55, 1),
    "track": (0.55, 0.28, 0.23, 1),
    "water": (0.20, 0.46, 0.61, 1),
    "grass": (0.45, 0.58, 0.34, 1),
    "tree": (0.26, 0.46, 0.31, 1),
    "vehicle": (0.57, 0.61, 0.63, 1),
}

SURFACES = (
    ("water", r"湖水|湖面|水面|水体|池水|\bwater\b|\blake\b"),
    ("glass", r"玻璃|幕墙玻|glazing|glass"),
    ("roof", r"屋面|屋顶|瓦片|瓦垄|青瓦|屋脊|roof|shingle"),
    ("asphalt", r"沥青|车道|\broad\b|\blane\b|asphalt"),
    ("grass", r"草皮|草坪|草地|绿地|草方|turf|grass|lawn|meadow"),
    ("track", r"跑道|塑胶道|running track"),
    ("paving", r"地砖|地坪|铺地|铺装|路面|地面|人行道|\bpave\b|paving|walkway|sidewalk|floor"),
)
TREE = re.compile(r"乔木|树冠|悬铃木|雪松|梧桐|灌木|绿篱|植被|叶丛母体|planting|cedar|poplar|chestnut|beech|alder|willow|shrub|\btree\d+|\bplane[02]\b", re.I)
PEOPLE = re.compile(r"师生|路人|行人|游人|pedestrian|student-with|woman-in|man-in|young-woman|young-man", re.I)
VEHICLE = re.compile(r"\bC4 |\bS4 ·|驻车|\bcar\b|\bvehicle\b|车流|汽车", re.I)
BIKE = re.compile(r"\bB4 ·|共享单车|通勤车", re.I)
LANDMARK_SURFACES = re.compile(r"田径场|足球场|跑道|兴庆湖|Campus pitch|running track", re.I)
RING = np.array([(np.cos(angle), np.sin(angle), 0)
                 for angle in np.arange(6) * np.pi / 3], dtype=np.float32)
CANOPY_VERTICES = np.vstack((RING, [(0, 0, 1), (0, 0, -1)])).astype(np.float32)
CANOPY_FACES = np.array([(i, (i + 1) % 6, 6) for i in range(6)]
                        + [((i + 1) % 6, i, 7) for i in range(6)], dtype=np.int32)
BOX_FACES = np.array(((0, 1, 2), (0, 2, 3), (4, 7, 6), (4, 6, 5),
                      (0, 4, 5), (0, 5, 1), (3, 2, 6), (3, 6, 7),
                      (0, 3, 7), (0, 7, 4), (1, 5, 6), (1, 6, 2)), dtype=np.int32)


def world_vertices(vertices, matrix):
    transform = np.asarray(matrix, dtype=np.float32)
    return vertices @ transform[:3, :3].T + transform[:3, 3]


def mesh_arrays(mesh):
    xyz = np.empty((len(mesh.vertices), 3), dtype=np.float32)
    mesh.vertices.foreach_get("co", xyz.ravel())
    mesh.calc_loop_triangles()
    triangles = np.empty((len(mesh.loop_triangles), 3), dtype=np.int32)
    material = np.empty(len(triangles), dtype=np.int32)
    mesh.loop_triangles.foreach_get("vertices", triangles.ravel())
    mesh.loop_triangles.foreach_get("material_index", material)
    return xyz, triangles, material


def cluster(xyz, triangles, materials, size, cap):
    original = xyz, triangles, materials
    while True:
        xyz, triangles, materials = cluster_once(*original, size)
        if len(triangles) <= cap or size >= 2.5:
            return xyz, triangles, materials
        size *= 2


def cluster_once(xyz, triangles, materials, size):
    grid = np.floor((xyz - xyz.min(axis=0)) / size).astype(np.int32)
    _, indices, mapped = np.unique(grid, axis=0, return_index=True, return_inverse=True)
    faces = mapped[triangles]
    distinct = ((faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2])
                & (faces[:, 2] != faces[:, 0]))
    faces = faces[distinct]
    face_materials = materials[distinct]
    _, keep = np.unique(np.column_stack((np.sort(faces, axis=1), face_materials)), axis=0,
                        return_index=True)
    if len(keep) < 4:
        return xyz, triangles, materials
    return xyz[indices], faces[keep], face_materials[keep]


def surface(name, fallback):
    for category, pattern in SURFACES:
        if re.search(pattern, name, re.I):
            return category
    return fallback


def preview_scene(source):
    preview = bpy.data.scenes.new("Campus layout")
    preview[PREVIEW_KEY] = True
    preview["source_frame"] = source.frame_current
    preview["source_file"] = Path(bpy.data.filepath).name
    preview.unit_settings.system = source.unit_settings.system
    preview.unit_settings.scale_length = source.unit_settings.scale_length
    preview.render.engine = "BLENDER_WORKBENCH"
    preview.render.resolution_x, preview.render.resolution_y = 1440, 1000
    preview.render.image_settings.file_format = "PNG"
    preview.render.image_settings.color_mode = "RGB"
    preview.render.use_compositing = preview.render.use_sequencer = False
    preview.display.render_aa = "FXAA"
    preview.view_settings.view_transform = "Standard"
    style(preview.display.shading)
    preview.world = bpy.data.worlds.new("Layout background")
    preview.world.color = (0.12, 0.14, 0.16)
    return preview


def style(shading):
    shading.light = "STUDIO"
    shading.color_type = "MATERIAL"
    shading.show_shadows = False
    shading.show_cavity = True
    shading.cavity_type = "SCREEN"
    shading.show_specular_highlight = False


def camera(collection, name, target, offset, width):
    data = bpy.data.cameras.new(name)
    data.type = "ORTHO"
    data.ortho_scale = width
    data.clip_end = 18000
    obj = bpy.data.objects.new(name, data)
    obj.location = Vector(target) + Vector(offset)
    obj["layout_target"] = list(map(float, target))
    if offset[0] == 0 and offset[1] == 0:
        # A straight-down camera with zero roll has +Y (north) at the top.
        obj.rotation_euler = (0, 0, 0)
    else:
        obj.rotation_euler = (-Vector(offset)).to_track_quat("-Z", "Y").to_euler()
    collection.objects.link(obj)
    return obj


def add_cameras(source, preview, park):
    views = bpy.data.collections.new("Cameras")
    preview.collection.children.link(views)
    low, high = np.asarray(CAMPUS_BOUNDS, dtype=np.float32)
    ratio = preview.render.resolution_x / preview.render.resolution_y

    def fit(name, lo, hi, offset):
        center = (lo + hi) / 2
        rotation = (-Vector(offset)).to_track_quat("-Z", "Y").inverted()
        corners = [rotation @ (Vector((x, y, z)) - Vector(center))
                   for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
        width = 2.08 * max(max(abs(point.x), ratio * abs(point.y)) for point in corners)
        return camera(views, name, center, offset, width)

    fit("Campus Plan", low, high, (0, 0, 1800))
    preview.camera = fit("Campus Overview", low, high, (145, -890, 1750))
    if park:
        region = np.vstack([low, high, *park])
        fit("Campus and Park", region.min(axis=0), region.max(axis=0), (0, 0, 2500))

    for original in source.objects:
        if original.type != "CAMERA" or not original.name.startswith("X5 · "):
            continue
        data = bpy.data.cameras.new("View · " + original.name[5:])
        for prop in ("type", "lens", "sensor_width", "sensor_height", "sensor_fit",
                     "shift_x", "shift_y", "ortho_scale", "clip_start", "clip_end"):
            setattr(data, prop, getattr(original.data, prop))
        reference = bpy.data.objects.new("View · " + original.name[5:], data)
        reference.matrix_world = original.matrix_world.copy()
        views.objects.link(reference)


def geometry(source, preview):
    groups = defaultdict(list)
    buffer = {}
    counts = Counter()
    park = []
    palette = list(PALETTE)
    colors = []
    for label, color in PALETTE.items():
        material = bpy.data.materials.new("Layout · " + label)
        material.diffuse_color = color
        colors.append(material)

    included = set()
    pending = [bpy.context.view_layer.layer_collection]
    while pending:
        layer = pending.pop()
        if not layer.exclude and not layer.collection.hide_render:
            included.update(layer.collection.objects)
            pending.extend(layer.children)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for instance in depsgraph.object_instances:
        obj = instance.object
        original = obj.original
        owner = instance.parent.original if instance.is_instance and instance.parent else original
        if (obj.type != "MESH" or owner not in included or original.hide_render
                or not len(obj.data.polygons)):
            continue
        name = original.name
        description = original.data.name + " " + name
        box = world_vertices(np.asarray(obj.bound_box, dtype=np.float32), instance.matrix_world)
        span = np.ptp(box, axis=0)
        if (name == "City · Bays" or PEOPLE.search(description) or BIKE.search(description)
                or span.max() < 0.65 or (span.max() < 1.8 and len(obj.data.polygons) > 30)):
            counts["omitted detail"] += 1
            continue
        if ("兴庆湖" in name or re.search(r"^Park · (Lake\b|Water\b)", name, re.I)):
            park.append(box)

        zone = Path(bpy.path.abspath(original.library.filepath)).stem if original.library else "campus-core"
        if span.max() < 75.0 and TREE.search(description):
            low = box.min(axis=0)
            high = box.max(axis=0)
            low[2] += (high[2] - low[2]) * 0.16
            xyz = CANOPY_VERTICES * ((high - low) * 0.5) + (high + low) * 0.5
            triangles = CANOPY_FACES
            faces = np.full(len(triangles), palette.index("tree"), dtype=np.int32)
            zone = "vegetation"
            counts["canopy proxies"] += 1
        elif span.max() < 16 and VEHICLE.search(description):
            xyz, triangles = box, BOX_FACES
            faces = np.full(len(triangles), palette.index("vehicle"), dtype=np.int32)
            zone = "vehicles"
            counts["vehicle proxies"] += 1
        else:
            mesh = obj.data
            key = mesh.as_pointer()
            data = buffer.get(key)
            if data is None:
                data = mesh_arrays(mesh)
                xyz, triangles, faces = data
                if len(triangles) > 480 and not LANDMARK_SURFACES.search(name):
                    site = surface(name, "building") in {"asphalt", "paving", "water", "grass"}
                    cell = 0.38 if site else 0.66
                    if zone == "city-exterior":
                        cell = max(cell, 0.90)
                    if "校园地面" in name:
                        cell = 0.24
                    data = cluster(xyz, triangles, faces, cell, 11000 if site else 1700)
                buffer[key] = data
            xyz, triangles, faces = data
            xyz = world_vertices(xyz, instance.matrix_world)
            if instance.matrix_world.to_3x3().determinant() < 0:
                triangles = triangles[:, ::-1]
            fallback = surface(name, "building")
            slots = [palette.index(surface(slot.material.name, fallback) if slot.material else fallback)
                     for slot in obj.material_slots]
            slots = np.asarray(slots or [palette.index(fallback)], dtype=np.int32)
            faces = slots[np.clip(faces, 0, len(slots) - 1)]
            counts["source surfaces"] += 1
        groups[zone].append((xyz, triangles, faces))

    if not groups:
        raise RuntimeError("The source scene has no visible layout geometry.")
    for zone, chunks in sorted(groups.items()):
        offset = 0
        xyz, triangles, indices = [], [], []
        for vertices, surfaces, materials in chunks:
            xyz.append(vertices)
            triangles.append(surfaces + offset)
            indices.append(materials)
            offset += len(vertices)
        xyz = np.concatenate(xyz)
        triangles = np.concatenate(triangles)
        indices = np.ascontiguousarray(np.concatenate(indices), dtype=np.int32)
        mesh = bpy.data.meshes.new(zone + " layout")
        mesh.from_pydata(xyz.tolist(), [], triangles.tolist())
        for material in colors:
            mesh.materials.append(material)
        if len(mesh.polygons) != len(indices):
            raise RuntimeError(f"{zone}: expected {len(indices)} faces, found {len(mesh.polygons)}.")
        assigned = mesh.attributes.get("material_index")
        if not assigned:
            assigned = mesh.attributes.new("material_index", "INT", "FACE")
        assigned.data.foreach_set("value", indices)
        mesh.update()
        obj = bpy.data.objects.new(zone, mesh)
        preview.collection.objects.link(obj)
        counts["layout triangles"] += len(triangles)
    add_cameras(source, preview, park)
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--replace", action="store_true", help="Refresh an existing generated preview.")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    output = args.output.resolve()
    if output.suffix.lower() != ".blend" or output == Path(bpy.data.filepath).resolve():
        raise ValueError("Choose a separate .blend output for the campus layout.")
    if output.exists():
        if not args.replace:
            raise FileExistsError(output)
        original = bpy.data.filepath
        bpy.ops.wm.open_mainfile(filepath=str(output))
        if not bpy.context.scene.get(PREVIEW_KEY):
            raise ValueError("The existing output is not a generated preview.")
        bpy.ops.wm.open_mainfile(filepath=original)
    source = bpy.context.scene
    if any(lib.is_missing for lib in bpy.data.libraries):
        raise RuntimeError("Open the complete assembly with its libraries before generating the layout.")
    start = perf_counter()
    preview = preview_scene(source)
    counts = geometry(source, preview)
    with TemporaryDirectory(prefix="campus-layout-", dir=output.parent) as folder:
        intermediate = Path(folder) / "layout-library.blend"
        bpy.data.libraries.write(str(intermediate), {preview}, compress=True)
        bpy.ops.wm.open_mainfile(filepath=str(intermediate))
        scene = bpy.context.scene
        if not scene.get(PREVIEW_KEY) or not scene.camera or bpy.data.libraries or bpy.data.images:
            raise RuntimeError("Generated layout has unexpected dependencies or lacks a camera.")
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type == "VIEW_3D":
                    space = area.spaces.active
                    region = space.region_3d
                    if region is None:
                        continue
                    region.view_location = scene.camera["layout_target"]
                    region.view_rotation = scene.camera.rotation_euler.to_quaternion()
                    region.view_distance = 0.8 * scene.camera.data.ortho_scale
                    region.view_camera_zoom = 0
                    region.view_camera_offset = (0, 0)
                    region.view_perspective = "CAMERA"
                    space.clip_end = 18000
                    space.overlay.show_overlays = False
                    space.shading.type = "SOLID"
                    style(space.shading)
        bpy.context.preferences.filepaths.save_version = 0
        staged = Path(folder) / "campus-preview.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(staged), compress=True)
        staged.replace(output)
    print(f"LAYOUT {dict(counts)} bytes={output.stat().st_size} build_s={perf_counter() - start:.2f}")


if __name__ == "__main__":
    main()
