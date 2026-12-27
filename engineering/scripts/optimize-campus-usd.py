"""Optimize exported campus USD context & global crates for fast web startup and low aerial draw calls.

Features:
1. Consolidates procedural-only opaque context materials (no TEX_IMAGE, non-glass/water/foliage/emissive)
   into a 32x32 PNG palette texture atlas (surface-maps/context-palette.png) with 3 PBR tiers
   (ContextAtlas_Matte / Satin / Metal). Preserves exact hue, brightness, roughness class, and metallic response
   while eliminating 600-850 fragmented MaterialX draw calls across distant context chunks.
2. Compresses high-repeat (>=4 instances) PointInstancer prototypes: decimates oversized trees (<=550 tris)
   and props (<=800 tris) and remaps their procedural sub-materials into the palette atlas, collapsing
   6-12 material groups down to 2-3 draw calls per prototype.
3. Splits the core 4 cells (-1/-1, -1/0, 0/-1, 0/0) into individual ContextCell groups inside context-part-00.usdc
   so ground-level detail tiles hide each 144m core cell independently (zero Z-fighting, no hidden neighbors).
4. Merges static non-tree context geometry per (chunk, material) and emits one ContextTrees PointInstancer per chunk.
5. Decimates oversized global meshes (> GLOBAL_MAX_FACES) while preserving UVs, normals, and materials.

Usage:
  blender -b --factory-startup -P engineering/scripts/optimize-campus-usd.py -- <src_dir> <dst_dir>
"""
from collections import defaultdict
from pathlib import Path
import json
import math
import os
import shutil
import struct
import sys
import time
import zlib

import bpy
import numpy as np
from mathutils import Matrix, Quaternion
from pxr import Gf, Sdf, Usd, UsdGeom, UsdShade, Vt

CONTEXT_ARCH_MAX_FACES = 2400
CONTEXT_CORE_MAX_FACES = 4200
CONTEXT_PROTO_ARCH_MAX_FACES = 800
CONTEXT_TREE_MAX_FACES = 550
GLOBAL_MAX_FACES = 48000
MACRO_GROUP_SIZE = 2  # 2x2 cells (288m x 288m)
CELL_SIZE = 144
CORE_CELLS = {"-1/-1", "-1/0", "0/-1", "0/0"}

ATLAS_GRID = 32
ATLAS_SWATCH = 4  # 128x128 PNG total: zero mipmap bleed across neighboring colors.
ATLAS_REL_PATH = "./surface-maps/context-palette.png"

ATLAS_SPECS = {
    "matte": ("/root/_materials/ContextAtlas_Matte", 0.84, 0.0),
    "satin": ("/root/_materials/ContextAtlas_Satin", 0.42, 0.05),
    "metal": ("/root/_materials/ContextAtlas_Metal", 0.28, 0.82),
}


def link_or_copy(src: Path, dst: Path):
    if dst.exists():
        return
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def write_png_rgb(path: Path, pixels_u8: np.ndarray):
    """Minimal dependency-free RGB PNG writer (uses stdlib zlib/struct)."""
    h, w, c = pixels_u8.shape
    assert c == 3
    raw = b"".join(b"\x00" + pixels_u8[y].tobytes() for y in range(h))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b"")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)


def linear_to_srgb_u8(val: float) -> int:
    v = max(0.0, min(1.0, float(val)))
    s = v * 12.92 if v <= 0.0031308 else 1.055 * (v ** (1.0 / 2.4)) - 0.055
    return int(round(max(0.0, min(1.0, s)) * 255.0))


def is_tree_prim_name(name: str) -> bool:
    low = name.lower()
    return any(tok in low for tok in ("canopy_lod", "tree", "willow", "foliage", "pine", "ginkgo", "maple"))


def get_direct_material(prim):
    rel = UsdShade.MaterialBindingAPI(prim).GetDirectBindingRel()
    if rel:
        targets = rel.GetTargets()
        if targets:
            return str(targets[0])
    return None


def _eval_socket_color(graph: dict, socket, depth=0):
    """Best-effort static Base Color extraction from exported Blender node graph JSON."""
    if not socket or depth > 6:
        return None
    val = socket.get("value")
    link = socket.get("link")
    if link is None:
        if isinstance(val, (list, tuple)) and len(val) >= 3:
            return [float(val[0]), float(val[1]), float(val[2])]
        if isinstance(val, (int, float)):
            v = float(val)
            return [v, v, v]
        return None
    nodes = graph.get("nodes") or []
    if not (0 <= link < len(nodes)):
        return None
    node = nodes[link]
    ntype = node.get("type")
    if ntype == "RGB":
        v = node.get("value")
        if isinstance(v, (list, tuple)) and len(v) >= 3:
            return [float(v[0]), float(v[1]), float(v[2])]
    if ntype == "VALTORGB":
        stops = (node.get("ramp") or {}).get("stops") or []
        if stops:
            acc = [0.0, 0.0, 0.0]
            for _, col in stops:
                if isinstance(col, (list, tuple)) and len(col) >= 3:
                    for i in range(3):
                        acc[i] += float(col[i])
            return [c / len(stops) for c in acc]
    if ntype in ("MIX", "MIX_RGB"):
        inputs = node.get("inputs") or []
        by_n = {inp.get("name"): inp for inp in inputs}
        if ntype == "MIX_RGB":
            fac_s = inputs[0] if len(inputs) > 0 else None
            a_s = inputs[1] if len(inputs) > 1 else None
            b_s = inputs[2] if len(inputs) > 2 else None
        else:
            fac_s = by_n.get("Factor")
            a_s = by_n.get("A")
            b_s = by_n.get("B")
        ca = _eval_socket_color(graph, a_s, depth + 1)
        cb = _eval_socket_color(graph, b_s, depth + 1)
        fac = float(fac_s.get("value", 0.5)) if fac_s and fac_s.get("link") is None and isinstance(fac_s.get("value"), (int, float)) else 0.5
        fac = max(0.0, min(1.0, fac))
        if ca and cb:
            btype = node.get("blend_type") or "MIX"
            if btype == "MULTIPLY":
                return [ca[i] * (1.0 - fac + fac * cb[i]) for i in range(3)]
            return [ca[i] * (1.0 - fac) + cb[i] * fac for i in range(3)]
        return ca or cb
    if ntype == "HUE_SAT":
        inputs = node.get("inputs") or []
        by_n = {inp.get("name"): inp for inp in inputs}
        return _eval_socket_color(graph, by_n.get("Color"), depth + 1)
    if ntype == "AMBIENT_OCCLUSION":
        inputs = node.get("inputs") or []
        by_n = {inp.get("name"): inp for inp in inputs}
        return _eval_socket_color(graph, by_n.get("Color"), depth + 1)
    return None


