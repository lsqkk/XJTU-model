"""Build the modular X5 working copy from the standalone X5 file.

Run with Blender 4.5.3 from the repository root. The output directory must be new.
"""
from collections import defaultdict
from pathlib import Path
import sys

import bpy
from mathutils import Vector


MODULES = {
    "city-exterior": "Exterior",
    "xingqing-palace": "Park survey",
    "campus-south": "Film · South",
    "perimeter-vegetation": "外围植被",
}
BUILDING_COLLECTION_PREFIXES = {
    "qian-xuesen-library": (
        "馆前园林", "41 门楣题字", "PR · 屋面排水和机组",
        "X3 · 南馆 ·", "X4 · 北馆 ·", "X5 · 北馆 ·",
    ),
    "main-buildings": (
        "主楼群", "文治路天桥", "主E环廊", "H2 · 主楼 ·",
        "X3 · 主楼 E ·", "X4 · 主楼 E ·", "X5 · 文治路 · 平台",
    ),
    "campus-canteens": (
        "X5 · 康桥苑 ·", "X5 · 航拍复校 · 康桥苑", "X5 · 独立字 · 康桥苑",
    ),
    "teaching-buildings": (
        "X5 · 逸夫科学馆 ·", "X5 · 逸夫工程馆 ·", "X5 · 教一楼与网信中心",
        "X5 · 中一楼 ·",
    ),
}
BUILDING_OBJECT_PREFIXES = {
    "qian-xuesen-library": (
        "01 钱学森图书馆", "02 退台书库", "03 室外疏散楼梯", "04 东西阅览翼",
        "05 后勤屋面与冷却机组", "06 塔冠", "07 门厅", "08 环形天桥", "09 北馆",
        "28 南广场挡墙与南北馆高差", "北馆", "南馆", "钱学森图书馆",
    ),
    "main-buildings": (
        "主楼", "主E", "主 E", "主A", "主B", "主C", "主D",
        "文治路01", "文治路02", "文治路03", "文治路04", "文治路05",
        "文治路06", "文治路天桥",
    ),
    "campus-canteens": ("康桥苑", "康桥 ·", "梧桐苑", "西十一舍 · 南窗"),
    "teaching-buildings": (
        "教一楼", "教一北台", "信息与网络中心", "逸夫工程馆", "逸夫科学馆",
        "东一楼", "东二楼", "东一 ·", "东二 ·", "中一楼", "中心一楼", "数学楼",
        "理学院 数学与统计学院", "天线分瓣", "教三楼",
    ),
}
PIECEMEAL_COLLECTIONS = {
    "Campus base geometry", "December · 地面复核", "Survey · 四处复测", "Film · South",
    "X5 · 楼顶 · 排水、补漏和检修痕迹", "X5 · 街道、入口与门厅",
    "X5 · 入口 · 使用痕迹与灯具",
}
PREVIEW_CAMERAS = {
    "qian-xuesen-library": "X5 · Inside",
    "main-buildings": "X5 · Stairs",
    "campus-canteens": "X5 · WestFood",
    "teaching-buildings": "X5 · YifuAir",
}
BASE_COLLECTION = "Campus base geometry"
CORE = "campus-core"
LAYER_FLAGS = ("exclude", "hide_viewport", "holdout", "indirect_only")


def object_area(obj):
    name = obj.name.removeprefix("17 校园建筑 / ")
    stage, separator, rest = name.partition(" · ")
    if separator and stage in {"Dec", "Survey", "Film", "X5", "X4", "X3", "H2", "PR"}:
        name = rest
    for key, prefixes in BUILDING_OBJECT_PREFIXES.items():
        if name.startswith(prefixes):
            return key
    return None


def building_zones(scene, candidates):
    zones = {key: [] for key in BUILDING_COLLECTION_PREFIXES}
    root = scene.collection
    layer = scene.view_layers[0].layer_collection
    for collection in candidates:
        for key, prefixes in BUILDING_COLLECTION_PREFIXES.items():
            if collection.name.startswith(prefixes):
                zones[key].append(collection)
                break

    for collection in list(root.children):
        if collection.name not in PIECEMEAL_COLLECTIONS:
            continue
        flags = tuple(getattr(layer.children[collection.name], flag) for flag in LAYER_FLAGS)
        fragments = {}
        for obj in list(collection.objects):
            if obj.type == "CAMERA":
                continue
            key = object_area(obj)
            if not key:
                continue
            if key not in fragments:
                fragment = bpy.data.collections.new(f"{collection.name} [{key}]")
                fragment["source_collection"] = collection.name
                fragment.hide_render = collection.hide_render
                fragment.hide_viewport = collection.hide_viewport
                root.children.link(fragment)
                for flag, value in zip(LAYER_FLAGS, flags):
                    setattr(layer.children[fragment.name], flag, value)
                zones[key].append(fragment)
                fragments[key] = fragment
            fragments[key].objects.link(obj)
            collection.objects.unlink(obj)
    return zones


