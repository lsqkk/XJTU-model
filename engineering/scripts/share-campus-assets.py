"""Pool equivalent campus assets in a new workspace. Run in Blender 4.5."""
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys
from time import perf_counter

import bpy
import numpy as np


LIBRARY = Path("shared/campus-assets.blend")
ATTRIBUTE_FIELDS = {
    "BOOLEAN": ("value", "bool", 1),
    "INT": ("value", "int32", 1),
    "INT8": ("value", "int8", 1),
    "FLOAT": ("value", "float32", 1),
    "FLOAT_VECTOR": ("vector", "float32", 3),
    "FLOAT2": ("vector", "float32", 2),
    "FLOAT_COLOR": ("color", "float32", 4),
    "BYTE_COLOR": ("color_srgb", "float32", 4),
    "INT16_2D": ("value", "int16", 2),
    "INT32_2D": ("value", "int32", 2),
}


@lru_cache(maxsize=None)
def image_key(image):
    if (image.source != "FILE" or len(image.packed_files) != 1 or image.is_multiview
            or image.is_dirty or list(image.keys())):
        return None
    packed = image.packed_files[0].packed_file
    return (
        image.name, sha256(packed.data).hexdigest(), image.colorspace_settings.name,
        image.alpha_mode, image.use_half_precision,
    )


def freeze_property(item):
    if isinstance(item, (bool, int, float, str)):
        return item
    if hasattr(item, "items"):
        return tuple((name, freeze_property(value)) for name, value in sorted(item.items()))
    return tuple(freeze_property(value) for value in item)


def color_ramp_key(ramp):
    if ramp is None:
        return None
    return (scalar_props(ramp), tuple((e.position, tuple(e.color)) for e in ramp.elements))


def scalar_props(value):
    result = []
    for prop in value.bl_rna.properties:
        key = prop.identifier
        if key in {"use_fake_user", "use_extra_user", "select"}:
            continue
        if prop.is_readonly or prop.type not in {"BOOLEAN", "INT", "FLOAT", "STRING", "ENUM"}:
            continue
        item = getattr(value, key)
        if getattr(prop, "is_array", False):
            item = tuple(item)
        if isinstance(item, set):
            item = tuple(sorted(item))
        result.append((key, item))
    return tuple(result)


def socket_values(node):
    values = []
    for socket in (*node.inputs, *node.outputs):
        value = getattr(socket, "default_value", None)
        if isinstance(value, bpy.types.ID):
            return None
        if value is not None and not isinstance(value, (bool, int, float, str)):
            value = tuple(value)
        values.append((socket.identifier, socket.bl_idname, value))
    return tuple(values)


@lru_cache(maxsize=None)
def material_key(material):
    if material.animation_data:
        return None
    info = (material.name, scalar_props(material), scalar_props(material.cycles),
            freeze_property(material))
    if not material.use_nodes:
        return info
    tree = material.node_tree
    if tree.animation_data or list(tree.keys()):
        return None

    nodes = []
    for node in tree.nodes:
        # Pointer-valued settings are significant. Support regular nodes and
        # single packed image textures. Keep more complex assets in their zone.
        if node.bl_idname.startswith("ShaderNodeCustom") or list(node.keys()):
            return None
        if getattr(node, "script", None) or getattr(node, "node_tree", None):
            return None
        if any(getattr(node, attr, None) for attr in ("mapping", "object", "ies")):
            return None
        if node.type in {"SCRIPT", "GROUP", "TEX_IES", "TEX_POINTDENSITY"}:
            return None
        image = getattr(node, "image", None)
        image_signature = image_key(image) if image else None
        if image and not image_signature:
            return None
        defaults = socket_values(node)
        if defaults is None:
            return None
        texture_mapping = getattr(node, "texture_mapping", None)
        color_mapping = getattr(node, "color_mapping", None)
        nodes.append((
            node.bl_idname, scalar_props(node), defaults, image_signature,
            color_ramp_key(getattr(node, "color_ramp", None)),
            color_ramp_key(color_mapping.color_ramp) if color_mapping and color_mapping.use_color_ramp else None,
            scalar_props(texture_mapping) if texture_mapping else None,
            scalar_props(color_mapping) if color_mapping else None,
            scalar_props(node.image_user) if image else None,
        ))
    links = tuple((link.from_node.name, link.from_socket.identifier, link.to_node.name,
                   link.to_socket.identifier, link.is_muted)
                  for link in tree.links)
    return (info, tuple(nodes), links)


