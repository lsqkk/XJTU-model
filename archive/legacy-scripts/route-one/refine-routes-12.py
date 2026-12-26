"""
Refine Route 1 (Zhongying College -> Kangqiao E/N -> Wenzhi Rd south -> Wutong West Rd)
and Route 2 (Wutong West Rd west side north -> Zhongsan Building) inside campus-core.blend.

Design rules:
- Zero plastic sheen: high realistic roughness (0.72-0.94 masonry/ground, 0.55-0.68 painted metal/signs,
  0.14-0.22 muted architectural glass with low specular glare).
- Multi-scale procedural weathering: vertical rain streaks, base grime near ground_z, efflorescence,
  subtle micro-bump on all surfaces.
- Authentic Chinese fonts from C:/Windows/Fonts/ (STXINGKA, STZHONGS, STSONG, msyhbd, simhei).
- No seasonal fallen leaves; healthy green foliage and iconic white-washed plane tree trunks.
- Idempotent: rebuilds collections 'Route1 · 仲英康桥与文治路细化' and 'Route2 · 梧桐西道与中三楼细化'.
"""
import os
import math
import random
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

REPO = r"d:\git\lsqkk\兴庆校区模型"
SIGN_DIR = os.path.join(REPO, "engineering", "references", "route12-signs")
SURF_DIR = os.path.join(REPO, "assets", "surfaces", "materials")
PEOPLE_BLEND = os.path.join(REPO, "assets", "people", "people.blend")

FONT_XINGKAI = r"C:\Windows\Fonts\STXINGKA.TTF"
FONT_ZHONGS = r"C:\Windows\Fonts\STZHONGS.TTF"
FONT_SONG = r"C:\Windows\Fonts\STSONG.TTF"
FONT_YAHEI_B = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_SIMHEI = r"C:\Windows\Fonts\simhei.ttf"

COL_R1_NAME = "Route1 · 仲英康桥与文治路细化"
COL_R2_NAME = "Route2 · 梧桐西道与中三楼细化"

rng = random.Random(20261225)


def reset_collection(name):
    old = bpy.data.collections.get(name)
    if old:
        for obj in list(old.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.collections.remove(old)
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def link_obj(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


TERRAIN_OBJ = bpy.data.objects.get("16 校园地面")


def ground_z(x, y):
    """Accurate terrain Z from 16 校园地面, with measured linear slope fallback."""
    if TERRAIN_OBJ is not None:
        origin = Vector((x, y, 50.0))
        direction = Vector((0, 0, -1))
        inv = TERRAIN_OBJ.matrix_world.inverted()
        hit, loc, norm, idx = TERRAIN_OBJ.ray_cast(inv @ origin, inv.to_3x3() @ direction)
        if hit:
            return (TERRAIN_OBJ.matrix_world @ loc).z
    if y <= -160.0:
        return 3.772
    t = min(1.0, max(0.0, (y - (-160.0)) / 500.0))
    return 3.772 * (1.0 - t) + (-4.278) * t


def add_box(name, center, size, mat, col, rot=(0, 0, 0), bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect='EDGES', clamp_overlap=True)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        n = f.normal
        for loop in f.loops:
            co = loop.vert.co
            if abs(n.z) > 0.7:
                loop[uv_layer].uv = (co.x * 0.5, co.y * 0.5)
            elif abs(n.x) > 0.7:
                loop[uv_layer].uv = (co.y * 0.5, co.z * 0.5)
            else:
                loop[uv_layer].uv = (co.x * 0.5, co.z * 0.5)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(center)
    obj.rotation_euler = Euler(rot)
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, col)


def add_cyl(name, center, r_bot, r_top, height, mat, col, segs=16, rot=(0, 0, 0), smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r_bot, radius2=r_top, depth=height)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        f.smooth = smooth
        for loop in f.loops:
            co = loop.vert.co
            ang = math.atan2(co.y, co.x) / (2 * math.pi) + 0.5
            loop[uv_layer].uv = (ang * 2.0, (co.z / max(height, 0.01)) * 2.0)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(center)
    obj.rotation_euler = Euler(rot)
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, col)


def add_sign_plane(name, center, width, height, mat, col, normal_axis='-Y', thickness=0.04):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    if normal_axis in ('-Y', '+Y'):
        bmesh.ops.scale(bm, vec=(width, thickness, height), verts=bm.verts)
    else:
        bmesh.ops.scale(bm, vec=(thickness, width, height), verts=bm.verts)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        n = f.normal
        for loop in f.loops:
            co = loop.vert.co
            if normal_axis == '-Y' and n.y < -0.7:
                loop[uv_layer].uv = ((co.x / width) + 0.5, (co.z / height) + 0.5)
            elif normal_axis == '+Y' and n.y > 0.7:
                loop[uv_layer].uv = (0.5 - (co.x / width), (co.z / height) + 0.5)
            elif normal_axis == '-X' and n.x < -0.7:
                loop[uv_layer].uv = (0.5 - (co.y / width), (co.z / height) + 0.5)
            elif normal_axis == '+X' and n.x > 0.7:
                loop[uv_layer].uv = ((co.y / width) + 0.5, (co.z / height) + 0.5)
            else:
                loop[uv_layer].uv = (0.02, 0.02)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(center)
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, col)


def add_text_3d(name, text_str, font_path, size, extrude, location, rotation, mat, col, align='CENTER'):
    curve = bpy.data.curves.new(name, type='FONT')
    curve.body = text_str
    if os.path.exists(font_path):
        curve.font = bpy.data.fonts.load(font_path, check_existing=True)
    curve.size = size
    curve.extrude = extrude
    curve.bevel_depth = extrude * 0.12
    curve.bevel_resolution = 1
    curve.align_x = align
    curve.align_y = 'CENTER'
    obj = bpy.data.objects.new(name, curve)
    obj.location = Vector(location)
    obj.rotation_euler = Euler(rotation)
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, col)


def load_img(path, colorspace='sRGB'):
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = colorspace
    try:
        img.pack()
    except Exception:
        pass
    return img


