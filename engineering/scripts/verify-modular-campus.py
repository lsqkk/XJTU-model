"""Compare an X5 modular assembly or portable snapshot with its standalone source."""
from array import array
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

import bpy
import numpy as np


def digest_mesh(mesh):
    signature = sha256()
    for elements, attr, typecode, width in (
        (mesh.vertices, "co", "f", 3),
        (mesh.loops, "vertex_index", "i", 1),
        (mesh.polygons, "loop_total", "i", 1),
        (mesh.polygons, "material_index", "i", 1),
    ):
        values = array(typecode, [0]) * (len(elements) * width)
        elements.foreach_get(attr, values)
        signature.update(values)
    return signature.hexdigest()


def matrix(obj):
    return [round(value, 6) for row in obj.matrix_world for value in row]


def snapshot(path):
    start = perf_counter()
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False)
    elapsed = perf_counter() - start
    if any(lib.is_missing for lib in bpy.data.libraries):
        raise RuntimeError(f"Missing libraries in {path}.")
    images = [im for im in bpy.data.images if im.source == "FILE" and im.users]
    if any(not im.packed_file for im in images):
        raise RuntimeError(f"Unpacked images in {path}.")
    scene = bpy.context.scene
    layer = bpy.context.view_layer
    layer_objects = set(layer.objects)
    mesh_signatures = {}
    object_signatures = {}
    # Build this map once. Object.users_collection scans all collections on each call.
    collections_by_object = {}
    for collection in scene.collection.children_recursive:
        name = collection.get("source_collection", collection.name)
        if name == "Campus base geometry":
            continue
        for obj in collection.objects:
            collections_by_object.setdefault(obj, []).append(name)
    # Blender scopes object names to each linked library. Packing changes
    # relative paths, so qualify collisions by the zone filename.
    counts = Counter(obj.name for obj in scene.objects)
    for obj in scene.objects:
        key = obj.name
        if counts[key] > 1:
            library = Path(bpy.path.abspath(obj.library.filepath, library=obj.library.parent)).name if obj.library else "<local>"
            key = f"{library}::{obj.name}"
        if key in object_signatures:
            raise RuntimeError(f"Duplicate scene object {key}.")
        mesh = obj.data if obj.type == "MESH" else None
        if mesh and mesh not in mesh_signatures:
            mesh_signatures[mesh] = digest_mesh(mesh)
        object_signatures[key] = (
            obj.type, matrix(obj), obj.hide_render, obj.hide_viewport,
            obj in layer_objects and obj.hide_get(view_layer=layer),
            [slot.material.name if slot.material else None for slot in obj.material_slots],
            sorted(collections_by_object.get(obj, [])),
            mesh_signatures[mesh] if mesh else None,
        )

    camera = scene.camera
    layer_flags = {}
    for child in layer.layer_collection.children:
        name = child.collection.get("source_collection", child.name)
        if name == "Campus base geometry":
            continue
        flags = [child.exclude, child.hide_viewport, child.holdout, child.indirect_only,
                 child.collection.hide_viewport, child.collection.hide_render]
        if name in layer_flags and layer_flags[name] != flags:
            raise RuntimeError(f"Collection fragments have conflicting visibility: {name}.")
        layer_flags[name] = flags
    signature = {
        "timeline": [scene.frame_start, scene.frame_end, scene.frame_current, scene.render.fps, scene.render.fps_base],
        "markers": [(m.name, m.frame, m.camera.name if m.camera else None) for m in scene.timeline_markers],
        "render": [scene.render.engine, scene.render.resolution_x, scene.render.resolution_y,
                   scene.render.resolution_percentage, scene.use_nodes, scene.world.name],
        "camera": camera.name,
        "cameras": {
            obj.name: [obj.data.type, obj.data.lens, obj.data.sensor_width, obj.data.shift_x,
                       obj.data.shift_y, obj.data.clip_start, obj.data.clip_end]
            for obj in scene.objects if obj.type == "CAMERA"
        },
        "layers": layer_flags,
        "images": sorted({
            (im.name, tuple(sorted(sha256(p.packed_file.data).hexdigest() for p in im.packed_files)))
            for im in images
        }),
        "objects": object_signatures,
    }
    # Evaluate the original active camera and marker cuts at the boundaries and midpoint.
    frames = {scene.frame_start, (scene.frame_start + scene.frame_end)//2, scene.frame_end}
    frames.update(m.frame for m in scene.timeline_markers if m.camera and scene.frame_start <= m.frame <= scene.frame_end)
    timeline = {}
    for frame in sorted(frames):
        scene.frame_set(frame)
        active = scene.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
        timeline[frame] = [active.name, matrix(active), active.data.lens]
    signature["evaluated_cameras"] = timeline
    stats = {
        "bytes": path.stat().st_size,
        "background_open_s": round(elapsed, 2),
        "scene_objects": len(object_signatures),
        "cameras": len(signature["cameras"]),
        "x5_cameras": sum(name.startswith("X5 · ") for name in signature["cameras"]),
        "packed_file_image_blocks": len(images),
        "libraries": sorted(lib.filepath for lib in bpy.data.libraries),
    }
    print(f"SNAPSHOT {path.name} {stats}", flush=True)
    return signature, stats


def render(temp, prefix):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 2
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.use_denoising = False
    scene.render.use_persistent_data = True
    scene.render.resolution_x = 320
    scene.render.resolution_y = 200
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.use_border = False
    scene.render.use_sequencer = False
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 8
    outputs = {}
    for label, frame, camera in (
        ("animation-001", 1, None),
        ("animation-002", 2, None),
        ("library", 1, "X5 · Inside"),
        ("main-buildings", 1, "X5 · Stairs"),
        ("palace", 1, "palace"),
    ):
        scene.frame_set(frame)
        if camera == "palace":
            survey = bpy.data.collections.get("Park survey")
            scene.camera = min((o for o in survey.objects if o.type == "CAMERA"), key=lambda o: o.name)
        elif camera:
            scene.camera = scene.objects[camera]
        output = temp / f"{prefix}-{label}.png"
        scene.render.filepath = str(output)
        print(f"RENDER {prefix} {label} {scene.camera.name}", flush=True)
        bpy.ops.render.render(write_still=True)
        outputs[label] = output
    return outputs


def pixels(path):
    image = bpy.data.images.load(str(path), check_existing=False)
    result = np.empty(len(image.pixels), dtype=np.float32)
    image.pixels.foreach_get(result)
    bpy.data.images.remove(image)
    return result.reshape(-1, 4)[:, :3]


def compare(original, candidate, output, with_renders):
    before, first = snapshot(original)
    after, second = snapshot(candidate)
    changed = {}
    for key, value in before.items():
        if value == after[key]:
            continue
        if key == "images":
            removed = set(value) - set(after[key])
            added = set(after[key]) - set(value)
            changed[key] = {"removed": sorted(name for name, _ in removed),
                            "added": sorted(name for name, _ in added)}
        elif isinstance(value, dict):
            names = value.keys() | after[key].keys()
            differences = sorted(name for name in names if value.get(name) != after[key].get(name))
            changed[key] = {"count": len(differences), "examples": differences[:20]}
        else:
            changed[key] = {"original": value, "candidate": after[key]}
    report = {
        "blender": bpy.app.version_string,
        "original": first,
        "candidate": second,
        "scene_comparison_differences": changed,
        "evaluated_camera_samples": before["evaluated_cameras"],
    }
    zone_folder = candidate.parent / "zones"
    if zone_folder.is_dir():
        report["zone_files"] = {}
        for zone in sorted(zone_folder.glob("*.blend")):
            start = perf_counter()
            bpy.ops.wm.open_mainfile(filepath=str(zone))
            elapsed = perf_counter() - start
            scene = bpy.context.scene
            allowed_library = (candidate.parent / "shared/campus-assets.blend").resolve()
            dependencies = {Path(bpy.path.abspath(lib.filepath)).resolve()
                            for lib in bpy.data.libraries if not lib.is_missing}
            if (not scene.camera or not scene.objects
                    or any(obj.library for obj in scene.objects)
                    or any(lib.is_missing for lib in bpy.data.libraries)
                    or dependencies - {allowed_library}):
                raise RuntimeError(f"Zone cannot be edited independently of the other zones: {zone}.")
            count = len(scene.objects)
            report["zone_files"][zone.name] = {
                "bytes": zone.stat().st_size,
                "background_open_s": round(elapsed, 2),
                "scene_objects": count,
                "preview_camera": scene.camera.name,
            }
            print(f"ZONE {zone.name} {count}", flush=True)
    if not changed and with_renders:
        with TemporaryDirectory(prefix="campus-render-check-") as folder:
            directory = Path(folder)
            bpy.ops.wm.open_mainfile(filepath=str(original), load_ui=False)
            before_frames = render(directory, "original")
            bpy.ops.wm.open_mainfile(filepath=str(candidate), load_ui=False)
            after_frames = render(directory, "modular")
            report["cycles_cpu_320x200_2_samples"] = {}
            for name, path in before_frames.items():
                diff = np.abs(pixels(path) - pixels(after_frames[name]))
                report["cycles_cpu_320x200_2_samples"][name] = {
                    "mean_absolute_rgb_difference": float(diff.mean()),
                    "max_absolute_rgb_difference": float(diff.max()),
                    "rgb_exact_pixel_fraction": float(np.all(diff == 0, axis=1).mean()),
                }
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if changed:
        raise RuntimeError(f"Scene differs. See {output}.")


if __name__ == "__main__":
    source, candidate, report, *options = sys.argv[sys.argv.index("--") + 1:]
    compare(Path(source).resolve(), Path(candidate).resolve(), Path(report).resolve(), "--render" in options)