def hash_field(digest, collection, field, dtype, width):
    values = np.empty(len(collection) * width, dtype=dtype)
    try:
        collection.foreach_get(field, values)
    except (RuntimeError, TypeError, ValueError):
        # Some integer vector attribute types have no RNA bulk getter.
        for index, element in enumerate(collection):
            value = getattr(element, field)
            values[index * width:(index + 1) * width] = value
    digest.update(values.tobytes())


@lru_cache(maxsize=None)
def mesh_key(mesh):
    if (mesh.shape_keys or mesh.animation_data
            or getattr(mesh, "has_skin_vertices", False)):
        return None
    materials = tuple(material_key(m) if m else () for m in mesh.materials)
    if any(value is None for value in materials):
        return None
    if any(a.data_type not in ATTRIBUTE_FIELDS for a in mesh.attributes):
        return None
    digest = sha256()
    sizes = (len(mesh.vertices), len(mesh.edges), len(mesh.loops), len(mesh.polygons))
    for elements, field, dtype, width in (
        (mesh.vertices, "co", "float32", 3),
        (mesh.edges, "vertices", "int32", 2),
        (mesh.loops, "vertex_index", "int32", 1),
        (mesh.loops, "edge_index", "int32", 1),
        (mesh.polygons, "loop_total", "int32", 1),
        (mesh.polygons, "material_index", "int32", 1),
        (mesh.polygons, "use_smooth", "bool", 1),
    ):
        hash_field(digest, elements, field, dtype, width)
    if mesh.has_custom_normals:
        hash_field(digest, mesh.corner_normals, "vector", "float32", 3)
    attributes = []
    for attr in sorted(mesh.attributes, key=lambda item: item.name):
        attributes.append((attr.name, attr.domain, attr.data_type, len(attr.data)))
        hash_field(digest, attr.data, *ATTRIBUTE_FIELDS[attr.data_type])
    uv_layers = tuple((uv.name, uv.active_render, uv.active_clone) for uv in mesh.uv_layers)
    paint_attributes = (mesh.color_attributes.active_color_name, mesh.color_attributes.default_color_name)
    return (mesh.name, sizes, digest.hexdigest(), tuple(attributes), materials,
            uv_layers, mesh.uv_layers.active_index, paint_attributes, freeze_property(mesh),
            mesh.has_custom_normals, mesh.use_auto_texspace,
            tuple(mesh.texspace_location), tuple(mesh.texspace_size))


def open_file(path):
    # Blender can recycle ID addresses when loading another Main.
    image_key.cache_clear()
    material_key.cache_clear()
    mesh_key.cache_clear()
    start = perf_counter()
    bpy.ops.wm.open_mainfile(filepath=str(path))
    if any(lib.is_missing for lib in bpy.data.libraries):
        raise RuntimeError(f"Missing links in {path}")
    print(f"OPEN {path.name} {perf_counter() - start:.2f}s", flush=True)


def distinct_files(groups):
    return [(key, group) for key, group in groups.items()
            if len({source for source, _ in group}) > 1]