def make_weathered_mat(name, base_color, rough_min=0.76, rough_max=0.94, spec=0.22,
                       noise_scale=3.5, rain_streaks=False, base_grime_z=None,
                       bump_strength=0.14, metallic=0.0):
    existing = bpy.data.materials.get(name)
    if existing:
        bpy.data.materials.remove(existing)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Metallic'].default_value = metallic
    if 'Specular IOR Level' in bsdf.inputs:
        bsdf.inputs['Specular IOR Level'].default_value = spec
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    texcoord = nt.nodes.new('ShaderNodeTexCoord')
    noise1 = nt.nodes.new('ShaderNodeTexNoise')
    noise1.inputs['Scale'].default_value = noise_scale
    noise1.inputs['Detail'].default_value = 6.0
    noise1.inputs['Roughness'].default_value = 0.65
    nt.links.new(texcoord.outputs['Object'], noise1.inputs['Vector'])

    mix_col = nt.nodes.new('ShaderNodeMix')
    mix_col.data_type = 'RGBA'
    dark = (base_color[0] * 0.78, base_color[1] * 0.76, base_color[2] * 0.74, 1.0)
    light = (min(1.0, base_color[0] * 1.08), min(1.0, base_color[1] * 1.07), min(1.0, base_color[2] * 1.05), 1.0)
    mix_col.inputs[6].default_value = dark
    mix_col.inputs[7].default_value = light
    nt.links.new(noise1.outputs['Fac'], mix_col.inputs[0])
    cur_col_out = mix_col.outputs[2]

    if rain_streaks:
        mapping = nt.nodes.new('ShaderNodeMapping')
        mapping.inputs['Scale'].default_value = (1.6, 1.6, 0.14)
        nt.links.new(texcoord.outputs['Object'], mapping.inputs['Vector'])
        streak = nt.nodes.new('ShaderNodeTexNoise')
        streak.inputs['Scale'].default_value = 2.8
        streak.inputs['Detail'].default_value = 8.0
        streak.inputs['Roughness'].default_value = 0.72
        nt.links.new(mapping.outputs['Vector'], streak.inputs['Vector'])
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = 0.42
        ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
        ramp.color_ramp.elements[1].position = 0.78
        ramp.color_ramp.elements[1].color = (0.48, 0.48, 0.48, 1.0)
        nt.links.new(streak.outputs['Fac'], ramp.inputs['Fac'])
        mix_st = nt.nodes.new('ShaderNodeMix')
        mix_st.data_type = 'RGBA'
        mix_st.inputs[7].default_value = (base_color[0] * 0.38, base_color[1] * 0.36, base_color[2] * 0.33, 1.0)
        nt.links.new(ramp.outputs['Color'], mix_st.inputs[0])
        nt.links.new(cur_col_out, mix_st.inputs[6])
        cur_col_out = mix_st.outputs[2]

    if base_grime_z is not None:
        geom = nt.nodes.new('ShaderNodeNewGeometry')
        sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(geom.outputs['Position'], sep.inputs['Vector'])
        mr = nt.nodes.new('ShaderNodeMapRange')
        mr.clamp = True
        mr.inputs['From Min'].default_value = base_grime_z
        mr.inputs['From Max'].default_value = base_grime_z + 1.05
        mr.inputs['To Min'].default_value = 0.52
        mr.inputs['To Max'].default_value = 0.0
        nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
        mix_gr = nt.nodes.new('ShaderNodeMix')
        mix_gr.data_type = 'RGBA'
        mix_gr.inputs[7].default_value = (0.08, 0.08, 0.07, 1.0)
        nt.links.new(mr.outputs['Result'], mix_gr.inputs[0])
        nt.links.new(cur_col_out, mix_gr.inputs[6])
        cur_col_out = mix_gr.outputs[2]

    nt.links.new(cur_col_out, bsdf.inputs['Base Color'])

    r_mr = nt.nodes.new('ShaderNodeMapRange')
    r_mr.inputs['From Min'].default_value = 0.25
    r_mr.inputs['From Max'].default_value = 0.75
    r_mr.inputs['To Min'].default_value = rough_min
    r_mr.inputs['To Max'].default_value = rough_max
    nt.links.new(noise1.outputs['Fac'], r_mr.inputs['Value'])
    nt.links.new(r_mr.outputs['Result'], bsdf.inputs['Roughness'])

    if bump_strength > 0:
        bump = nt.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = bump_strength
        bump.inputs['Distance'].default_value = 0.02
        nt.links.new(noise1.outputs['Fac'], bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def make_tex_mat(name, img_path, scale=(1.0, 1.0), rough_min=0.76, rough_max=0.92,
                 spec=0.22, bump_strength=0.18, rain_streaks=False, tint=None, alpha_clip=False):
    existing = bpy.data.materials.get(name)
    if existing:
        bpy.data.materials.remove(existing)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    if 'Specular IOR Level' in bsdf.inputs:
        bsdf.inputs['Specular IOR Level'].default_value = spec
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale[0], scale[1], 1.0)
    nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])

    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = load_img(img_path, 'sRGB')
    nt.links.new(mp.outputs['Vector'], tex.inputs['Vector'])
    col_out = tex.outputs['Color']

    if alpha_clip:
        nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])

    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 4.2
    noise.inputs['Detail'].default_value = 5.0
    nt.links.new(tc.outputs['Object'], noise.inputs['Vector'])

    if rain_streaks:
        mp2 = nt.nodes.new('ShaderNodeMapping')
        mp2.inputs['Scale'].default_value = (1.5, 1.5, 0.14)
        nt.links.new(tc.outputs['Object'], mp2.inputs['Vector'])
        st = nt.nodes.new('ShaderNodeTexNoise')
        st.inputs['Scale'].default_value = 2.6
        st.inputs['Detail'].default_value = 7.0
        nt.links.new(mp2.outputs['Vector'], st.inputs['Vector'])
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = 0.45
        ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
        ramp.color_ramp.elements[1].position = 0.80
        ramp.color_ramp.elements[1].color = (0.42, 0.42, 0.42, 1)
        nt.links.new(st.outputs['Fac'], ramp.inputs['Fac'])
        mx = nt.nodes.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        mx.inputs[7].default_value = (0.09, 0.085, 0.08, 1.0)
        nt.links.new(ramp.outputs['Color'], mx.inputs[0])
        nt.links.new(col_out, mx.inputs[6])
        col_out = mx.outputs[2]

    if tint is not None:
        mt = nt.nodes.new('ShaderNodeMix')
        mt.data_type = 'RGBA'
        mt.blend_type = 'MULTIPLY'
        mt.inputs[0].default_value = 0.6
        mt.inputs[7].default_value = (tint[0], tint[1], tint[2], 1.0)
        nt.links.new(col_out, mt.inputs[6])
        col_out = mt.outputs[2]

    nt.links.new(col_out, bsdf.inputs['Base Color'])

    rm = nt.nodes.new('ShaderNodeMapRange')
    rm.inputs['From Min'].default_value = 0.25
    rm.inputs['From Max'].default_value = 0.75
    rm.inputs['To Min'].default_value = rough_min
    rm.inputs['To Max'].default_value = rough_max
    nt.links.new(noise.outputs['Fac'], rm.inputs['Value'])
    nt.links.new(rm.outputs['Result'], bsdf.inputs['Roughness'])

    if bump_strength > 0:
        bump = nt.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = bump_strength
        bump.inputs['Distance'].default_value = 0.018
        nt.links.new(tex.outputs['Color'], bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def make_glass_mat(name, tint=(0.14, 0.19, 0.21), roughness=0.14):
    existing = bpy.data.materials.get(name)
    if existing:
        bpy.data.materials.remove(existing)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Base Color'].default_value = (*tint, 1.0)
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = 0.08
    if 'Specular IOR Level' in bsdf.inputs:
        bsdf.inputs['Specular IOR Level'].default_value = 0.42
    if 'Coat Weight' in bsdf.inputs:
        bsdf.inputs['Coat Weight'].default_value = 0.0
    return mat


def make_bark_whitewash_mat(name):
    existing = bpy.data.materials.get(name)
    if existing:
        bpy.data.materials.remove(existing)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    if 'Specular IOR Level' in bsdf.inputs:
        bsdf.inputs['Specular IOR Level'].default_value = 0.16
    bsdf.inputs['Roughness'].default_value = 0.92
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs['Vector'])

    noise_bark = nt.nodes.new('ShaderNodeTexNoise')
    noise_bark.inputs['Scale'].default_value = 6.5
    noise_bark.inputs['Detail'].default_value = 8.0
    noise_bark.inputs['Roughness'].default_value = 0.72
    nt.links.new(tc.outputs['Object'], noise_bark.inputs['Vector'])

    ramp_b = nt.nodes.new('ShaderNodeValToRGB')
    ramp_b.color_ramp.elements[0].position = 0.30
    ramp_b.color_ramp.elements[0].color = (0.19, 0.18, 0.14, 1.0)
    e1 = ramp_b.color_ramp.elements.new(0.58)
    e1.color = (0.36, 0.33, 0.25, 1.0)
    ramp_b.color_ramp.elements[2].position = 0.80
    ramp_b.color_ramp.elements[2].color = (0.50, 0.46, 0.36, 1.0)
    nt.links.new(noise_bark.outputs['Fac'], ramp_b.inputs['Fac'])

    math_add = nt.nodes.new('ShaderNodeMath')
    math_add.operation = 'ADD'
    nt.links.new(sep.outputs['Z'], math_add.inputs[0])
    math_mul = nt.nodes.new('ShaderNodeMath')
    math_mul.operation = 'MULTIPLY'
    math_mul.inputs[1].default_value = 0.03
    nt.links.new(noise_bark.outputs['Fac'], math_mul.inputs[0])
    nt.links.new(math_mul.outputs['Value'], math_add.inputs[1])

    ramp_w = nt.nodes.new('ShaderNodeValToRGB')
    ramp_w.color_ramp.elements[0].position = 0.115
    ramp_w.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    ramp_w.color_ramp.elements[1].position = 0.132
    ramp_w.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(math_add.outputs['Value'], ramp_w.inputs['Fac'])

    mix_col = nt.nodes.new('ShaderNodeMix')
    mix_col.data_type = 'RGBA'
    mix_col.inputs[7].default_value = (0.76, 0.75, 0.72, 1.0)
    nt.links.new(ramp_w.outputs['Color'], mix_col.inputs[0])
    nt.links.new(ramp_b.outputs['Color'], mix_col.inputs[6])
    nt.links.new(mix_col.outputs[2], bsdf.inputs['Base Color'])

    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.25
    bump.inputs['Distance'].default_value = 0.02
    nt.links.new(noise_bark.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def make_foliage_mat(name, base_col=(0.14, 0.24, 0.09)):
    existing = bpy.data.materials.get(name)
    if existing:
        bpy.data.materials.remove(existing)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Roughness'].default_value = 0.66
    if 'Specular IOR Level' in bsdf.inputs:
        bsdf.inputs['Specular IOR Level'].default_value = 0.22
    if 'Subsurface Weight' in bsdf.inputs:
        bsdf.inputs['Subsurface Weight'].default_value = 0.18
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    tc = nt.nodes.new('ShaderNodeTexCoord')
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = 2.4
    n.inputs['Detail'].default_value = 5.0
    nt.links.new(tc.outputs['Object'], n.inputs['Vector'])

    mx = nt.nodes.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    mx.inputs[6].default_value = (base_col[0] * 0.72, base_col[1] * 0.74, base_col[2] * 0.68, 1.0)
    mx.inputs[7].default_value = (base_col[0] * 1.25, base_col[1] * 1.22, base_col[2] * 1.05, 1.0)
    nt.links.new(n.outputs['Fac'], mx.inputs[0])
    nt.links.new(mx.outputs[2], bsdf.inputs['Base Color'])
    return mat


M = {
    "red_brick_walk": make_tex_mat("R12_RedBrickSidewalk", os.path.join(SIGN_DIR, "red_brick_sidewalk.png"),
                                   scale=(0.9, 0.9), rough_min=0.80, rough_max=0.94, spec=0.18, bump_strength=0.22),
    "grey_brick":     make_tex_mat("R12_GreyBrickWall", os.path.join(SIGN_DIR, "xjtu_grey_brick.png"),
                                   scale=(0.55, 0.55), rough_min=0.78, rough_max=0.93, spec=0.20, bump_strength=0.20, rain_streaks=True),
    "mosaic_light":   make_tex_mat("R12_ZhongyingMosaic", os.path.join(SIGN_DIR, "zhongying_mosaic.png"),
                                   scale=(1.2, 1.2), rough_min=0.66, rough_max=0.82, spec=0.24, bump_strength=0.12, rain_streaks=True),
    "mosaic_dark":    make_tex_mat("R12_ZhongyingMosaicDark", os.path.join(SIGN_DIR, "zhongying_mosaic.png"),
                                   scale=(1.2, 1.2), rough_min=0.68, rough_max=0.84, spec=0.22, bump_strength=0.12, tint=(0.55, 0.56, 0.58)),
    "kangqiao_stone": make_weathered_mat("R12_KangqiaoStone", (0.36, 0.31, 0.26), rough_min=0.76, rough_max=0.92,
                                         spec=0.22, noise_scale=1.8, rain_streaks=True, base_grime_z=3.8, bump_strength=0.16),
    "ashlar_base":    make_weathered_mat("R12_AshlarGreenGrey", (0.27, 0.29, 0.26), rough_min=0.78, rough_max=0.94,
                                         spec=0.20, noise_scale=3.8, rain_streaks=True, base_grime_z=3.8, bump_strength=0.24),
    "granite_curb":   make_weathered_mat("R12_GraniteCurb", (0.42, 0.41, 0.39), rough_min=0.76, rough_max=0.92,
                                         spec=0.24, noise_scale=4.5, bump_strength=0.18),
    "tactile_strip":  make_weathered_mat("R12_TactileGrey", (0.38, 0.38, 0.37), rough_min=0.80, rough_max=0.92,
                                         spec=0.20, noise_scale=8.0, bump_strength=0.22),
    "concrete_cream": make_weathered_mat("R12_ConcreteCream", (0.58, 0.53, 0.46), rough_min=0.78, rough_max=0.93,
                                         spec=0.20, noise_scale=2.2, rain_streaks=True, bump_strength=0.14),
    "concrete_grey":  make_weathered_mat("R12_ConcreteGrey", (0.48, 0.47, 0.44), rough_min=0.78, rough_max=0.93,
                                         spec=0.22, noise_scale=2.5, rain_streaks=True, bump_strength=0.14),
    "plaster_teal":   make_weathered_mat("R12_PortalTeal", (0.29, 0.38, 0.39), rough_min=0.74, rough_max=0.88,
                                         spec=0.22, noise_scale=2.8, bump_strength=0.10),
    "mba_terracotta": make_weathered_mat("R12_MBATerracotta", (0.36, 0.16, 0.14), rough_min=0.74, rough_max=0.90,
                                         spec=0.22, noise_scale=2.6, rain_streaks=True, bump_strength=0.12),
    "window_red":     make_weathered_mat("R12_WindowRedFrame", (0.28, 0.08, 0.08), rough_min=0.52, rough_max=0.68,
                                         spec=0.30, noise_scale=6.0, bump_strength=0.05),
    "metal_dark":     make_weathered_mat("R12_MetalDark", (0.14, 0.14, 0.15), rough_min=0.48, rough_max=0.64,
                                         spec=0.32, metallic=0.65, noise_scale=5.0, bump_strength=0.04),
    "steel_galv":     make_weathered_mat("R12_SteelGalv", (0.50, 0.51, 0.53), rough_min=0.44, rough_max=0.60,
                                         spec=0.35, metallic=0.72, noise_scale=6.0, bump_strength=0.05),
    "canopy_yellow":  make_weathered_mat("R12_ZhongyingYellow", (0.64, 0.43, 0.09), rough_min=0.54, rough_max=0.70,
                                         spec=0.28, noise_scale=2.8, bump_strength=0.06),
    "bollard_yellow": make_weathered_mat("R12_BollardYellow", (0.68, 0.50, 0.10), rough_min=0.60, rough_max=0.78,
                                         spec=0.26, noise_scale=5.0, bump_strength=0.08),
    "path_red":       make_weathered_mat("R12_WutongRedPath", (0.42, 0.18, 0.16), rough_min=0.80, rough_max=0.93,
                                         spec=0.18, noise_scale=5.5, bump_strength=0.16),
    "path_yellow":    make_weathered_mat("R12_WutongYellowLine", (0.68, 0.54, 0.10), rough_min=0.76, rough_max=0.90,
                                         spec=0.20, noise_scale=6.5, bump_strength=0.10),
    "tile_grey":      make_weathered_mat("R12_SidewalkTileGrey", (0.46, 0.45, 0.43), rough_min=0.78, rough_max=0.92,
                                         spec=0.20, noise_scale=4.2, bump_strength=0.16),
    "bin_brown":      make_weathered_mat("R12_TrashBinBrown", (0.16, 0.11, 0.09), rough_min=0.56, rough_max=0.72,
                                         spec=0.30, metallic=0.25, noise_scale=4.0, bump_strength=0.08),
    "hydrant_red":    make_weathered_mat("R12_HydrantRed", (0.50, 0.09, 0.08), rough_min=0.46, rough_max=0.62,
                                         spec=0.34, metallic=0.35, noise_scale=5.0, bump_strength=0.06),
    "statue_white":   make_weathered_mat("R12_StatueStoneWhite", (0.66, 0.65, 0.62), rough_min=0.74, rough_max=0.90,
                                         spec=0.22, noise_scale=4.0, rain_streaks=True, bump_strength=0.12),
    "text_gold":      make_weathered_mat("R12_TextGoldMatte", (0.66, 0.50, 0.22), rough_min=0.40, rough_max=0.56,
                                         spec=0.38, metallic=0.78, noise_scale=8.0, bump_strength=0.03),
    "text_white":     make_weathered_mat("R12_TextWhiteMatte", (0.82, 0.81, 0.78), rough_min=0.46, rough_max=0.60,
                                         spec=0.30, bump_strength=0.02),
    "text_dark":      make_weathered_mat("R12_TextDarkMatte", (0.10, 0.10, 0.11), rough_min=0.46, rough_max=0.60,
                                         spec=0.30, bump_strength=0.02),
    "boc_red":        make_weathered_mat("R12_BOCRed", (0.48, 0.08, 0.12), rough_min=0.46, rough_max=0.62,
                                         spec=0.34, metallic=0.15, bump_strength=0.03),
    "glass_muted":    make_glass_mat("R12_GlassMuted", tint=(0.12, 0.16, 0.18), roughness=0.14),
    "glass_green":    make_glass_mat("R12_GlassGreenAtrium", tint=(0.11, 0.22, 0.17), roughness=0.16),
    "bark_ww":        make_bark_whitewash_mat("R12_PlaneBarkWhitewash"),
    "foliage_plane":  make_foliage_mat("R12_PlaneCanopyGreen", (0.15, 0.26, 0.10)),
    "foliage_pine":   make_foliage_mat("R12_PineGreen", (0.09, 0.17, 0.08)),
    "foliage_shrub":  make_foliage_mat("R12_ShrubGreen", (0.12, 0.23, 0.09)),
    "lawn":           make_tex_mat("R12_LawnGrass", os.path.join(SURF_DIR, "grass_ground", "grass_ground_diff_1k.jpg"),
                                   scale=(0.8, 0.8), rough_min=0.84, rough_max=0.96, spec=0.14, bump_strength=0.22),
    "bike_yellow":    make_weathered_mat("R12_BikeYellow", (0.72, 0.56, 0.09), rough_min=0.44, rough_max=0.60, spec=0.34, metallic=0.25),
    "bike_blue":      make_weathered_mat("R12_BikeBlue", (0.10, 0.36, 0.62), rough_min=0.44, rough_max=0.60, spec=0.34, metallic=0.25),
    "tire_rubber":    make_weathered_mat("R12_TireRubber", (0.07, 0.07, 0.075), rough_min=0.80, rough_max=0.94, spec=0.16, bump_strength=0.10),
    "car_white":      make_weathered_mat("R12_CarWhite", (0.74, 0.74, 0.72), rough_min=0.34, rough_max=0.46, spec=0.40, metallic=0.20, bump_strength=0.01),
    "car_dark":       make_weathered_mat("R12_CarDarkGrey", (0.16, 0.17, 0.19), rough_min=0.32, rough_max=0.44, spec=0.42, metallic=0.55, bump_strength=0.01),
    "car_orange":     make_weathered_mat("R12_CarOrange", (0.64, 0.25, 0.09), rough_min=0.34, rough_max=0.46, spec=0.40, metallic=0.28, bump_strength=0.01),
    "wood_door":      make_weathered_mat("R12_WoodDoorDark", (0.18, 0.09, 0.07), rough_min=0.56, rough_max=0.72, spec=0.28, bump_strength=0.08),
    "sign_no_park":   make_tex_mat("R12_SignNoPark", os.path.join(SIGN_DIR, "kangqiao_no_parking.png"), rough_min=0.48, rough_max=0.62, spec=0.28, bump_strength=0.02),
    "sign_zhongsan":  make_tex_mat("R12_SignZhongsanBlue", os.path.join(SIGN_DIR, "zhongsan_blue_plaque.png"), rough_min=0.36, rough_max=0.48, spec=0.34, bump_strength=0.01),
    "sign_inst":      make_tex_mat("R12_SignInstScience", os.path.join(SIGN_DIR, "instrument_science_plaque.png"), rough_min=0.46, rough_max=0.60, spec=0.28, bump_strength=0.02),
    "sign_inst_gold": make_tex_mat("R12_SignInstGold", os.path.join(SIGN_DIR, "instrument_gold_plaque.png"), rough_min=0.38, rough_max=0.52, spec=0.36, bump_strength=0.02),
    "sign_30":        make_tex_mat("R12_Sign30", os.path.join(SIGN_DIR, "sign_speed_30.png"), rough_min=0.46, rough_max=0.58, spec=0.30, bump_strength=0.01, alpha_clip=True),
    "sign_right":     make_tex_mat("R12_SignKeepRight", os.path.join(SIGN_DIR, "sign_keep_right.png"), rough_min=0.46, rough_max=0.58, spec=0.30, bump_strength=0.01, alpha_clip=True),
    "sign_cyber":     make_tex_mat("R12_SignCyber", os.path.join(SIGN_DIR, "plaque_cyber_science.png"), rough_min=0.36, rough_max=0.48, spec=0.36, bump_strength=0.02),
    "relief_stone":   make_tex_mat("R12_StoneReliefPanel", os.path.join(SIGN_DIR, "stone_relief_panel.png"), rough_min=0.76, rough_max=0.92, spec=0.22, bump_strength=0.38),
    "cabinet_white":  make_weathered_mat("R12_CabinetWhite", (0.72, 0.72, 0.70), rough_min=0.54, rough_max=0.68, spec=0.28, metallic=0.2, bump_strength=0.04),
}


def make_plane_tree(name, x, y, col, height=11.5, seed=0):
    r = random.Random(seed)
    gz = ground_z(x, y)
    bm = bmesh.new()

    def add_branch_seg(p0, p1, r0, r1, segs=8):
        vec = p1 - p0
        length = vec.length
        if length < 0.05:
            return
        quat = Vector((0, 0, 1)).rotation_difference(vec.normalized())
        mat_x = Matrix.Translation((p0 + p1) * 0.5) @ quat.to_matrix().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r0, radius2=r1, depth=length, matrix=mat_x)

    lean_x = r.uniform(-0.35, 0.35)
    lean_y = r.uniform(-0.35, 0.35)
    trunk_r = r.uniform(0.32, 0.44)
    p0 = Vector((0, 0, -0.08))
    p1 = Vector((lean_x * 0.4, lean_y * 0.4, height * 0.16))
    p2 = Vector((lean_x, lean_y, height * 0.33))
    add_branch_seg(p0, p1, trunk_r * 1.18, trunk_r * 0.94, segs=10)
    add_branch_seg(p1, p2, trunk_r * 0.94, trunk_r * 0.80, segs=10)

    crown_pts = []
    n_boughs = r.randint(3, 4)
    base_ang = r.uniform(0, 2 * math.pi)
    for i in range(n_boughs):
        ang = base_ang + i * (2 * math.pi / n_boughs) + r.uniform(-0.35, 0.35)
        spread = r.uniform(1.8, 3.0)
        b_top = Vector((p2.x + math.cos(ang) * spread, p2.y + math.sin(ang) * spread, height * r.uniform(0.62, 0.78)))
        add_branch_seg(p2, b_top, trunk_r * 0.52, trunk_r * 0.24, segs=7)
        crown_pts.append((b_top, r.uniform(1.5, 2.2)))
        for _ in range(2):
            ang2 = ang + r.uniform(-0.7, 0.7)
            sp2 = r.uniform(1.3, 2.3)
            s_top = Vector((b_top.x + math.cos(ang2) * sp2, b_top.y + math.sin(ang2) * sp2, b_top.z + r.uniform(1.2, 2.4)))
            add_branch_seg(b_top, s_top, trunk_r * 0.22, trunk_r * 0.08, segs=6)
            crown_pts.append((s_top, r.uniform(1.2, 1.9)))

    for f in bm.faces:
        f.smooth = True
    t_mesh = bpy.data.meshes.new(name + "_trunk")
    bm.to_mesh(t_mesh)
    bm.free()
    t_obj = bpy.data.objects.new(name + "_trunk", t_mesh)
    t_obj.location = Vector((x, y, gz))
    t_obj.data.materials.append(M["bark_ww"])
    link_obj(t_obj, col)

    bm_l = bmesh.new()
    for center, rad in crown_pts:
        for _ in range(5):
            off = Vector((r.uniform(-rad * 0.65, rad * 0.65), r.uniform(-rad * 0.65, rad * 0.65), r.uniform(-rad * 0.35, rad * 0.45)))
            sub_r = rad * r.uniform(0.32, 0.56)
            mx = Matrix.Translation(center + off) @ Matrix.Diagonal((r.uniform(1.0, 1.35), r.uniform(1.0, 1.35), r.uniform(0.55, 0.85), 1.0))
            ret = bmesh.ops.create_icosphere(bm_l, subdivisions=2, radius=sub_r, matrix=mx)
            for v in ret["verts"]:
                v.co += Vector((r.uniform(-0.14, 0.14), r.uniform(-0.14, 0.14), r.uniform(-0.10, 0.10)))
    for f in bm_l.faces:
        f.smooth = True
    l_mesh = bpy.data.meshes.new(name + "_canopy")
    bm_l.to_mesh(l_mesh)
    bm_l.free()
    l_obj = bpy.data.objects.new(name + "_canopy", l_mesh)
    l_obj.location = Vector((x, y, gz))
    l_obj.data.materials.append(M["foliage_plane"])
    link_obj(l_obj, col)


