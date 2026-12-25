"""Audit USD MaterialX export for the materials used by the active Blender scene."""
import argparse
from collections import Counter
from pathlib import Path
import json
import sys

import bpy
from pxr import Usd, UsdShade


def migrate_mix_material(material):
    if not material.use_nodes or not any(node.type == "MIX_RGB" for node in material.node_tree.nodes):
        return material, 0, 0
    result = material.copy()
    tree = result.node_tree
    converted = 0
    skipped = 0
    for old in list(tree.nodes):
        if old.type != "MIX_RGB":
            continue
        # The modern Mix node does not implement MixRGB's alpha-weighted factor.
        if old.use_alpha:
            skipped += 1
            continue
        new = tree.nodes.new("ShaderNodeMix")
        new.data_type = "RGBA"
        new.blend_type = old.blend_type
        new.clamp_factor = True
        new.clamp_result = old.use_clamp
        new.location = old.location
        entries = [socket for socket in new.inputs if socket.enabled]
        outgoing = next(socket for socket in new.outputs if socket.enabled)
        for source, destination in zip(old.inputs, entries, strict=True):
            if source.is_linked:
                tree.links.new(source.links[0].from_socket, destination)
            else:
                destination.default_value = source.default_value
        for link in list(old.outputs[0].links):
            tree.links.new(outgoing, link.to_socket)
        tree.nodes.remove(old)
        converted += 1
    return result, converted, skipped


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--modern-mix", action="store_true")
    parser.add_argument("--ascii-ids", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    folder = args.output.resolve()
    folder.mkdir(parents=True, exist_ok=True)
    source = bpy.context.scene
    mesh_objects = [obj for obj in source.objects if obj.type == 'MESH']
    if not mesh_objects:
        raise RuntimeError("Expected a source scene with mesh objects")
    source_materials = sorted({
        slot.material for obj in mesh_objects for slot in obj.material_slots if slot.material
    }, key=lambda material: material.name)
    input_counts = Counter()
    used_by = Counter()
    for material in source_materials:
        if material.use_nodes:
            kinds = Counter(node.type for node in material.node_tree.nodes)
            input_counts.update(kinds)
            used_by.update(kinds.keys())
    converted = skipped = 0
    preview = bpy.data.scenes.new("MaterialX compatibility")
    bpy.context.window.scene = preview
    for i, source_material in enumerate(source_materials):
        material = source_material
        bpy.ops.mesh.primitive_plane_add(size=2, location=(i % 12 * 3, i // 12 * 3, 0))
        bpy.context.object.name = material.name
        if args.modern_mix:
            material, replaced, omitted = migrate_mix_material(material)
            converted += replaced
            skipped += omitted
        if args.ascii_ids:
            if material == source_material:
                material = material.copy()
            material.name = f"Surface_{i:04d}"
        bpy.context.object.data.materials.append(material)

    stage_file = folder / "materials.usda"
    bpy.ops.wm.usd_export(
        filepath=str(stage_file), export_materials=True, generate_materialx_network=True,
        generate_preview_surface=True, export_textures=True, export_lights=False,
        export_cameras=False, export_animation=False,
    )
    stage = Usd.Stage.Open(str(stage_file))
    usd_materials = [UsdShade.Material(prim) for prim in stage.Traverse() if prim.IsA(UsdShade.Material)]
    networks = [mat for mat in usd_materials if mat.GetSurfaceOutput("mtlx").HasConnectedSource()]
    shaders = Counter(
        str(UsdShade.Shader(prim).GetIdAttr().Get()) for prim in stage.Traverse() if prim.IsA(UsdShade.Shader)
    )
    report = {
        "sourceMaterials": len(source_materials),
        "legacyMixNodes": input_counts["MIX_RGB"],
        "materialsWithLegacyMix": used_by["MIX_RGB"],
        "brickNodes": input_counts["TEX_BRICK"],
        "materialsWithBrick": used_by["TEX_BRICK"],
        "legacyMixNodesMigrated": converted,
        "alphaWeightedMixNodesSkipped": skipped,
        "usdMaterials": len(usd_materials),
        "materialXNetworks": len(networks),
        "shaderTypes": dict(shaders),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    (folder / "materialx-audit.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