def scan(files):
    image_groups = defaultdict(list)
    mesh_groups = defaultdict(list)
    image_copies = 0
    for index, path in enumerate(files):
        open_file(path)
        if index == 0:
            counts = defaultdict(int)
            for mesh in bpy.data.meshes:
                counts[mesh.name] += 1
            repeated_meshes = {name for name, count in counts.items() if count > 1}
        users = bpy.data.user_map()
        for image in bpy.data.images:
            if image.library or not image.users:
                continue
            key = image_key(image)
            if key:
                image_groups[key].append((path, image.name))
                image_copies += 1
        for mesh in bpy.data.meshes:
            if (mesh.name not in repeated_meshes or mesh.library or not users.get(mesh)
                    or any(not isinstance(obj, bpy.types.Object) or obj.vertex_groups
                           or obj.modifiers or obj.particle_systems for obj in users[mesh])):
                continue
            key = mesh_key(mesh)
            if key:
                mesh_groups[key].append((path, mesh.name))
    return distinct_files(image_groups), distinct_files(mesh_groups), image_copies


def chosen(groups):
    result = {}
    for key, group in sorted(groups, key=lambda pair: len(pair[1]), reverse=True):
        result.setdefault(group[0][1], (key, group))
    return result


def write_library(root, assembly, images, meshes):
    path = root / LIBRARY
    path.parent.mkdir()
    open_file(assembly)
    image_names = set(images)
    mesh_names = set(meshes)
    image_sources = {image_key(im): im for im in bpy.data.images if im.name in image_names}
    mesh_sources = {mesh_key(me): me for me in bpy.data.meshes if me.name in mesh_names}
    image_ids = {}
    material_ids = {}
    mesh_ids = {}

    def duplicate(source, table, name):
        # Blender allows the same name in several libraries, but local IDs
        # must have distinct names. This Main is an expendable staging copy.
        occupant = next((item for item in table if item.name == name and not item.library), None)
        if occupant:
            occupant.name = "__superseded__"
        copy = source.copy()
        copy.name = name
        return copy

    def copy_image(image, key):
        if key[0] not in image_ids:
            clone = duplicate(image, bpy.data.images, key[0])
            if image_key(clone) != key:
                raise RuntimeError(f"Packed image copy differs: {key[0]}")
            clone.use_fake_user = True
            image_ids[key[0]] = (key, clone)
        return image_ids[key[0]][1]

    for name, (key, _) in list(images.items()):
        source = image_sources.get(key)
        if not source:
            del images[name]
            continue
        copy_image(source, key)

    for name, (key, _) in list(meshes.items()):
        source = mesh_sources.get(key)
        if not source:
            del meshes[name]
            continue
        mats = [(mat, material_key(mat)) for mat in source.materials if mat]
        tex = [(im, image_key(im)) for mat, _ in mats if mat.use_nodes
               for node in mat.node_tree.nodes if (im := getattr(node, "image", None))]
        def conflicting(records, index):
            expected = {}
            for item, signature in records:
                name = (signature[0][0] if item.use_nodes else signature[0]) if isinstance(item, bpy.types.Material) else signature[0]
                if name in index and index[name][0] != signature:
                    return True
                if name in expected and expected[name] != signature:
                    return True
                expected[name] = signature
            return False
        if conflicting(mats, material_ids) or conflicting(tex, image_ids):
            del meshes[name]
            continue

        clone = duplicate(source, bpy.data.meshes, name)
        for index, original in enumerate(source.materials):
            if not original:
                continue
            signature = material_key(original)
            mat_name = signature[0][0] if original.use_nodes else signature[0]
            if mat_name not in material_ids:
                mat = duplicate(original, bpy.data.materials, mat_name)
                if mat.use_nodes:
                    for node in mat.node_tree.nodes:
                        im = getattr(node, "image", None)
                        if im:
                            node.image = copy_image(im, image_key(im))
                if material_key(mat) != signature:
                    raise RuntimeError(f"Material copy differs: {mat_name}")
                material_ids[mat_name] = (signature, mat)
            clone.materials[index] = material_ids[mat_name][1]

        if mesh_key(clone) != key:
            raise RuntimeError(f"Mesh copy differs: {name}")
        mesh_ids[name] = clone

    scene = bpy.data.scenes.new("Campus shared assets")
    # Keep the packed texture-only assets referenced when this library is saved
    # as a normal .blend and when it is edited later.
    for name, (_, image) in sorted(image_ids.items()):
        scene[name] = image
    prototypes = bpy.data.collections.new("Shared mesh prototypes")
    scene.collection.children.link(prototypes)
    for index, (name, mesh) in enumerate(sorted(mesh_ids.items())):
        prototype = bpy.data.objects.new(name, mesh)
        prototype.location = ((index % 8) * 24, (index // 8) * 24, 0)
        prototype.asset_mark()
        prototypes.objects.link(prototype)
    bpy.data.libraries.write(str(path), {scene}, path_remap="RELATIVE_ALL", compress=True)
    open_file(path)
    if bpy.data.libraries:
        raise RuntimeError("Shared asset library must own all its dependencies.")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(path.with_suffix(".next.blend")), compress=True)
    path.with_suffix(".next.blend").replace(path)
    return path


def rewrite(path, library, wanted_images, wanted_meshes):
    open_file(path)
    local_images = {item.name: item for item in bpy.data.images if item.library is None}
    local_meshes = {item.name: item for item in bpy.data.meshes if item.library is None}
    old_images = {name: local_images[name] for name in wanted_images}
    old_meshes = {name: local_meshes[name] for name in wanted_meshes}
    with bpy.data.libraries.load(str(library), link=True, relative=True) as (_, dst):
        dst.images = list(old_images)
        dst.meshes = list(old_meshes)

    replaced = []
    counts = {}
    for category, old, targets, key in (
        ("images", old_images, dst.images, image_key), ("meshes", old_meshes, dst.meshes, mesh_key)
    ):
        counts[category] = 0
        for name, new in zip(old, targets):
            local = old[name]
            old_key = key(local)
            if new is None or not old_key or old_key != key(new):
                if key == mesh_key:
                    print(f"SKIP mesh mismatch {path.name} {name}", flush=True)
                    continue
                raise RuntimeError(f"Shared asset differs for {path.name}: {name}")
            local.user_remap(new)
            replaced.append(local)
            counts[category] += 1
    bpy.data.batch_remove(ids=replaced)
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
    bpy.context.preferences.filepaths.save_version = 0
    temporary = path.with_suffix(".next.blend")
    bpy.ops.wm.save_as_mainfile(filepath=str(temporary), compress=True)
    temporary.replace(path)
    print(f"REWRITE {path.name} {len(replaced)} {path.stat().st_size}", flush=True)
    return counts


def main():
    source, target, report = (Path(a).resolve() for a in sys.argv[sys.argv.index("--") + 1:])
    if source == target or source in target.parents:
        raise ValueError("Place the new workspace beside or outside the source workspace.")
    if (source / LIBRARY).exists():
        raise ValueError("Expected a workspace that has not yet been moved to the shared library.")
    shutil.copytree(source, target)
    assembly = target / "campus-assembly.blend"
    files = [assembly, *sorted((target / "zones").glob("*.blend"))]
    if not assembly.is_file() or len(files) < 3:
        raise ValueError("Expected an assembly and multiple .blend files in zones/.")
    sizes_before = {str(path.relative_to(target)): path.stat().st_size for path in files}
    image_groups, mesh_groups, images_total = scan(files)
    images, meshes = chosen(image_groups), chosen(mesh_groups)
    print(f"SCAN {images_total} packed copies, {len(images)} reusable images, "
          f"{len(meshes)} reusable meshes", flush=True)
    if not images:
        raise RuntimeError("No equivalent cross-file textures found.")
    library = write_library(target, assembly, images, meshes)
    replacements = {}
    for path in [*files[1:], assembly]:
        wanted = lambda groups: [name for name, (_, group) in groups.items() if (path, name) in group]
        count = rewrite(path, library, wanted(images), wanted(meshes))
        replacements[str(path.relative_to(target))] = count
    result = {
        "before_bytes": sizes_before,
        "after_bytes": {str(path.relative_to(target)): path.stat().st_size for path in [*files, library]},
        "replacements": replacements,
        "shared_images": len(images),
        "shared_mesh_candidates": len(meshes),
    }
    report.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