def make_pine_tree(name, x, y, col, height=7.2, seed=0):
    r = random.Random(seed)
    gz = ground_z(x, y)
    add_cyl(name + "_trunk", (x, y, gz + height * 0.35), 0.18, 0.08, height * 0.72, M["bark_ww"], col, segs=8)
    bm = bmesh.new()
    tiers = 6
    for i in range(tiers):
        frac = i / max(1, tiers - 1)
        tz = height * (0.28 + frac * 0.64)
        rad = (1.9 - frac * 1.15) * r.uniform(0.88, 1.12)
        h = 1.45 - frac * 0.35
        ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=rad, radius2=rad * 0.18, depth=h,
                                    matrix=Matrix.Translation((r.uniform(-0.08, 0.08), r.uniform(-0.08, 0.08), tz)))
        for v in ret["verts"]:
            v.co += Vector((r.uniform(-0.12, 0.12), r.uniform(-0.12, 0.12), r.uniform(-0.08, 0.08)))
    for f in bm.faces:
        f.smooth = True
    m = bpy.data.meshes.new(name + "_needles")
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name + "_needles", m)
    o.location = Vector((x, y, gz))
    o.data.materials.append(M["foliage_pine"])
    link_obj(o, col)


def make_trash_bin(name, x, y, yaw, col):
    gz = ground_z(x, y)
    add_box(name + "_body", (x, y, gz + 0.44), (0.88, 0.42, 0.84), M["bin_brown"], col, rot=(0, 0, yaw), bevel=0.02)
    add_box(name + "_cap", (x, y, gz + 0.90), (0.94, 0.46, 0.10), M["bin_brown"], col, rot=(0, 0, yaw), bevel=0.015)
    add_box(name + "_rim", (x, y, gz + 0.96), (0.86, 0.36, 0.03), M["steel_galv"], col, rot=(0, 0, yaw))
    add_box(name + "_base", (x, y, gz + 0.03), (0.92, 0.45, 0.06), M["metal_dark"], col, rot=(0, 0, yaw))