def export_module(source, collections, path):
    # The scene makes the file directly editable. The assembly only links collection.
    edit_scene = bpy.data.scenes.new(path.stem)
    for collection in collections:
        edit_scene.collection.children.link(collection)
        original_layer = source.view_layers[0].layer_collection.children[collection.name]
        editor_layer = edit_scene.view_layers[0].layer_collection.children[collection.name]
        for attr in LAYER_FLAGS:
            setattr(editor_layer, attr, getattr(original_layer, attr))
    edit_scene.world = source.world
    edit_scene.unit_settings.system = source.unit_settings.system
    edit_scene.unit_settings.scale_length = source.unit_settings.scale_length
    edit_scene.render.engine = source.render.engine
    edit_scene.render.resolution_x = 960
    edit_scene.render.resolution_y = 600
    edit_scene.cycles.samples = 12
    for light in source.collection.objects:
        if light.type == "LIGHT":
            edit_scene.collection.objects.link(light)
    objects = {obj for collection in collections for obj in collection.all_objects}
    cameras = sorted((obj for obj in objects if obj.type == "CAMERA"), key=lambda obj: obj.name)
    preview = bpy.data.objects.get(PREVIEW_CAMERAS.get(path.stem, ""))
    if path.stem == CORE:
        preview = source.camera
    if preview:
        edit_scene.collection.objects.link(preview)
        edit_scene.camera = preview
    elif cameras:
        edit_scene.camera = cameras[0]
    else:
        # A local overhead camera for files containing only model geometry.
        bounds = [
            obj.matrix_world @ Vector(corner)
            for obj in objects
            if obj.type == "MESH" and not obj.hide_render
            for corner in obj.bound_box
        ]
        minimum = Vector(tuple(min(point[axis] for point in bounds) for axis in range(3)))
        maximum = Vector(tuple(max(point[axis] for point in bounds) for axis in range(3)))
        center = (minimum + maximum) / 2
        camera_data = bpy.data.cameras.new("Module overview")
        camera = bpy.data.objects.new(camera_data.name, camera_data)
        edit_scene.collection.objects.link(camera)
        edit_scene.camera = camera
        camera.location = center + Vector((0, 0, max(maximum.x - minimum.x, maximum.y - minimum.y, 10)))
        camera_data.type = "ORTHO"
        camera_data.ortho_scale = max(maximum.x - minimum.x, (maximum.y - minimum.y) * 1.6) * 1.08
        camera_data.clip_end = max(5000, camera.location.z * 2)

    bpy.data.libraries.write(str(path), {edit_scene}, path_remap="RELATIVE_ALL", compress=True)
    bpy.data.scenes.remove(edit_scene)


def check_ownership(scene, collections, users, dependencies):
    owned = set(collections)
    for collection in collections:
        owned.update(collection.children_recursive)
        owned.update(collection.all_objects)
    for item in owned:
        for holder in users.get(item, set()) - owned - {scene}:
            raise RuntimeError(f"{item.name} is referenced outside its module by {holder.name}.")

    # Include indirect dependencies such as Boolean operands and Geometry Nodes inputs.
    pending = list(collections)
    visited = set()
    while pending:
        item = pending.pop()
        if item in visited:
            continue
        visited.add(item)
        if isinstance(item, (bpy.types.Object, bpy.types.Collection, bpy.types.Scene)) and item not in owned:
            raise RuntimeError(f"Module depends on external scene data {item.name}.")
        pending.extend(dependencies.get(item, set()) - visited)
    return {item for item in owned if isinstance(item, bpy.types.Object)}


def finish_editors(modules):
    # A library-write file can be linked immediately. Save normal project files
    # with workspaces as well so double-clicking them opens a usable camera view.
    for path in sorted(modules.glob("*.blend")):
        bpy.ops.wm.open_mainfile(filepath=str(path))
        bpy.context.preferences.filepaths.save_version = 0
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type == "VIEW_3D" and area.spaces.active.region_3d:
                    area.spaces.active.region_3d.view_perspective = "CAMERA"
        staged = path.with_suffix(".editor.blend")
        bpy.ops.wm.save_as_mainfile(filepath=str(staged), compress=True)
        staged.replace(path)
        print(f"EDITOR {path.name} {path.stat().st_size}", flush=True)