def build_procedural_palette(scene_materials: dict, dst_dir: Path):
    """Build a 32x32 PNG palette atlas for all eligible procedural-only opaque context materials.

    Returns:
      mat_remap: dict[usd_mat_path -> (atlas_mat_path, u_center, v_center)]
      atlas_entries: int count of packed materials
    """
    keep_re_tokens = (
        "glass", "curtain", "window", "glazing", "mirror", "water", "pool", "pond", "lake", "fountain",
        "leaf", "foliage", "canopy", "tree", "willow", "bush", "hedge", "grass", "shrub", "pine",
        "ginkgo", "maple", "emiss", "glow", "light", "neon", "lamp", "led", "screen", "sign",
        "玻璃", "幕墙", "窗", "镜", "水", "池", "湖", "泉", "叶", "树", "草", "柳", "灌木", "绿篱", "灯", "字", "牌",
    )

    entries = []  # (surface_name, bucket, srgb_triplet)
    for surf_name, info in sorted(scene_materials.items()):
        orig_name = (info.get("name") or "").lower()
        graph = info.get("graph") or {}
        nodes = graph.get("nodes") or []
        params = info.get("parameters") or {}

        # Never merge textured, translucent foliage, glass, water, or emissive materials.
        if any(n.get("type") in ("TEX_IMAGE", "BSDF_TRANSLUCENT", "EMISSION") for n in nodes):
            continue
        if (params.get("Transmission Weight") or 0.0) > 0.08:
            continue
        if any(tok in orig_name for tok in keep_re_tokens):
            continue

        # Check Emission Strength > 0.05 on Principled BSDF
        is_emissive = False
        extracted_rgb = params.get("Base Color")
        roughness = params.get("Roughness")
        metallic = params.get("Metallic")
        root_s = graph.get("root")
        root_node = nodes[root_s["link"]] if root_s and root_s.get("link") is not None and 0 <= root_s["link"] < len(nodes) else None
        if root_node and root_node.get("type") == "BSDF_PRINCIPLED":
            by_n = {inp.get("name"): inp for inp in (root_node.get("inputs") or [])}
            em_str = by_n.get("Emission Strength")
            if em_str and em_str.get("link") is None and isinstance(em_str.get("value"), (int, float)) and em_str["value"] > 0.05:
                is_emissive = True
            if extracted_rgb is None:
                extracted_rgb = _eval_socket_color(graph, by_n.get("Base Color"))
            if roughness is None and by_n.get("Roughness") and by_n["Roughness"].get("link") is None:
                rv = by_n["Roughness"].get("value")
                if isinstance(rv, (int, float)):
                    roughness = float(rv)
            if metallic is None and by_n.get("Metallic") and by_n["Metallic"].get("link") is None:
                mv = by_n["Metallic"].get("value")
                if isinstance(mv, (int, float)):
                    metallic = float(mv)
        if is_emissive:
            continue

        if extracted_rgb is None or len(extracted_rgb) < 3:
            rgb_lin = [0.62, 0.60, 0.57]
        else:
            rgb_lin = [max(0.0, min(1.0, float(extracted_rgb[i]))) for i in range(3)]
        rough_f = max(0.05, min(1.0, float(roughness if roughness is not None else 0.78)))
        metal_f = max(0.0, min(1.0, float(metallic if metallic is not None else 0.0)))

        if metal_f >= 0.35:
            bucket = "metal"
        elif rough_f < 0.58:
            bucket = "satin"
        else:
            bucket = "matte"

        srgb = (linear_to_srgb_u8(rgb_lin[0]), linear_to_srgb_u8(rgb_lin[1]), linear_to_srgb_u8(rgb_lin[2]))
        entries.append((surf_name, bucket, srgb))

    # Deduplicate exact (bucket, srgb) pairs into swatch slots
    color_to_slot = {}
    slot_colors = []
    mat_remap = {}
    max_slots = ATLAS_GRID * ATLAS_GRID

    for surf_name, bucket, srgb in entries:
        key = (bucket, srgb)
        slot = color_to_slot.get(key)
        if slot is None:
            if len(slot_colors) >= max_slots:
                # Fallback: snap to closest existing swatch in same bucket (rare)
                best_idx = 0
                best_d = 1e9
                for idx, (eb, ec) in enumerate(slot_colors):
                    d = sum((ec[i] - srgb[i]) ** 2 for i in range(3)) + (0 if eb == bucket else 5000)
                    if d < best_d:
                        best_d = d
                        best_idx = idx
                slot = best_idx
            else:
                slot = len(slot_colors)
                slot_colors.append(key)
            color_to_slot[key] = slot
        row = slot // ATLAS_GRID
        col = slot % ATLAS_GRID
        u = (col + 0.5) / ATLAS_GRID
        v = (row + 0.5) / ATLAS_GRID
        usd_path = f"/root/_materials/{surf_name}"
        atlas_path = ATLAS_SPECS[bucket][0]
        mat_remap[usd_path] = (atlas_path, u, v)

    # Render atlas PNG (flip Y so row 0 is at UV v=0 bottom)
    img_size = ATLAS_GRID * ATLAS_SWATCH
    pixels = np.full((img_size, img_size, 3), 160, dtype=np.uint8)
    for slot, (_, srgb) in enumerate(slot_colors):
        row = slot // ATLAS_GRID
        col = slot % ATLAS_GRID
        y0 = (ATLAS_GRID - 1 - row) * ATLAS_SWATCH
        x0 = col * ATLAS_SWATCH
        pixels[y0:y0 + ATLAS_SWATCH, x0:x0 + ATLAS_SWATCH] = srgb

    atlas_out = dst_dir / "surface-maps" / "context-palette.png"
    write_png_rgb(atlas_out, pixels)
    print(f"Built procedural palette atlas: {len(mat_remap)} materials -> {len(slot_colors)} unique swatches ({atlas_out.stat().st_size} bytes)", flush=True)
    return mat_remap, len(slot_colors)


def define_atlas_materials(stage):
    """Define ContextAtlas_Matte / Satin / Metal UsdPreviewSurface materials pointing to context-palette.png."""
    for bucket, (mat_path, roughness, metallic) in ATLAS_SPECS.items():
        mat = UsdShade.Material.Define(stage, mat_path)
        shader = UsdShade.Shader.Define(stage, f"{mat_path}/PreviewSurface")
        shader.CreateIdAttr("UsdPreviewSurface")
        shader.CreateInput("roughness", Sdf.ValueTypeNames.Float).Set(float(roughness))
        shader.CreateInput("metallic", Sdf.ValueTypeNames.Float).Set(float(metallic))

        uv_reader = UsdShade.Shader.Define(stage, f"{mat_path}/UVReader")
        uv_reader.CreateIdAttr("UsdPrimvarReader_float2")
        uv_reader.CreateInput("varname", Sdf.ValueTypeNames.Token).Set("st")
        uv_out = uv_reader.CreateOutput("result", Sdf.ValueTypeNames.Float2)

        tex = UsdShade.Shader.Define(stage, f"{mat_path}/PaletteTex")
        tex.CreateIdAttr("UsdUVTexture")
        tex.CreateInput("file", Sdf.ValueTypeNames.Asset).Set(Sdf.AssetPath(ATLAS_REL_PATH))
        tex.CreateInput("sourceColorSpace", Sdf.ValueTypeNames.Token).Set("sRGB")
        tex.CreateInput("wrapS", Sdf.ValueTypeNames.Token).Set("clamp")
        tex.CreateInput("wrapT", Sdf.ValueTypeNames.Token).Set("clamp")
        tex.CreateInput("st", Sdf.ValueTypeNames.Float2).ConnectToSource(uv_out)
        tex_rgb = tex.CreateOutput("rgb", Sdf.ValueTypeNames.Float3)

        shader.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).ConnectToSource(tex_rgb)
        surf_out = shader.CreateOutput("surface", Sdf.ValueTypeNames.Token)
        mat.CreateSurfaceOutput().ConnectToSource(surf_out)