def make_shared_bike(name, x, y, yaw, mat_frame, col):
    gz = ground_z(x, y)
    c, s = math.cos(yaw), math.sin(yaw)

    def wp(lx, ly, lz):
        return (x + lx * c - ly * s, y + lx * s + ly * c, gz + lz)

    for dx in (-0.52, 0.52):
        add_cyl(f"{name}_w{dx:.1f}", wp(dx, 0, 0.33), 0.32, 0.32, 0.055, M["tire_rubber"], col, segs=16, rot=(math.pi / 2, 0, yaw))
    add_box(name + "_frame", wp(0, 0, 0.60), (0.96, 0.06, 0.08), mat_frame, col, rot=(0, 0, yaw), bevel=0.01)
    add_box(name + "_seatp", wp(-0.18, 0, 0.78), (0.05, 0.05, 0.36), M["metal_dark"], col, rot=(0, 0, yaw))
    add_box(name + "_seat", wp(-0.20, 0, 0.96), (0.24, 0.14, 0.06), M["tire_rubber"], col, rot=(0, 0, yaw), bevel=0.015)
    add_box(name + "_stem", wp(0.42, 0, 0.78), (0.05, 0.05, 0.42), M["steel_galv"], col, rot=(0, 0, yaw))
    add_box(name + "_bar", wp(0.42, 0, 0.98), (0.06, 0.52, 0.04), M["metal_dark"], col, rot=(0, 0, yaw))
    add_box(name + "_basket", wp(0.56, 0, 0.80), (0.22, 0.28, 0.22), mat_frame, col, rot=(0, 0, yaw), bevel=0.01)