def main():
    output, = (Path(arg).resolve() for arg in sys.argv[sys.argv.index("--") + 1:])
    if output.exists():
        raise FileExistsError(output)
    scene = bpy.context.scene
    if len(bpy.data.scenes) != 1 or bpy.data.libraries:
        raise RuntimeError("Expected the standalone campus source.")
    if len(scene.view_layers) != 1:
        raise RuntimeError("Review custom view layers before splitting.")
    layer = scene.view_layers[0]
    viewport_hidden = {obj.name for obj in layer.objects if obj.hide_get(view_layer=layer)}
    active_name = layer.objects.active.name if layer.objects.active else None
    root_geometry = bpy.data.collections.new(BASE_COLLECTION)
    scene.collection.children.link(root_geometry)
    for obj in list(scene.collection.objects):
        if obj.type not in {"CAMERA", "LIGHT"}:
            root_geometry.objects.link(obj)
            scene.collection.objects.unlink(obj)
    zones = {key: [scene.collection.children[value]] for key, value in MODULES.items()}
    external = {collection for group in zones.values() for collection in group}
    buildings = building_zones(scene, [c for c in scene.collection.children if c not in external])
    zones.update(buildings)
    external = {collection for group in zones.values() for collection in group}
    core = [
        collection for collection in scene.collection.children
        if collection not in external and any(obj.type != "CAMERA" for obj in collection.all_objects)
        and not collection.name.startswith("H2 · COLMAP")
    ]
    zones[CORE] = core
    users = bpy.data.user_map()
    dependencies = defaultdict(set)
    for dependency, holders in users.items():
        for holder in holders:
            dependencies[holder].add(dependency)
    old_objects = set()
    for group in zones.values():
        objects = check_ownership(scene, group, users, dependencies)
        if scene.camera in objects or any(marker.camera in objects for marker in scene.timeline_markers):
            raise RuntimeError("Keep animation cameras in the assembly.")
        old_objects.update(objects)

    modules = output / "zones"
    modules.mkdir(parents=True)
    bpy.context.preferences.filepaths.save_version = 0
    for key, group in zones.items():
        print(f"OWNERSHIP {key} {sum(len(c.all_objects) for c in group)}", flush=True)
        path = modules / f"{key}.blend"
        export_module(scene, group, path)
        print(f"MODULE {path.name} {path.stat().st_size}", flush=True)

    originals = {collection for group in zones.values() for collection in group}
    previous_order = list(scene.collection.children)
    layer = scene.view_layers[0]
    flags = {
        child.collection: tuple(getattr(child, attr) for attr in LAYER_FLAGS)
        for child in layer.layer_collection.children
    }
    selected = {obj for obj in bpy.context.selected_objects if obj not in old_objects}
    replacements = {}
    for key, group in zones.items():
        with bpy.data.libraries.load(str(modules / f"{key}.blend"), link=True) as (_, linked):
            linked.collections = [collection.name for collection in group]
        for collection, replacement in zip(group, linked.collections):
            if replacement is None:
                raise RuntimeError(f"Could not link {collection.name}.")
            replacements[collection] = replacement

    for collection in previous_order:
        scene.collection.children.unlink(collection)
    for collection in previous_order:
        replacement = replacements.get(collection, collection)
        scene.collection.children.link(replacement)
        child = next(item for item in layer.layer_collection.children if item.collection == replacement)
        for attr, value in zip(LAYER_FLAGS, flags[collection]):
            setattr(child, attr, value)
    bpy.data.batch_remove(ids=old_objects | originals)
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
    for name in viewport_hidden:
        obj = layer.objects.get(name)
        if obj:
            obj.hide_set(True, view_layer=layer)
    if active_name and active_name in layer.objects:
        layer.objects.active = layer.objects[active_name]
    for obj in selected:
        if obj.name in layer.objects:
            obj.select_set(True, view_layer=layer)

    path = output / "campus-assembly.blend"
    # Library paths are relative to the new assembly, not to the source file.
    bpy.ops.wm.save_as_mainfile(filepath=str(path), relative_remap=True, compress=True)
    for library in bpy.data.libraries:
        library.filepath = "//zones/" + Path(library.filepath).name
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    print(f"ASSEMBLY {path.name} {path.stat().st_size}", flush=True)
    finish_editors(modules)


if __name__ == "__main__":
    main()