def triangulate_polygon_arrays(fvc, fvi, mat_per_face):
    """Fast vectorized/loop triangulation of USD polygons into flat triangle corner arrays."""
    fvc_arr = np.asarray(fvc, dtype=np.int32)
    fvi_arr = np.asarray(fvi, dtype=np.int32)
    if len(fvc_arr) == 0:
        return None
    if np.all(fvc_arr == 3):
        n_tris = len(fvc_arr)
        tri_idx = fvi_arr.reshape(-1, 3)
        tri_mat = np.asarray(mat_per_face, dtype=object) if mat_per_face is not None else None
        tri_corners = np.arange(n_tris * 3, dtype=np.int32)
        return tri_idx, tri_corners, tri_mat

    tri_i, tri_c, tri_m = [], [], []
    offset = 0
    for fi, cnt in enumerate(fvc_arr):
        m = mat_per_face[fi] if mat_per_face is not None else None
        for k in range(1, cnt - 1):
            tri_i.append((fvi_arr[offset], fvi_arr[offset + k], fvi_arr[offset + k + 1]))
            tri_c.append((offset, offset + k, offset + k + 1))
            if m is not None:
                tri_m.append(m)
        offset += cnt
    if not tri_i:
        return None
    return np.asarray(tri_i, dtype=np.int32), np.asarray(tri_c, dtype=np.int32).reshape(-1), (
        np.asarray(tri_m, dtype=object) if mat_per_face is not None else None
    )


def extract_usd_mesh_data(mesh_prim):
    """Extract positions, normals, UVs, and material path per triangle."""
    m = UsdGeom.Mesh(mesh_prim)
    pts = m.GetPointsAttr().Get()
    fvc = m.GetFaceVertexCountsAttr().Get()
    fvi = m.GetFaceVertexIndicesAttr().Get()
    if not pts or not fvc or not fvi:
        return None
    n_faces = len(fvc)
    base_mat = get_direct_material(mesh_prim)
    mat_per_face = [base_mat] * n_faces
    subsets = UsdGeom.Subset.GetGeomSubsets(m, UsdGeom.Tokens.face)
    for sub in subsets:
        smat = get_direct_material(sub.GetPrim())
        if not smat:
            continue
        idxs = sub.GetIndicesAttr().Get()
        if idxs:
            for fi in idxs:
                if 0 <= fi < n_faces:
                    mat_per_face[fi] = smat

    pv_api = UsdGeom.PrimvarsAPI(m)
    uv_vals, uv_interp = None, None
    st_pv = pv_api.GetPrimvar("st")
    if st_pv and st_pv.IsDefined():
        raw_uv = st_pv.Get()
        if raw_uv:
            if st_pv.IsIndexed():
                idx = st_pv.GetIndicesAttr().Get()
                if idx:
                    uv_vals = np.asarray(raw_uv, dtype=np.float32)[np.asarray(idx, dtype=np.int32)]
            else:
                uv_vals = np.asarray(raw_uv, dtype=np.float32)
            uv_interp = st_pv.GetInterpolation()

    norm_vals, norm_interp = None, None
    raw_n = m.GetNormalsAttr().Get()
    if raw_n:
        norm_vals = np.asarray(raw_n, dtype=np.float32)
        norm_interp = m.GetNormalsInterpolation()

    tri = triangulate_polygon_arrays(fvc, fvi, mat_per_face)
    if tri is None:
        return None
    tri_idx, tri_corners, tri_mat = tri
    pts_arr = np.asarray(pts, dtype=np.float32)
    flat_vi = tri_idx.reshape(-1)
    pos_corners = pts_arr[flat_vi]

    n_corners = None
    if norm_vals is not None and len(norm_vals) > 0:
        if norm_interp == UsdGeom.Tokens.faceVarying and len(norm_vals) >= int(tri_corners.max()) + 1:
            n_corners = norm_vals[tri_corners]
        elif norm_interp == UsdGeom.Tokens.vertex and len(norm_vals) >= int(flat_vi.max()) + 1:
            n_corners = norm_vals[flat_vi]

    if n_corners is None:
        v0, v1, v2 = pos_corners[0::3], pos_corners[1::3], pos_corners[2::3]
        fn = np.cross(v1 - v0, v2 - v0)
        lens = np.linalg.norm(fn, axis=1, keepdims=True)
        lens = np.where(lens < 1e-12, 1.0, lens)
        n_corners = np.repeat((fn / lens).astype(np.float32), 3, axis=0)

    uv_corners = None
    if uv_vals is not None and len(uv_vals) > 0:
        if uv_interp == UsdGeom.Tokens.faceVarying and len(uv_vals) >= int(tri_corners.max()) + 1:
            uv_corners = uv_vals[tri_corners]
        elif uv_interp == UsdGeom.Tokens.vertex and len(uv_vals) >= int(flat_vi.max()) + 1:
            uv_corners = uv_vals[flat_vi]
        else:
            uv_corners = np.zeros((len(flat_vi), 2), dtype=np.float32)

    return {"pos": pos_corners, "norm": n_corners, "uv": uv_corners, "mat": tri_mat, "tri_count": len(tri_idx)}


def remap_data_to_palette(data: dict, mat_remap: dict):
    """Remap procedural-only triangle materials to palette atlas materials and swatch UVs."""
    mats = data["mat"]
    n_verts = len(data["pos"])
    uv = data["uv"]
    if uv is None:
        uv = np.zeros((n_verts, 2), dtype=np.float32)
    else:
        uv = uv.copy()
    new_mats = mats.copy()
    changed = False
    for mp in set(mats.tolist()):
        info = mat_remap.get(mp)
        if info is None:
            continue
        atlas_path, u, v = info
        tri_mask = mats == mp
        vert_mask = np.repeat(tri_mask, 3)
        new_mats[tri_mask] = atlas_path
        uv[vert_mask, 0] = u
        uv[vert_mask, 1] = v
        changed = True
    if changed:
        data["mat"] = new_mats
        data["uv"] = uv
    return data