def make_sedan(name, x, y, yaw, mat_paint, col):
    gz = ground_z(x, y)
    c, s = math.cos(yaw), math.sin(yaw)

    def wp(lx, ly, lz):
        return (x + lx * c - ly * s, y + lx * s + ly * c, gz + lz)

    add_box(name + "_lower", wp(0, 0, 0.66), (4.45, 1.80, 0.74), mat_paint, col, rot=(0, 0, yaw), bevel=0.08)
    add_box(name + "_cabin", wp(-0.18, 0, 1.22), (2.25, 1.56, 0.52), mat_paint, col, rot=(0, 0, yaw), bevel=0.09)
    add_box(name + "_glass", wp(-0.18, 0, 1.20), (2.30, 1.59, 0.36), M["glass_muted"], col, rot=(0, 0, yaw), bevel=0.04)
    for wx in (-1.34, 1.34):
        for wy in (-0.86, 0.86):
            add_cyl(f"{name}_t", wp(wx, wy, 0.33), 0.33, 0.33, 0.22, M["tire_rubber"], col, segs=16, rot=(math.pi / 2, 0, yaw))
            add_cyl(f"{name}_r", wp(wx, wy, 0.33), 0.20, 0.20, 0.23, M["steel_galv"], col, segs=12, rot=(math.pi / 2, 0, yaw))


def make_ac_unit(name, x, y, z, yaw, col):
    add_box(name + "_box", (x, y, z), (0.82, 0.32, 0.58), M["cabinet_white"], col, rot=(0, 0, yaw), bevel=0.015)
    add_cyl(name + "_fan", (x, y - 0.16 * math.cos(yaw), z), 0.20, 0.20, 0.04, M["metal_dark"], col, segs=16, rot=(math.pi / 2, 0, yaw))


def make_recessed_window(name, x, y, z, width, height, normal_axis, col):
    frame_d = 0.14
    if normal_axis in ('-Y', '+Y'):
        sign = -1 if normal_axis == '-Y' else 1
        add_box(name + "_g", (x, y + sign * 0.01, z), (width, 0.06, height), M["glass_muted"], col)
        add_box(name + "_ft", (x, y + sign * 0.06, z + height / 2), (width + 0.08, frame_d, 0.08), M["window_red"], col)
        add_box(name + "_fb", (x, y + sign * 0.06, z - height / 2), (width + 0.08, frame_d, 0.08), M["window_red"], col)
        add_box(name + "_fl", (x - width / 2, y + sign * 0.06, z), (0.08, frame_d, height + 0.08), M["window_red"], col)
        add_box(name + "_fr", (x + width / 2, y + sign * 0.06, z), (0.08, frame_d, height + 0.08), M["window_red"], col)
        add_box(name + "_mv", (x, y + sign * 0.05, z), (0.05, 0.08, height), M["window_red"], col)
        add_box(name + "_mh", (x, y + sign * 0.05, z + height * 0.18), (width, 0.08, 0.05), M["window_red"], col)
        add_box(name + "_sill", (x, y + sign * 0.12, z - height / 2 - 0.09), (width + 0.26, 0.24, 0.10), M["concrete_grey"], col, bevel=0.01)
        add_box(name + "_lint", (x, y + sign * 0.08, z + height / 2 + 0.11), (width + 0.28, 0.18, 0.16), M["concrete_grey"], col, bevel=0.01)
    else:
        sign = -1 if normal_axis == '-X' else 1
        add_box(name + "_g", (x + sign * 0.01, y, z), (0.06, width, height), M["glass_muted"], col)
        add_box(name + "_ft", (x + sign * 0.06, y, z + height / 2), (frame_d, width + 0.08, 0.08), M["window_red"], col)
        add_box(name + "_fb", (x + sign * 0.06, y, z - height / 2), (frame_d, width + 0.08, 0.08), M["window_red"], col)
        add_box(name + "_fl", (x + sign * 0.06, y - width / 2, z), (frame_d, 0.08, height + 0.08), M["window_red"], col)
        add_box(name + "_fr", (x + sign * 0.06, y + width / 2, z), (frame_d, 0.08, height + 0.08), M["window_red"], col)
        add_box(name + "_mv", (x + sign * 0.05, y, z), (0.08, 0.05, height), M["window_red"], col)
        add_box(name + "_mh", (x + sign * 0.05, y, z + height * 0.18), (0.08, width, 0.05), M["window_red"], col)
        add_box(name + "_sill", (x + sign * 0.12, y, z - height / 2 - 0.09), (0.24, width + 0.26, 0.10), M["concrete_grey"], col, bevel=0.01)
        add_box(name + "_lint", (x + sign * 0.08, y, z + height / 2 + 0.11), (0.18, width + 0.28, 0.16), M["concrete_grey"], col, bevel=0.01)


def load_cc0_people(col, placements):
    if not os.path.exists(PEOPLE_BLEND):
        return
    with bpy.data.libraries.load(PEOPLE_BLEND, link=False) as (data_from, data_to):
        want = [n for n in data_from.objects if any(k in n.lower() for k in ('walking', 'student', 'chinese', 'woman', 'man'))]
        data_to.objects = want[:8]
    protos = [o for o in data_to.objects if o is not None and o.type == 'MESH']
    if not protos:
        return
    for i, (px, py, yaw) in enumerate(placements):
        src = protos[i % len(protos)]
        inst = bpy.data.objects.new(f"R12_Pedestrian_{i:02d}", src.data)
        gz = ground_z(px, py)
        inst.location = Vector((px, py, gz))
        inst.rotation_euler = Euler((0, 0, yaw))
        dims = src.dimensions
        if dims.z > 0.2:
            sc = 1.68 / dims.z
            inst.scale = (sc, sc, sc)
        for mat in inst.data.materials:
            if mat and mat.use_nodes:
                for nd in mat.node_tree.nodes:
                    if nd.type == 'BSDF_PRINCIPLED':
                        nd.inputs['Roughness'].default_value = max(0.72, nd.inputs['Roughness'].default_value)
                        if 'Specular IOR Level' in nd.inputs:
                            nd.inputs['Specular IOR Level'].default_value = 0.22
        link_obj(inst, col)


# ===========================================================================
# BUILD ROUTE 1
# ===========================================================================
col1 = reset_collection(COL_R1_NAME)
print("Building", COL_R1_NAME)

zy_x, zy_y = 266.0, -185.6
zy_gz = ground_z(zy_x, zy_y)
add_cyl("ZY_CurvedBay", (zy_x, zy_y + 1.2, zy_gz + 13.0), 4.8, 4.8, 26.0, M["mosaic_light"], col1, segs=24)
add_cyl("ZY_StairTower", (zy_x - 6.6, zy_y + 1.8, zy_gz + 13.5), 2.1, 2.1, 27.0, M["glass_muted"], col1, segs=20)
for fl in range(7):
    fz = zy_gz + 4.4 + fl * 3.55
    add_cyl(f"ZY_TowerBand_{fl}", (zy_x - 6.6, zy_y + 1.8, fz), 2.18, 2.18, 0.55, M["mosaic_dark"], col1, segs=20)
    add_cyl(f"ZY_RibbonWin_{fl}", (zy_x, zy_y + 1.15, fz + 0.9), 4.86, 4.86, 1.45, M["glass_muted"], col1, segs=24)
    add_cyl(f"ZY_Spandrel_{fl}", (zy_x, zy_y + 1.18, fz - 0.15), 4.89, 4.89, 0.62, M["mosaic_dark"], col1, segs=24)
add_cyl("ZY_Canopy", (zy_x, zy_y + 0.4, zy_gz + 4.35), 5.6, 5.6, 1.55, M["canopy_yellow"], col1, segs=24)
add_box("ZY_CanopyTrim", (zy_x, zy_y - 5.1, zy_gz + 3.55), (8.6, 0.28, 0.18), M["metal_dark"], col1)
add_box("ZY_DoorGlass", (zy_x, zy_y - 3.6, zy_gz + 1.8), (6.4, 0.16, 3.6), M["glass_muted"], col1)
add_text_3d("ZY_Sign_XJTU", "西安交通大学", FONT_XINGKAI, 0.72, 0.06,
            (zy_x - 2.35, zy_y - 5.26, zy_gz + 4.38), (math.pi / 2, 0, 0), M["text_dark"], col1)
add_box("ZY_Emblem_1", (zy_x - 0.05, zy_y - 5.24, zy_gz + 4.38), (0.85, 0.08, 0.24), M["mba_terracotta"], col1, rot=(0, math.pi / 4, 0))
add_box("ZY_Emblem_2", (zy_x - 0.05, zy_y - 5.24, zy_gz + 4.38), (0.85, 0.08, 0.24), M["mba_terracotta"], col1, rot=(0, -math.pi / 4, 0))
add_text_3d("ZY_Sign_Name", "仲英书院", FONT_ZHONGS, 0.78, 0.06,
            (zy_x + 2.25, zy_y - 5.26, zy_gz + 4.38), (math.pi / 2, 0, 0), M["text_dark"], col1)

kq_x0, kq_x1, kq_y = 161.2, 216.4, -165.1
kq_w = kq_x1 - kq_x0
kq_cx = (kq_x0 + kq_x1) * 0.5
kq_gz = ground_z(kq_cx, kq_y + 1.0)
add_box("KQ_AshlarPlinth", (kq_cx, kq_y + 0.15, kq_gz + 1.35), (kq_w, 0.7, 2.7), M["ashlar_base"], col1, bevel=0.02)
add_box("KQ_NorthStoneWall", (kq_cx, kq_y + 0.1, kq_gz + 9.2), (kq_w, 0.65, 13.0), M["kangqiao_stone"], col1)
for i, bz in enumerate([3.2, 7.6, 11.8]):
    add_box(f"KQ_LouverBand_{i}", (kq_cx, kq_y + 0.42, kq_gz + bz), (kq_w - 0.8, 0.26, 0.95), M["metal_dark"], col1)
    for k in range(3):
        add_box(f"KQ_LouverFin_{i}_{k}", (kq_cx, kq_y + 0.54, kq_gz + bz - 0.28 + k * 0.28),
                (kq_w - 1.0, 0.10, 0.06), M["steel_galv"], col1)
for sx in range(int(kq_x0) + 4, int(kq_x1), 5):
    add_box(f"KQ_Seam_{sx}", (sx, kq_y + 0.43, kq_gz + 9.2), (0.06, 0.05, 13.0), M["metal_dark"], col1)
add_box("KQ_GlassCanopy", (kq_cx + 3.0, kq_y + 1.55, kq_gz + 3.1), (28.0, 2.4, 0.08), M["glass_muted"], col1, rot=(0.06, 0, 0))
for rx in range(int(kq_cx - 10), int(kq_cx + 18), 4):
    add_cyl(f"KQ_CanopyRod_{rx}", (rx, kq_y + 1.4, kq_gz + 3.85), 0.025, 0.025, 1.9, M["steel_galv"], col1, rot=(0.65, 0, 0))
add_sign_plane("KQ_NoParkSign", (kq_x1 - 5.2, kq_y + 0.52, kq_gz + 2.95), 1.45, 0.95, M["sign_no_park"], col1, normal_axis='+Y')
add_box("KQ_WhiteCabinet", (kq_x1 - 2.6, kq_y + 1.1, kq_gz + 1.05), (2.4, 1.4, 2.1), M["cabinet_white"], col1, bevel=0.02)

wenzhi_segs = [(160.0, 245.0), (16.0, 152.0), (-150.0, -16.0)]
for idx, (xa, xb) in enumerate(wenzhi_segs):
    cx = (xa + xb) * 0.5
    w = xb - xa
    gz = ground_z(cx, -161.5)
    add_box(f"R1_BrickWalk_{idx}", (cx, -161.5, gz + 0.05), (w, 6.2, 0.12), M["red_brick_walk"], col1)
    add_box(f"R1_Tactile_{idx}", (cx, -161.2, gz + 0.115), (w, 0.42, 0.02), M["tactile_strip"], col1)
    add_box(f"R1_Curb_{idx}", (cx, -158.3, gz + 0.09), (w, 0.24, 0.22), M["granite_curb"], col1, bevel=0.015)

ret_gz = ground_z(-100.0, -165.0)
add_box("R1_RetainWall", (-101.0, -164.8, ret_gz + 0.48), (98.0, 0.46, 0.96), M["ashlar_base"], col1, bevel=0.02)
add_box("R1_RetainCap", (-101.0, -164.8, ret_gz + 0.98), (98.2, 0.54, 0.09), M["granite_curb"], col1, bevel=0.01)
add_box("R1_PlanterSoil", (-101.0, -166.1, ret_gz + 0.85), (98.0, 2.2, 0.25), M["lawn"], col1)
for sx in range(-146, -54, 3):
    add_cyl(f"R1_Shrub_{sx}", (sx + rng.uniform(-0.4, 0.4), -165.8 + rng.uniform(-0.3, 0.3), ret_gz + 1.18),
            rng.uniform(0.55, 0.85), rng.uniform(0.4, 0.65), rng.uniform(0.48, 0.72), M["foliage_shrub"], col1, segs=8)

cy_x0, cy_x1, cy_y = -148.0, -84.0, -167.2
cy_cx = (cy_x0 + cy_x1) * 0.5
cy_gz = ground_z(cy_cx, cy_y)
add_box("R1_CyberPlinth", (cy_cx, cy_y, cy_gz + 0.62), (cy_x1 - cy_x0, 0.65, 1.24), M["granite_curb"], col1, bevel=0.02)
add_box("R1_CyberWall", (cy_cx, cy_y, cy_gz + 4.9), (cy_x1 - cy_x0, 0.55, 7.6), M["grey_brick"], col1)
add_box("R1_CyberEave", (cy_cx, cy_y + 0.22, cy_gz + 8.75), (cy_x1 - cy_x0 + 0.6, 1.1, 0.28), M["window_red"], col1)
for wx in range(-144, -86, 5):
    make_recessed_window(f"R1_CyberWin1_{wx}", wx, cy_y + 0.30, cy_gz + 2.8, 1.55, 2.25, '+Y', col1)
    make_recessed_window(f"R1_CyberWin2_{wx}", wx, cy_y + 0.30, cy_gz + 6.4, 1.55, 2.05, '+Y', col1)
    add_box(f"R1_CyberSpan_{wx}", (wx, cy_y + 0.29, cy_gz + 4.65), (1.58, 0.12, 1.25), M["concrete_cream"], col1)
add_sign_plane("R1_CyberPlaque", (-84.6, cy_y + 0.34, cy_gz + 2.3), 0.72, 0.52, M["sign_cyber"], col1, normal_axis='+Y')
add_box("R1_RampRail", (-89.0, cy_y + 1.4, cy_gz + 1.05), (5.2, 0.06, 0.06), M["steel_galv"], col1)
for rx in (-91.4, -89.0, -86.6):
    add_cyl(f"R1_RampPost_{rx}", (rx, cy_y + 1.4, cy_gz + 0.55), 0.03, 0.03, 1.05, M["steel_galv"], col1)

for i in range(9):
    bx = 166.0 + i * 2.1
    by = -159.2
    bgz = ground_z(bx, by)
    add_cyl(f"R1_Bollard_{i}", (bx, by, bgz + 0.36), 0.14, 0.12, 0.62, M["bollard_yellow"], col1, segs=12)

sgz = ground_z(112.0, -158.6)
add_cyl("R1_SignPole", (112.0, -158.6, sgz + 1.75), 0.045, 0.045, 3.5, M["steel_galv"], col1)
add_sign_plane("R1_Sign30", (112.12, -158.6, sgz + 3.05), 0.72, 0.72, M["sign_30"], col1, normal_axis='+X', thickness=0.03)
add_sign_plane("R1_SignRight", (112.12, -158.6, sgz + 2.22), 0.72, 0.72, M["sign_right"], col1, normal_axis='+X', thickness=0.03)

bgz = ground_z(78.2, -148.0)
add_text_3d("R1_BOC_CN", "中国银行", FONT_ZHONGS, 0.42, 0.03,
            (78.15, -149.2, bgz + 4.25), (math.pi / 2, 0, math.pi / 2), M["text_dark"], col1)
add_cyl("R1_BOC_Logo", (78.12, -150.8, bgz + 4.25), 0.40, 0.40, 0.08, M["boc_red"], col1, segs=20, rot=(0, math.pi / 2, 0))
add_text_3d("R1_BOC_Hub", "中银慧谷", FONT_ZHONGS, 0.42, 0.03,
            (78.15, -153.1, bgz + 4.25), (math.pi / 2, 0, math.pi / 2), M["text_dark"], col1)