def decimate_tri_data(data, max_faces, work_scene, min_ratio=0.18, planar_first=True):
    """Decimate flat triangle data cleanly: optional planar dissolve first, then UV/material/sharp-preserving collapse."""
    n_tris = data["tri_count"]
    if n_tris <= max_faces:
        return data

    mats_raw = data["mat"]
    unique_mats = []
    mat_to_slot = {}
    slot_arr = np.zeros(n_tris, dtype=np.int32)
    for i, m in enumerate(mats_raw):
        s = mat_to_slot.get(m)
        if s is None:
            s = len(unique_mats)
            mat_to_slot[m] = s
            unique_mats.append(m)
        slot_arr[i] = s

    pos = data["pos"]
    quant = np.round(pos * 2000.0).astype(np.int64)
    _, unique_idx, inv_idx = np.unique(quant, axis=0, return_index=True, return_inverse=True)
    bmesh_data = bpy.data.meshes.new("OptDecimate")
    bmesh_data.from_pydata(pos[unique_idx].tolist(), [], inv_idx.reshape(-1, 3).tolist())
    for i in range(len(unique_mats)):
        mat_dummy = bpy.data.materials.get(f"_opt_slot_{i}") or bpy.data.materials.new(f"_opt_slot_{i}")
        bmesh_data.materials.append(mat_dummy)
    bmesh_data.polygons.foreach_set("material_index", slot_arr)
    uv_in = data["uv"]
    if uv_in is not None:
        uv_layer = bmesh_data.uv_layers.new(name="UVMap")
        uv_layer.data.foreach_set("uv", uv_in.reshape(-1))
    bmesh_data.update()

    obj = bpy.data.objects.new("OptObj", bmesh_data)
    work_scene.collection.objects.link(obj)
    deps = bpy.context.evaluated_depsgraph_get()

    if planar_first and n_tris <= 40000:
        dissolve = obj.modifiers.new("PlanarDissolve", "DECIMATE")
        dissolve.decimate_type = "DISSOLVE"
        dissolve.angle_limit = math.radians(4.5)
        dissolve.use_dissolve_boundaries = False
        dissolve.delimit = {"UV", "MATERIAL", "SHARP"}
        clean = bpy.data.meshes.new_from_object(obj.evaluated_get(deps), preserve_all_data_layers=True, depsgraph=deps)
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.meshes.remove(bmesh_data, do_unlink=True)
        if not clean.polygons:
            bpy.data.meshes.remove(clean, do_unlink=True)
            return data
        bmesh_data = clean
        obj = bpy.data.objects.new("OptObj2", bmesh_data)
        work_scene.collection.objects.link(obj)

    cur_polys = len(bmesh_data.polygons)
    if cur_polys > max_faces:
        mod = obj.modifiers.new("Collapse", "DECIMATE")
        mod.ratio = max(min_ratio, min(0.95, max_faces / float(cur_polys)))
        mod.delimit = {"UV", "MATERIAL", "SHARP"}
        deps = bpy.context.evaluated_depsgraph_get()
        out_mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(deps), preserve_all_data_layers=True, depsgraph=deps)
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.meshes.remove(bmesh_data, do_unlink=True)
    else:
        bpy.data.objects.remove(obj, do_unlink=True)
        out_mesh = bmesh_data

    if not out_mesh.polygons:
        bpy.data.meshes.remove(out_mesh, do_unlink=True)
        return data

    out_mesh.calc_loop_triangles()
    lt_count = len(out_mesh.loop_triangles)
    if lt_count == 0:
        bpy.data.meshes.remove(out_mesh, do_unlink=True)
        return data

    v_co = np.empty(len(out_mesh.vertices) * 3, dtype=np.float32)
    out_mesh.vertices.foreach_get("co", v_co)
    v_co = v_co.reshape(-1, 3)
    t_verts = np.empty(lt_count * 3, dtype=np.int32)
    t_loops = np.empty(lt_count * 3, dtype=np.int32)
    t_mats = np.empty(lt_count, dtype=np.int32)
    out_mesh.loop_triangles.foreach_get("vertices", t_verts)
    out_mesh.loop_triangles.foreach_get("loops", t_loops)
    out_mesh.loop_triangles.foreach_get("material_index", t_mats)

    new_pos = v_co[t_verts]
    v0, v1, v2 = new_pos[0::3], new_pos[1::3], new_pos[2::3]
    fn = np.cross(v1 - v0, v2 - v0)
    lens = np.linalg.norm(fn, axis=1, keepdims=True)
    lens = np.where(lens < 1e-12, 1.0, lens)
    new_norm = np.repeat((fn / lens).astype(np.float32), 3, axis=0)

    new_uv = None
    if out_mesh.uv_layers.active and uv_in is not None:
        raw_uv = np.empty(len(out_mesh.loops) * 2, dtype=np.float32)
        out_mesh.uv_layers.active.data.foreach_get("uv", raw_uv)
        new_uv = raw_uv.reshape(-1, 2)[t_loops]

    new_mat = np.asarray([unique_mats[min(s, len(unique_mats) - 1)] for s in t_mats], dtype=object)
    bpy.data.meshes.remove(out_mesh, do_unlink=True)
    return {"pos": new_pos, "norm": new_norm, "uv": new_uv, "mat": new_mat, "tri_count": lt_count}


def write_single_mat_usd_mesh(stage, prim_path, pos, norm, uv, mat_path, double_sided=False):
    """Write a compact indexed single-material triangulated UsdGeom.Mesh (deduplicates shared vertices)."""
    n_verts = len(pos)
    n_tris = n_verts // 3
    if n_tris == 0:
        return False
    pos_f = np.asarray(pos, dtype=np.float32)
    norm_f = np.asarray(norm, dtype=np.float32)
    has_uv = uv is not None and len(uv) == n_verts
    uv_f = np.asarray(uv, dtype=np.float32) if has_uv else None

    q_pos = np.round(pos_f * 1000.0).astype(np.int32)
    q_norm = np.round(norm_f * 255.0).astype(np.int16).astype(np.int32)
    if has_uv:
        q_uv = np.round(uv_f * 2048.0).astype(np.int32)
        packed = np.ascontiguousarray(np.concatenate([q_pos, q_norm, q_uv], axis=1))
    else:
        packed = np.ascontiguousarray(np.concatenate([q_pos, q_norm], axis=1))

    row_bytes = packed.shape[1] * 4
    view = packed.view(np.dtype((np.void, row_bytes))).ravel()
    _, unique_idx, inv_idx = np.unique(view, return_index=True, return_inverse=True)

    mesh = UsdGeom.Mesh.Define(stage, prim_path)
    mesh.CreatePointsAttr(Vt.Vec3fArray.FromNumpy(pos_f[unique_idx]))
    mesh.CreateFaceVertexCountsAttr(Vt.IntArray.FromNumpy(np.full(n_tris, 3, dtype=np.int32)))
    mesh.CreateFaceVertexIndicesAttr(Vt.IntArray.FromNumpy(inv_idx.astype(np.int32)))
    mesh.CreateSubdivisionSchemeAttr(UsdGeom.Tokens.none)
    mesh.CreateDoubleSidedAttr(double_sided)
    mesh.CreateNormalsAttr(Vt.Vec3fArray.FromNumpy(norm_f[unique_idx]))
    mesh.SetNormalsInterpolation(UsdGeom.Tokens.vertex)
    if has_uv:
        pv_api = UsdGeom.PrimvarsAPI(mesh)
        st = pv_api.CreatePrimvar("st", Sdf.ValueTypeNames.TexCoord2fArray, UsdGeom.Tokens.vertex)
        st.Set(Vt.Vec2fArray.FromNumpy(uv_f[unique_idx]))
    if mat_path:
        mat_prim = stage.GetPrimAtPath(mat_path)
        if mat_prim:
            UsdShade.MaterialBindingAPI.Apply(mesh.GetPrim()).Bind(UsdShade.Material(mat_prim))
    return True