r1_trees = [
    (242, -172), (228, -162), (210, -159.2), (192, -159.2), (174, -159.2),
    (142, -159.2), (124, -159.2), (104, -159.2), (86, -159.2),
    (-28, -159.2), (-46, -159.2), (-64, -159.2), (-82, -159.2), (-102, -159.2),
    (-120, -159.2), (-138, -159.2),
]
for i, (tx, ty) in enumerate(r1_trees):
    make_plane_tree(f"R1_PlaneTree_{i:02d}", tx, ty, col1, height=rng.uniform(10.8, 13.0), seed=100 + i)
    tgz = ground_z(tx, ty)
    add_box(f"R1_TreePit_{i:02d}", (tx, ty, tgz + 0.12), (1.35, 1.35, 0.06), M["granite_curb"], col1)

for i, (bx, by, yaw) in enumerate([
    (184, -162.8, 0), (118, -162.8, 0), (-58, -162.5, 0), (-126, -162.5, 0)
]):
    make_trash_bin(f"R1_Bin_{i}", bx, by, yaw, col1)

for i, (bx, by, yaw) in enumerate([
    (204, -163.5, 0.2), (202.8, -163.4, -0.1), (201.4, -163.6, 0.3), (199.9, -163.5, 0.0),
    (168, -162.2, 1.1), (166.8, -162.4, 0.9), (165.4, -162.1, 1.25),
    (132, -162.8, 0.4), (130.6, -163.0, -0.2), (-38, -162.6, 0.15), (-39.4, -162.5, -0.25),
    (-76, -162.9, 0.1), (-77.2, -162.8, 0.35),
]):
    make_shared_bike(f"R1_Bike_{i:02d}", bx, by, yaw, M["bike_yellow"] if (i % 2 == 0) else M["bike_blue"], col1)

make_sedan("R1_Sedan_01", 218.0, -155.8, 0.0, M["car_dark"], col1)
make_sedan("R1_Sedan_02", 96.0, -155.8, math.pi, M["car_white"], col1)
make_sedan("R1_Sedan_03", -68.0, -155.8, 0.0, M["car_dark"], col1)

load_cc0_people(col1, [
    (254, -189, 1.2), (196, -161.2, 3.0), (140, -161.0, 2.8),
    (-52, -161.2, 3.1), (-112, -161.5, -0.1), (-132, -161.2, 3.0),
])

# ===========================================================================
# BUILD ROUTE 2
# ===========================================================================
col2 = reset_collection(COL_R2_NAME)
print("Building", COL_R2_NAME)

seg_len = 16.0
ys = [-205 + i * seg_len for i in range(int((330 - (-205)) / seg_len))]
for i, y0 in enumerate(ys):
    y1 = y0 + seg_len
    ym = (y0 + y1) * 0.5
    z0 = ground_z(-155.0, y0)
    z1 = ground_z(-155.0, y1)
    zm = (z0 + z1) * 0.5
    pitch = math.atan2(z1 - z0, seg_len)
    add_box(f"R2_Sidewalk_{i:02d}", (-155.5, ym, zm + 0.06), (4.6, seg_len + 0.2, 0.12), M["tile_grey"], col2, rot=(pitch, 0, 0))
    add_box(f"R2_RedPath_{i:02d}", (-155.2, ym, zm + 0.125), (1.85, seg_len + 0.2, 0.03), M["path_red"], col2, rot=(pitch, 0, 0))
    add_box(f"R2_YelL_{i:02d}", (-156.18, ym, zm + 0.128), (0.14, seg_len + 0.2, 0.03), M["path_yellow"], col2, rot=(pitch, 0, 0))
    add_box(f"R2_YelR_{i:02d}", (-154.22, ym, zm + 0.128), (0.14, seg_len + 0.2, 0.03), M["path_yellow"], col2, rot=(pitch, 0, 0))
    add_box(f"R2_Curb_{i:02d}", (-153.1, ym, zm + 0.10), (0.24, seg_len + 0.2, 0.22), M["granite_curb"], col2, rot=(pitch, 0, 0), bevel=0.015)

p_gz = ground_z(-160.0, -184.0)
add_box("R2_CornerPlanter", (-159.4, -184.0, p_gz + 0.36), (3.4, 16.0, 0.72), M["grey_brick"], col2, bevel=0.02)
add_box("R2_CornerPlanterCap", (-159.4, -184.0, p_gz + 0.74), (3.55, 16.15, 0.08), M["granite_curb"], col2, bevel=0.01)
for sy in range(-190, -177, 2):
    add_cyl(f"R2_CornerShrub_{sy}", (-159.4, sy, p_gz + 0.96), 0.75, 0.60, 0.55, M["foliage_shrub"], col2, segs=8)

rw_x, rw_y = -159.5, 42.0
rw_gz = ground_z(rw_x, rw_y)
add_box("R2_ReliefWall", (rw_x, rw_y, rw_gz + 4.2), (0.7, 28.0, 8.4), M["grey_brick"], col2)
add_box("R2_ReliefPlinth", (rw_x + 0.1, rw_y, rw_gz + 0.55), (0.9, 28.2, 1.1), M["concrete_grey"], col2)
add_box("R2_ReliefEave", (rw_x + 0.2, rw_y, rw_gz + 8.5), (1.1, 28.4, 0.32), M["concrete_grey"], col2)
for i, ry in enumerate([33.0, 39.0, 45.0, 51.0]):
    add_sign_plane(f"R2_ReliefPanel_{i}", (rw_x + 0.42, ry, rw_gz + 4.35), 2.1, 5.2, M["relief_stone"], col2, normal_axis='+X', thickness=0.14)
    make_recessed_window(f"R2_ReliefWin_{i}", rw_x + 0.36, ry - 2.8, rw_gz + 3.0, 1.35, 3.2, '+X', col2)
for i, sy in enumerate([35.5, 48.0]):
    add_box(f"R2_StatuePed_{i}", (rw_x + 2.3, sy, rw_gz + 0.95), (1.15, 1.15, 1.9), M["grey_brick"], col2, bevel=0.02)
    add_box(f"R2_StatueCap_{i}", (rw_x + 2.3, sy, rw_gz + 1.95), (1.28, 1.28, 0.12), M["concrete_grey"], col2)
    add_box(f"R2_StatueBase_{i}", (rw_x + 2.3, sy, rw_gz + 2.55), (0.85, 0.92, 1.1), M["statue_white"], col2, bevel=0.14)
    add_cyl(f"R2_StatueTorso_{i}", (rw_x + 2.32, sy, rw_gz + 3.35), 0.36, 0.28, 0.95, M["statue_white"], col2, segs=12)
    add_cyl(f"R2_StatueHead_{i}", (rw_x + 2.34, sy, rw_gz + 4.02), 0.18, 0.16, 0.36, M["statue_white"], col2, segs=12)

agz = ground_z(-159.5, 175.0)
add_box("R2_AtriumGlass", (-160.2, 175.0, agz + 4.2), (0.25, 11.5, 8.4), M["glass_green"], col2)
for py in (172.5, 177.5):
    add_box(f"R2_AtriumPier_{py}", (-158.6, py, agz + 2.1), (0.85, 0.95, 4.2), M["granite_curb"], col2, bevel=0.02)
add_box("R2_AtriumRoof", (-159.1, 175.0, agz + 4.3), (2.2, 6.2, 0.35), M["granite_curb"], col2)
for i, (ay, az) in enumerate([(167.5, 1.5), (167.5, 3.0), (164.0, 2.2), (160.5, 2.2)]):
    make_ac_unit(f"R2_AC_{i}", -159.5, ay, agz + az, math.pi / 2, col2)

r2_trees = [(-153.6, y) for y in range(-190, 315, 18)]
for i, (tx, ty) in enumerate(r2_trees):
    make_plane_tree(f"R2_PlaneTree_{i:02d}", tx, ty, col2, height=rng.uniform(11.2, 13.8), seed=200 + i)

for i, by in enumerate([-162, -98, -22, 64, 146, 232, 298]):
    make_trash_bin(f"R2_Bin_{i}", -157.1, by, math.pi / 2, col2)

for i, hy in enumerate([-110, 12, 122, 260]):
    hgz = ground_z(-157.4, hy)
    add_cyl(f"R2_Hydrant_{i}", (-157.4, hy, hgz + 0.42), 0.12, 0.11, 0.78, M["hydrant_red"], col2, segs=10)
    add_cyl(f"R2_HydrantCap_{i}", (-157.4, hy, hgz + 0.82), 0.14, 0.08, 0.12, M["hydrant_red"], col2, segs=10)