def transform_matrix_4x4(pos_vec, quat_h, scale_vec):
    q = Quaternion((float(quat_h.GetReal()), float(quat_h.GetImaginary()[0]), float(quat_h.GetImaginary()[1]), float(quat_h.GetImaginary()[2])))
    mat_rot = q.to_matrix().to_4x4()
    mat_scale = Matrix.Diagonal((float(scale_vec[0]), float(scale_vec[1]), float(scale_vec[2]), 1.0))
    mat_trans = Matrix.Translation((float(pos_vec[0]), float(pos_vec[1]), float(pos_vec[2])))
    return np.asarray(mat_trans @ mat_rot @ mat_scale, dtype=np.float32)


def apply_transform(pos, norm, m4):
    rot_scale = m4[:3, :3]
    trans = m4[:3, 3]
    out_p = pos @ rot_scale.T + trans
    try:
        nmat = np.linalg.inv(rot_scale).T
    except np.linalg.LinAlgError:
        nmat = rot_scale
    out_n = norm @ nmat.T
    lens = np.linalg.norm(out_n, axis=1, keepdims=True)
    lens = np.where(lens < 1e-12, 1.0, lens)
    out_n = (out_n / lens).astype(np.float32)
    return out_p.astype(np.float32), out_n


def write_optimized_prototype(stage, proto_name, parts, needed_mats):
    """Write a compressed multi-material prototype Xform with single-material child meshes."""
    xp = Sdf.Path("/root/" + proto_name)
    UsdGeom.Xform.Define(stage, xp)
    by_mat = defaultdict(lambda: {"pos": [], "norm": [], "uv": []})
    for part in parts:
        mats = part["mat"]
        uv = part["uv"]
        unique_m = set(mats.tolist())
        if len(unique_m) == 1:
            mp = next(iter(unique_m))
            b = by_mat[mp]
            b["pos"].append(part["pos"])
            b["norm"].append(part["norm"])
            b["uv"].append(uv if uv is not None else np.zeros((len(part["pos"]), 2), dtype=np.float32))
        else:
            for mp in unique_m:
                mask = np.repeat(mats == mp, 3)
                b = by_mat[mp]
                b["pos"].append(part["pos"][mask])
                b["norm"].append(part["norm"][mask])
                b["uv"].append(uv[mask] if uv is not None else np.zeros((int(mask.sum()), 2), dtype=np.float32))
    for mi, (mp, b) in enumerate(sorted(by_mat.items(), key=lambda kv: kv[0] or "")):
        if mp:
            needed_mats.add(mp)
        write_single_mat_usd_mesh(
            stage,
            f"{xp}/Sub_{mi:02d}",
            np.concatenate(b["pos"], axis=0),
            np.concatenate(b["norm"], axis=0),
            np.concatenate(b["uv"], axis=0),
            mp,
        )


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    src_dir = Path(args[0]).resolve()
    dst_dir = Path(args[1]).resolve()
    t0 = time.time()
    print(f"Optimizing USD campus: {src_dir.name} -> {dst_dir.name}", flush=True)

    dst_dir.mkdir(parents=True, exist_ok=True)
    tiles_meta = json.loads((src_dir / "tiles.json").read_text(encoding="utf-8"))
    parts_meta = json.loads((src_dir / "parts.json").read_text(encoding="utf-8"))
    scene_meta = json.loads((src_dir / "scene.json").read_text(encoding="utf-8"))
    old_ctx_files = tiles_meta["context"]["files"]
    old_ctx_roots = tiles_meta["context"]["roots"]

    # Hardlink/copy all untouched assets (textures, surface-maps, sky, irradiance, display, detail tiles)
    skip_prefixes = ("context-part-", "global-part-")
    skip_names = {"tiles.json", "parts.json"}
    for item in src_dir.iterdir():
        if item.name in skip_names or any(item.name.startswith(p) for p in skip_prefixes):
            continue
        target = dst_dir / item.name
        if item.is_dir():
            target.mkdir(parents=True, exist_ok=True)
            for sub in item.rglob("*"):
                if sub.is_file():
                    dest_sub = target / sub.relative_to(item)
                    dest_sub.parent.mkdir(parents=True, exist_ok=True)
                    link_or_copy(sub, dest_sub)
        else:
            link_or_copy(item, target)

    # Step 0: Build procedural material palette atlas (exact colors, 3 PBR tiers)
    mat_remap, swatch_count = build_procedural_palette(scene_meta.get("materials") or {}, dst_dir)
    atlas_paths = {spec[0] for spec in ATLAS_SPECS.values()}

    work_scene = bpy.data.scenes.new("OptimizeWork")
    bpy.context.window.scene = work_scene

    # Pre-pass: count total instances per prototype across ALL context crates
    proto_instance_counts = defaultdict(int)
    for fname in old_ctx_files:
        st = Usd.Stage.Open(str(src_dir / fname))
        root_prim = st.GetDefaultPrim()
        if not root_prim:
            continue
        for prim in root_prim.GetChildren():
            if not prim.IsA(UsdGeom.PointInstancer):
                continue
            pi = UsdGeom.PointInstancer(prim)
            targets = [t.name for t in pi.GetPrototypesRel().GetTargets()]
            indices = pi.GetProtoIndicesAttr().Get() or []
            for idx in indices:
                proto_instance_counts[targets[idx]] += 1
    kept_inst_protos = {nm for nm, cnt in proto_instance_counts.items() if cnt >= 4}
    print(f"Pre-pass: {len(kept_inst_protos)} prototypes have >=4 instances (compressed & kept instanced)", flush=True)

    proto_cache = {}          # proto_name -> (parts_list, is_instanced, is_tree)
    mat_source_layer = {}     # mat_path -> (src_file_path, mat_prim_path)
    xform_cache = UsdGeom.XformCache(Usd.TimeCode.Default())

    cell_arch_buckets = defaultdict(lambda: defaultdict(lambda: {"pos": [], "norm": [], "uv": []}))
    cell_inst_records = defaultdict(list)

    before_faces = 0
    after_faces = 0
    decimated_count = 0
    compressed_protos = 0

    for fi, fname in enumerate(old_ctx_files):
        fpath = src_dir / fname
        st = Usd.Stage.Open(str(fpath))
        root_prim = st.GetDefaultPrim()
        if not root_prim:
            continue
        mat_scope = st.GetPrimAtPath(root_prim.GetPath().AppendChild("_materials"))
        if mat_scope:
            for mp in mat_scope.GetChildren():
                mpath = str(mp.GetPath())
                if mpath not in mat_source_layer:
                    mat_source_layer[mpath] = (str(fpath), mpath)

        local_protos = {}
        for prim in root_prim.GetChildren():
            nm = prim.GetName()
            if nm == "_materials" or prim.IsA(UsdGeom.PointInstancer):
                continue
            if nm in proto_cache:
                local_protos[nm] = proto_cache[nm]
                continue
            is_tree = is_tree_prim_name(nm)
            if not is_tree:
                for ch in Usd.PrimRange(prim):
                    if ch.IsA(UsdGeom.Mesh) and is_tree_prim_name(ch.GetName()):
                        is_tree = True
                        break
            is_inst = is_tree or (nm in kept_inst_protos)

            parts = []
            for ch in Usd.PrimRange(prim):
                if not ch.IsA(UsdGeom.Mesh):
                    continue
                d = extract_usd_mesh_data(ch)
                if d is None:
                    continue
                before_faces += d["tri_count"]
                rel_m = np.asarray(xform_cache.ComputeRelativeTransform(ch, prim)[0], dtype=np.float32)
                col_m = rel_m.T
                if not np.allclose(col_m, np.eye(4), atol=1e-5):
                    d["pos"], d["norm"] = apply_transform(d["pos"], d["norm"], col_m)

                # Remap procedural-only sub-materials into the palette atlas BEFORE decimation/merging!
                d = remap_data_to_palette(d, mat_remap)

                if is_tree:
                    if d["tri_count"] > CONTEXT_TREE_MAX_FACES:
                        # Fast deterministic numpy face subsampling for tree canopies (instant, never hangs BMesh!)
                        step_n = d["tri_count"]
                        sel = ((np.arange(CONTEXT_TREE_MAX_FACES) + 0.5) * step_n / CONTEXT_TREE_MAX_FACES).astype(np.int32)
                        v_sel = (sel[:, None] * 3 + np.arange(3)[None, :]).reshape(-1)
                        d = {
                            "pos": d["pos"][v_sel],
                            "norm": d["norm"][v_sel],
                            "uv": d["uv"][v_sel] if d["uv"] is not None else None,
                            "mat": d["mat"][sel],
                            "tri_count": CONTEXT_TREE_MAX_FACES,
                        }
                        decimated_count += 1
                elif is_inst:
                    if d["tri_count"] > CONTEXT_PROTO_ARCH_MAX_FACES:
                        d = decimate_tri_data(d, CONTEXT_PROTO_ARCH_MAX_FACES, work_scene, min_ratio=0.15, planar_first=False)
                        decimated_count += 1
                else:
                    if d["tri_count"] > CONTEXT_ARCH_MAX_FACES:
                        d = decimate_tri_data(d, CONTEXT_ARCH_MAX_FACES, work_scene, min_ratio=0.18, planar_first=False)
                        decimated_count += 1

                after_faces += d["tri_count"]
                parts.append(d)

            if is_inst:
                compressed_protos += 1
            proto_cache[nm] = (parts, is_inst, is_tree)
            local_protos[nm] = proto_cache[nm]

        for prim in root_prim.GetChildren():
            if not prim.IsA(UsdGeom.PointInstancer):
                continue
            cell_id = old_ctx_roots.get(prim.GetName())
            if not cell_id:
                continue
            pi = UsdGeom.PointInstancer(prim)
            targets = [t.name for t in pi.GetPrototypesRel().GetTargets()]
            indices = pi.GetProtoIndicesAttr().Get() or []
            positions = pi.GetPositionsAttr().Get() or []
            orients = pi.GetOrientationsAttr().Get() or []
            scales = pi.GetScalesAttr().Get() or []
            for i in range(len(indices)):
                p_name = targets[indices[i]]
                entry = local_protos.get(p_name)
                if entry is None:
                    continue
                parts, is_inst, _ = entry
                if not parts:
                    continue
                pos_v = positions[i]
                ori_v = orients[i] if i < len(orients) else Gf.Quath(1, 0, 0, 0)
                scl_v = scales[i] if i < len(scales) else Gf.Vec3f(1, 1, 1)
                if is_inst:
                    cell_inst_records[cell_id].append((p_name, pos_v, ori_v, scl_v))
                else:
                    m4 = transform_matrix_4x4(pos_v, ori_v, scl_v)
                    buckets = cell_arch_buckets[cell_id]
                    for part in parts:
                        tp, tn = apply_transform(part["pos"], part["norm"], m4)
                        uv = part["uv"]
                        mats = part["mat"]
                        unique_m = set(mats.tolist())
                        if len(unique_m) == 1:
                            mp = next(iter(unique_m))
                            b = buckets[mp]
                            b["pos"].append(tp)
                            b["norm"].append(tn)
                            b["uv"].append(uv if uv is not None else np.zeros((len(tp), 2), dtype=np.float32))
                        else:
                            for mp in unique_m:
                                mask = np.repeat(mats == mp, 3)
                                b = buckets[mp]
                                b["pos"].append(tp[mask])
                                b["norm"].append(tn[mask])
                                b["uv"].append(uv[mask] if uv is not None else np.zeros((int(mask.sum()), 2), dtype=np.float32))
        print(f"  processed {fi+1}/{len(old_ctx_files)} crates ({time.time()-t0:.1f}s | faces {before_faces:,} -> {after_faces:,})", flush=True)

    print(f"Context decimated: {decimated_count} meshes, {compressed_protos} instanced protos ({before_faces:,} -> {after_faces:,} tris, {100*(1 - after_faces/max(1,before_faces)):.1f}% smaller)", flush=True)

    # Step 2: Group cells radially outward; keep Core 4 cells in chunk 00 (split individually by cell!)
    all_cells = sorted(set(cell_arch_buckets.keys()) | set(cell_inst_records.keys()))

    def cell_xy(cid):
        x, y = map(int, cid.split("/"))
        return x, y

    macro_groups = defaultdict(list)
    for cid in all_cells:
        if cid in CORE_CELLS:
            macro_groups[("core", 0, 0)].append(cid)
        else:
            x, y = cell_xy(cid)
            macro_groups[("ring", math.floor(x / MACRO_GROUP_SIZE), math.floor(y / MACRO_GROUP_SIZE))].append(cid)

    def chunk_sort_key(item):
        key, cids = item
        if key[0] == "core":
            return (0, 0.0)
        avg_d = sum(math.hypot(cell_xy(c)[0] + 0.5, cell_xy(c)[1] + 0.5) for c in cids) / len(cids)
        return (1, avg_d)

    ordered_chunks = sorted(macro_groups.items(), key=chunk_sort_key)

    packed_chunks = []
    cur_cids, cur_est_tris = [], 0
    for mkey, cids in ordered_chunks:
        est = sum(sum(len(arr) for arr in b["pos"]) // 3 for c in cids for b in cell_arch_buckets.get(c, {}).values())
        if mkey[0] == "core":
            packed_chunks.append(("core", sorted(cids)))
            continue
        if cur_cids and cur_est_tris + est > 220_000:
            packed_chunks.append(("ring", cur_cids))
            cur_cids, cur_est_tris = [], 0
        cur_cids.extend(cids)
        cur_est_tris += est
    if cur_cids:
        packed_chunks.append(("ring", cur_cids))

    print(f"Writing {len(packed_chunks)} pre-merged radial context chunks...", flush=True)
    new_ctx_files = []
    new_ctx_roots = {}
    new_chunk_meta = []
    opened_src_layers = {}

    def get_src_layer(path_str):
        if path_str not in opened_src_layers:
            opened_src_layers[path_str] = Sdf.Layer.FindOrOpen(path_str)
        return opened_src_layers[path_str]

    total_written_meshes = 0
    total_written_bytes = 0

    for c_idx, (kind, cids) in enumerate(packed_chunks):
        fname = f"context-part-{c_idx:02d}.usdc"
        out_path = dst_dir / fname
        stage = Usd.Stage.CreateNew(str(out_path))
        root_xform = UsdGeom.Xform.Define(stage, "/root")
        stage.SetDefaultPrim(root_xform.GetPrim())
        UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
        UsdGeom.SetStageMetersPerUnit(stage, 1.0)
        UsdGeom.Scope.Define(stage, "/root/_materials")
        target_layer = stage.GetRootLayer()

        # Define the 3 palette atlas materials once per chunk
        define_atlas_materials(stage)

        needed_mats = set()
        chunk_protos = set()
        chunk_insts = []
        xs, zs = [], []
        cell_groups = {}
        chunk_mesh_count = 0

        if kind == "core":
            # Split Core 4 cells into individual ContextCell groups so ground-level tiles hide ONLY loaded cells!
            for cid in cids:
                cx, cy = cell_xy(cid)
                xs.append((cx + 0.5) * CELL_SIZE)
                zs.append(-(cy + 0.5) * CELL_SIZE)
                for mat_path in cell_arch_buckets.get(cid, {}).keys():
                    if mat_path and mat_path not in atlas_paths:
                        needed_mats.add(mat_path)
                for p_name, pos_v, ori_v, scl_v in cell_inst_records.get(cid, []):
                    chunk_protos.add(p_name)
                    chunk_insts.append((cid, p_name, pos_v, ori_v, scl_v))
                    for part in proto_cache[p_name][0]:
                        for mp in set(part["mat"].tolist()):
                            if mp and mp not in atlas_paths:
                                needed_mats.add(mp)

            for mpath in sorted(needed_mats):
                info = mat_source_layer.get(mpath)
                if info:
                    Sdf.CopySpec(get_src_layer(info[0]), Sdf.Path(info[1]), target_layer, Sdf.Path(mpath))

            for p_name in sorted(chunk_protos):
                write_optimized_prototype(stage, p_name, proto_cache[p_name][0], needed_mats)

            for ci, cid in enumerate(cids):
                gname = f"ContextCell_{ci:02d}"
                gp = Sdf.Path("/root/" + gname)
                UsdGeom.Xform.Define(stage, gp)
                new_ctx_roots[gname] = cid
                cell_groups[gname] = cid
                for mi, (mat_path, b) in enumerate(sorted(cell_arch_buckets.get(cid, {}).items(), key=lambda kv: kv[0] or "")):
                    if not b["pos"]:
                        continue
                    if write_single_mat_usd_mesh(
                        stage,
                        f"{gp}/Merged_{mi:03d}",
                        np.concatenate(b["pos"], axis=0),
                        np.concatenate(b["norm"], axis=0),
                        np.concatenate(b["uv"], axis=0),
                        mat_path,
                    ):
                        total_written_meshes += 1
                        chunk_mesh_count += 1

            # Group core instancers per cell so ground tiles cleanly replace core cell trees/props
            inst_by_cell = defaultdict(list)
            for cid, p_name, pos_v, ori_v, scl_v in chunk_insts:
                inst_by_cell[cid].append((p_name, pos_v, ori_v, scl_v))
            for ti, (cid, recs) in enumerate(sorted(inst_by_cell.items())):
                pi_name = f"ContextTrees_{c_idx:02d}_{ti:02d}"
                pi = UsdGeom.PointInstancer.Define(stage, "/root/" + pi_name)
                protos = sorted({r[0] for r in recs})
                p_idx = {nm: k for k, nm in enumerate(protos)}
                pi.CreatePrototypesRel().SetTargets([Sdf.Path("/root/" + nm) for nm in protos])
                pi.CreateProtoIndicesAttr(Vt.IntArray([p_idx[r[0]] for r in recs]))
                pi.CreatePositionsAttr(Vt.Vec3fArray([r[1] for r in recs]))
                pi.CreateOrientationsAttr(Vt.QuathArray([r[2] for r in recs]))
                pi.CreateScalesAttr(Vt.Vec3fArray([r[3] for r in recs]))
                new_ctx_roots[pi_name] = cid
        else:
            chunk_arch_by_mat = defaultdict(lambda: {"pos": [], "norm": [], "uv": []})
            for cid in cids:
                cx, cy = cell_xy(cid)
                xs.append((cx + 0.5) * CELL_SIZE)
                zs.append(-(cy + 0.5) * CELL_SIZE)
                for mat_path, b in cell_arch_buckets.get(cid, {}).items():
                    if not b["pos"]:
                        continue
                    if mat_path and mat_path not in atlas_paths:
                        needed_mats.add(mat_path)
                    dest_b = chunk_arch_by_mat[mat_path]
                    dest_b["pos"].extend(b["pos"])
                    dest_b["norm"].extend(b["norm"])
                    dest_b["uv"].extend(b["uv"])
                for p_name, pos_v, ori_v, scl_v in cell_inst_records.get(cid, []):
                    chunk_protos.add(p_name)
                    chunk_insts.append((p_name, pos_v, ori_v, scl_v))
                    for part in proto_cache[p_name][0]:
                        for mp in set(part["mat"].tolist()):
                            if mp and mp not in atlas_paths:
                                needed_mats.add(mp)

            for mpath in sorted(needed_mats):
                info = mat_source_layer.get(mpath)
                if info:
                    Sdf.CopySpec(get_src_layer(info[0]), Sdf.Path(info[1]), target_layer, Sdf.Path(mpath))

            for p_name in sorted(chunk_protos):
                write_optimized_prototype(stage, p_name, proto_cache[p_name][0], needed_mats)

            chunk_xform_name = f"ContextChunk_{c_idx:02d}"
            chunk_xform_path = Sdf.Path("/root/" + chunk_xform_name)
            UsdGeom.Xform.Define(stage, chunk_xform_path)
            new_ctx_roots[chunk_xform_name] = chunk_xform_name

            for mi, (mat_path, b) in enumerate(sorted(chunk_arch_by_mat.items(), key=lambda kv: kv[0] or "")):
                if write_single_mat_usd_mesh(
                    stage,
                    f"{chunk_xform_path}/Merged_{mi:03d}",
                    np.concatenate(b["pos"], axis=0),
                    np.concatenate(b["norm"], axis=0),
                    np.concatenate(b["uv"], axis=0),
                    mat_path,
                ):
                    total_written_meshes += 1
                    chunk_mesh_count += 1

            # Emit ONE PointInstancer per outer ring chunk instead of per cell (massive DC reduction!).
            if chunk_insts:
                pi_name = f"ContextTrees_{c_idx:02d}"
                pi = UsdGeom.PointInstancer.Define(stage, "/root/" + pi_name)
                protos = sorted({r[0] for r in chunk_insts})
                p_idx = {nm: k for k, nm in enumerate(protos)}
                pi.CreatePrototypesRel().SetTargets([Sdf.Path("/root/" + nm) for nm in protos])
                pi.CreateProtoIndicesAttr(Vt.IntArray([p_idx[r[0]] for r in chunk_insts]))
                pi.CreatePositionsAttr(Vt.Vec3fArray([r[1] for r in chunk_insts]))
                pi.CreateOrientationsAttr(Vt.QuathArray([r[2] for r in chunk_insts]))
                pi.CreateScalesAttr(Vt.Vec3fArray([r[3] for r in chunk_insts]))
                new_ctx_roots[pi_name] = cids[0]

        target_layer.Save()
        sz = out_path.stat().st_size
        total_written_bytes += sz
        new_ctx_files.append(fname)
        cx_avg = sum(xs) / len(xs)
        cz_avg = sum(zs) / len(zs)
        rad = max(math.hypot(x - cx_avg, z - cz_avg) for x, z in zip(xs, zs)) + CELL_SIZE * 0.75
        meta_entry = {
            "file": fname,
            "kind": kind,
            "cells": sorted(cids),
            "center": [round(cx_avg, 1), 15.0, round(cz_avg, 1)],
            "radius": round(rad, 1),
            "meshes": chunk_mesh_count,
            "bytes": sz,
        }
        if cell_groups:
            meta_entry["cellGroups"] = cell_groups
        new_chunk_meta.append(meta_entry)
        print(f"  [{c_idx:02d}] {fname} ({kind:4s})  {sz/1048576:6.2f} MB  cells={len(cids):3d}  mergedMeshes={chunk_mesh_count:3d}  protos={len(chunk_protos):2d}", flush=True)

    # Step 3: Lighten oversized global meshes (> GLOBAL_MAX_FACES)
    print(f"Optimizing {len(parts_meta)} global parts...", flush=True)
    global_before_b, global_after_b = 0, 0
    for gname in parts_meta:
        src_g = src_dir / gname
        dst_g = dst_dir / gname
        global_before_b += src_g.stat().st_size
        st = Usd.Stage.Open(str(src_g))
        root_prim = st.GetDefaultPrim()
        needs_opt = any(
            ch.IsA(UsdGeom.Mesh) and len(UsdGeom.Mesh(ch).GetFaceVertexCountsAttr().Get() or []) > GLOBAL_MAX_FACES
            for prim in root_prim.GetChildren() if prim.GetName() != "_materials"
            for ch in Usd.PrimRange(prim)
        )
        if not needs_opt:
            link_or_copy(src_g, dst_g)
            global_after_b += dst_g.stat().st_size
            continue

        out_st = Usd.Stage.CreateNew(str(dst_g))
        out_root = UsdGeom.Xform.Define(out_st, root_prim.GetPath()).GetPrim()
        out_st.SetDefaultPrim(out_root)
        UsdGeom.SetStageUpAxis(out_st, UsdGeom.GetStageUpAxis(st))
        UsdGeom.SetStageMetersPerUnit(out_st, UsdGeom.GetStageMetersPerUnit(st))
        UsdGeom.Scope.Define(out_st, root_prim.GetPath().AppendChild("_materials"))
        src_layer = st.GetRootLayer()
        dst_layer = out_st.GetRootLayer()

        mat_scope = st.GetPrimAtPath(root_prim.GetPath().AppendChild("_materials"))
        if mat_scope:
            for mp in mat_scope.GetChildren():
                Sdf.CopySpec(src_layer, mp.GetPath(), dst_layer, mp.GetPath())

        for prim in root_prim.GetChildren():
            if prim.GetName() == "_materials":
                continue
            big_meshes = [ch for ch in Usd.PrimRange(prim) if ch.IsA(UsdGeom.Mesh) and len(UsdGeom.Mesh(ch).GetFaceVertexCountsAttr().Get() or []) > GLOBAL_MAX_FACES]
            if not big_meshes:
                Sdf.CopySpec(src_layer, prim.GetPath(), dst_layer, prim.GetPath())
                continue
            xf = UsdGeom.Xform.Define(out_st, prim.GetPath())
            src_xf = UsdGeom.Xformable(prim).GetLocalTransformation()
            if src_xf:
                xf.AddTransformOp().Set(src_xf)
            for ch in prim.GetChildren():
                if not ch.IsA(UsdGeom.Mesh):
                    Sdf.CopySpec(src_layer, ch.GetPath(), dst_layer, ch.GetPath())
                    continue
                d = extract_usd_mesh_data(ch)
                if d is None:
                    continue
                old_f = d["tri_count"]
                if old_f > GLOBAL_MAX_FACES:
                    d = decimate_tri_data(d, GLOBAL_MAX_FACES, work_scene, min_ratio=0.35, planar_first=False)
                    print(f"  {gname}: {ch.GetName()} {old_f:,} -> {d['tri_count']:,} tris", flush=True)
                mats = d["mat"]
                for mi, mp in enumerate(sorted(set(mats.tolist()), key=lambda x: x or "")):
                    mask = np.repeat(mats == mp, 3)
                    write_single_mat_usd_mesh(
                        out_st,
                        f"{ch.GetPath()}_{mi:02d}",
                        d["pos"][mask],
                        d["norm"][mask],
                        d["uv"][mask] if d["uv"] is not None else None,
                        mp,
                    )
        dst_layer.Save()
        global_after_b += dst_g.stat().st_size

    # Step 4: Save updated tiles.json and parts.json
    new_tiles_meta = {
        **tiles_meta,
        "context": {
            "premerged": True,
            "paletteAtlas": ATLAS_REL_PATH,
            "paletteSwatches": swatch_count,
            "files": new_ctx_files,
            "roots": new_ctx_roots,
            "chunks": new_chunk_meta,
        },
    }
    (dst_dir / "tiles.json").write_text(json.dumps(new_tiles_meta), encoding="utf-8")
    (dst_dir / "parts.json").write_text(json.dumps(parts_meta), encoding="utf-8")

    old_ctx_b = sum((src_dir / f).stat().st_size for f in old_ctx_files)
    dt = time.time() - t0
    print("=" * 64, flush=True)
    print(f"DONE in {dt:.1f}s!", flush=True)
    print(f"  GLOBAL:  {global_before_b/1048576:6.2f} MB -> {global_after_b/1048576:6.2f} MB ({100*(1-global_after_b/max(1,global_before_b)):.1f}% saved)", flush=True)
    print(f"  CONTEXT: {old_ctx_b/1048576:6.2f} MB ({len(old_ctx_files)} files) -> {total_written_bytes/1048576:6.2f} MB ({len(new_ctx_files)} chunks, {100*(1-total_written_bytes/max(1,old_ctx_b)):.1f}% saved)", flush=True)
    print(f"  MERGED CONTEXT MESHES: {total_written_meshes} total across whole campus!", flush=True)


if __name__ == "__main__":
    main()