for i, (cx, cy, yaw, mkey) in enumerate([
    (-150.2, -135, math.pi / 2, "car_dark"),
    (-150.2,  -45, math.pi / 2, "car_white"),
    (-150.2,   75, math.pi / 2, "car_white"),
    (-150.2,  195, math.pi / 2, "car_dark"),
    (-150.2,  265, math.pi / 2, "car_orange"),
    (-150.2,  274, math.pi / 2, "car_dark"),
]):
    make_sedan(f"R2_Sedan_{i:02d}", cx, cy, yaw, M[mkey], col2)

for i, (bx, by, yaw) in enumerate([
    (-157.2, -172, 0.2), (-157.0, -170.5, -0.1), (-157.3, -169.1, 0.3),
    (-157.1,   88, 0.4), (-157.2,   89.4, -0.2),
    (-157.0,  286, 0.1), (-157.1,  287.5, -0.15),
    (-112.0,  307.5, 0.3), (-110.6,  307.4, -0.2), (-109.2,  307.6, 0.1),
    (-101.0,  307.5, -0.3), (-99.6,  307.4, 0.2),
]):
    make_shared_bike(f"R2_Bike_{i:02d}", bx, by, yaw, M["bike_blue"] if i % 2 else M["bike_yellow"], col2)

load_cc0_people(col2, [
    (-155.3, -178, 1.5), (-155.0, -82, 1.6), (-155.4, 24, -1.5),
    (-155.2, 152, 1.55), (-155.0, 278, 1.6), (-105.0, 308.5, -1.5),
])

# 2G. ZHONG SAN BUILDING (中心三楼)
zs_x0, zs_x1 = -140.1, -70.5
zs_y_south = 309.6
zs_y_north = 389.5
zs_gz = ground_z(-105.0, zs_y_south)
zs_h = 15.8

zs_sw = zs_x1 - zs_x0
zs_scx = (zs_x0 + zs_x1) * 0.5
add_box("ZS_SouthPlinth", (zs_scx, zs_y_south, zs_gz + 0.85), (zs_sw + 0.3, 0.72, 1.7), M["concrete_grey"], col2, bevel=0.02)
add_box("ZS_SouthWall", (zs_scx, zs_y_south, zs_gz + 1.7 + (zs_h - 1.7) * 0.5), (zs_sw + 0.2, 0.55, zs_h - 1.7), M["grey_brick"], col2)
add_box("ZS_SouthCornice", (zs_scx, zs_y_south - 0.35, zs_gz + zs_h + 0.22), (zs_sw + 1.2, 1.25, 0.44), M["concrete_grey"], col2, bevel=0.03)
add_box("ZS_SouthRoofTrim", (zs_scx, zs_y_south - 0.55, zs_gz + zs_h + 0.48), (zs_sw + 1.3, 0.3, 0.16), M["window_red"], col2)

zs_ww = zs_y_north - zs_y_south
zs_wcy = (zs_y_south + zs_y_north) * 0.5
zs_wgz = ground_z(zs_x0, 340.0)
add_box("ZS_WestPlinth", (zs_x0, zs_wcy, zs_wgz + 0.85), (0.72, zs_ww + 0.3, 1.7), M["concrete_grey"], col2, bevel=0.02)
add_box("ZS_WestWall", (zs_x0, zs_wcy, zs_wgz + 1.7 + (zs_h - 1.7) * 0.5), (0.55, zs_ww + 0.2, zs_h - 1.7), M["grey_brick"], col2)
add_box("ZS_WestCornice", (zs_x0 - 0.35, zs_wcy, zs_wgz + zs_h + 0.22), (1.25, zs_ww + 1.2, 0.44), M["concrete_grey"], col2, bevel=0.03)

for bx in range(int(zs_x0) + 2, int(zs_x1), 6):
    add_box(f"ZS_SPilaster_{bx}", (bx, zs_y_south - 0.32, zs_gz + zs_h * 0.5), (0.62, 0.32, zs_h), M["concrete_cream"], col2)
    wx = bx + 3.0
    if wx > zs_x1 - 2.0 or abs(wx - (-105.0)) < 3.6:
        continue
    for fl, wz in enumerate([3.4, 7.6, 11.8]):
        make_recessed_window(f"ZS_SWin_{bx}_{fl}", wx, zs_y_south - 0.28, zs_gz + wz, 2.05, 2.75, '-Y', col2)

for by in range(int(zs_y_south) + 4, int(zs_y_north) - 2, 6):
    add_box(f"ZS_WPilaster_{by}", (zs_x0 - 0.32, by, zs_wgz + zs_h * 0.5), (0.32, 0.62, zs_h), M["concrete_cream"], col2)
    wy = by + 3.0
    if wy > zs_y_north - 3.0 or abs(wy - 344.0) < 4.5:
        continue
    for fl, wz in enumerate([3.4, 7.6, 11.8]):
        make_recessed_window(f"ZS_WWin_{by}_{fl}", zs_x0 - 0.28, wy, zs_wgz + wz, 2.05, 2.75, '-X', col2)

mx = -105.0
my = zs_y_south - 0.35
mgz = ground_z(mx, my)
add_box("ZS_MBA_PierL", (mx - 3.2, my - 0.9, mgz + 3.0), (1.15, 1.85, 6.0), M["mba_terracotta"], col2, bevel=0.03)
add_box("ZS_MBA_PierR", (mx + 3.2, my - 0.9, mgz + 3.0), (1.15, 1.85, 6.0), M["mba_terracotta"], col2, bevel=0.03)
add_box("ZS_MBA_Header", (mx, my - 0.9, mgz + 5.25), (7.6, 1.9, 1.95), M["mba_terracotta"], col2, bevel=0.03)
add_box("ZS_MBA_Teal", (mx, my - 0.25, mgz + 2.2), (5.3, 0.55, 4.4), M["plaster_teal"], col2)
add_box("ZS_MBA_Door", (mx, my - 0.45, mgz + 1.55), (2.2, 0.16, 3.1), M["wood_door"], col2, bevel=0.02)
add_cyl("ZS_MBA_Logo", (mx, my - 1.88, mgz + 6.35), 0.78, 0.78, 0.16, M["mba_terracotta"], col2, segs=24, rot=(math.pi / 2, 0, 0))
add_text_3d("ZS_MBA_LogoText", "SMBA", FONT_YAHEI_B, 0.24, 0.03,
            (mx, my - 1.98, mgz + 6.12), (math.pi / 2, 0, 0), M["text_white"], col2)
add_text_3d("ZS_MBA_Title", "陕西工商管理硕士学院", FONT_YAHEI_B, 0.46, 0.04,
            (mx, my - 1.88, mgz + 5.25), (math.pi / 2, 0, 0), M["text_white"], col2)
add_text_3d("ZS_MBA_Sub", "SHAANXI MASTER OF BUSINESS ADMINISTRATION INSTITUTE", FONT_YAHEI_B, 0.13, 0.015,
            (mx, my - 1.88, mgz + 4.78), (math.pi / 2, 0, 0), M["text_white"], col2)
add_sign_plane("ZS_BluePlaque", (mx + 6.2, my - 0.02, mgz + 7.2), 1.35, 0.68, M["sign_zhongsan"], col2, normal_axis='-Y')

ix = zs_x0 - 0.35
iy = 344.0
igz = ground_z(ix, iy)
add_box("ZS_Inst_PierN", (ix - 1.8, iy + 3.4, igz + 4.3), (3.6, 1.35, 8.6), M["concrete_grey"], col2, bevel=0.03)
add_box("ZS_Inst_PierS", (ix - 1.8, iy - 3.4, igz + 4.3), (3.6, 1.35, 8.6), M["concrete_grey"], col2, bevel=0.03)
add_box("ZS_Inst_Roof", (ix - 1.9, iy, igz + 8.35), (4.0, 8.3, 1.25), M["concrete_grey"], col2, bevel=0.03)
add_box("ZS_Inst_Steps", (ix - 2.6, iy, igz + 0.35), (2.2, 6.2, 0.7), M["granite_curb"], col2, bevel=0.02)
add_sign_plane("ZS_Inst_PlaqueW", (ix - 3.64, iy - 3.4, igz + 3.85), 0.56, 3.05, M["sign_inst"], col2, normal_axis='-X')
add_sign_plane("ZS_Inst_PlaqueG", (ix - 3.64, iy - 2.4, igz + 3.25), 0.30, 1.95, M["sign_inst_gold"], col2, normal_axis='-X')

add_box("ZS_FrontLawn", (zs_scx, zs_y_south - 8.5, zs_gz + 0.08), (zs_sw - 2.0, 15.0, 0.18), M["lawn"], col2)
for i, (px, py) in enumerate([
    (-118, 304.2), (-111, 306.0), (-98, 305.5), (-92, 303.5), (-82, 305.2), (-128, 305.8), (-134, 304.0)
]):
    make_pine_tree(f"ZS_Pine_{i}", px, py, col2, height=rng.uniform(6.5, 9.2), seed=300 + i)

bpy.ops.file.pack_all()
bpy.ops.wm.save_mainfile()
print("SUCCESS: Saved refined Routes 1 & 2 into campus-core.blend with all textures packed!")
