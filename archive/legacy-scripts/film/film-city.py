"""One-time context pass on the independent film-polish copy (metres).
Existing map footprints, illustrative facade types, no new landmark claims.
"""

import bpy as b
import bmesh
import math
import random
from pathlib import Path
from mathutils import Vector

s = b.context.scene
city = next(o for o in s.objects if o.name.startswith("18 西安"))
assert "City · Bays" not in b.data.objects
me = city.data
# Remove the legacy continuous glass strips. Keep building and roof solids.
bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.delete(
    bm, geom=[f for f in bm.faces if f.material_index == 2], context="FACES"
)
bm.to_mesh(me)
bm.free()
me.update()
rng = random.Random(844)


def material(name, rgb, metal=0):
    m = b.data.materials.new("District · " + name)
    m.use_nodes = True
    tree = m.node_tree
    bs = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs[0].default_value = (*rgb, 1)
    bs.inputs["Metallic"].default_value = metal
    bs.inputs["Roughness"].default_value = 0.34 if metal else 0.78
    # Air perspective increases with the camera distance in metres.
    d = tree.nodes.new("ShaderNodeCameraData")
    fall = tree.nodes.new("ShaderNodeMapRange")
    fall.inputs[1].default_value = 100
    fall.inputs[2].default_value = 1880
    fall.inputs[3].default_value = 0.015
    fall.inputs[4].default_value = 0.49
    tree.links.new(d.outputs["View Distance"], fall.inputs[0])
    sky = tree.nodes.new("ShaderNodeEmission")
    sky.inputs[0].default_value = (0.44, 0.57, 0.72, 1)
    mix = tree.nodes.new("ShaderNodeMixShader")
    tree.links.new(fall.outputs[0], mix.inputs[0])
    tree.links.new(bs.outputs[0], mix.inputs[1])
    tree.links.new(sky.outputs[0], mix.inputs[2])
    tree.links.new(
        mix.outputs[0],
        next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL").inputs[0],
    )
    return m


palette = [
    ("sand", (0.46, 0.333, 0.218)),
    ("fired clay", (0.24, 0.095, 0.057)),
    ("warm stone", (0.35, 0.289, 0.24)),
    ("graphite", (0.112, 0.132, 0.147)),
    ("ivory", (0.57, 0.51, 0.4)),
    ("cool concrete", (0.259, 0.278, 0.285)),
    ("rose", (0.38, 0.2, 0.132)),
    ("blue grey", (0.108, 0.158, 0.183)),
    ("roof", (0.136, 0.12, 0.11)),
    ("recess", (0.033, 0.039, 0.042)),
    ("slate", (0.091, 0.109, 0.118)),
    ("tile", (0.28, 0.074, 0.037)),
    ("blue glass", (0.048, 0.104, 0.139)),
    ("curtain", (0.22, 0.24, 0.23)),
    ("smoke", (0.044, 0.057, 0.062)),
    ("sky", (0.109, 0.184, 0.232)),
]
mats = [material(n, c, 0.42 if i >= 12 else 0) for i, (n, c) in enumerate(palette)]
# Connected components ensure all walls of a block share the same finish.
parent = list(range(len(me.vertices)))


def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


for edge in me.edges:
    a, c = edge.vertices
    parent[find(a)] = find(c)
groups = {}
for p in me.polygons:
    groups.setdefault(find(p.vertices[0]), []).append(p)
roof = {p.index for p in me.polygons if p.material_index == 1}
me.materials.clear()
for m in mats:
    me.materials.append(m)
verts, faces, slots = [], [], []


def quad(a, c, d, e, i):
    j = len(verts)
    verts.extend((a, c, d, e))
    faces.append((j, j + 1, j + 2, j + 3))
    slots.append(i)


Z = Vector((0, 0, 1))


def box(o, u, v, l, d, h, m):
    a = o - u * l * 0.5 - v * d * 0.5
    c = a + u * l
    q = c + v * d
    f = a + v * d
    z = Z * h
    j = len(verts)
    verts.extend((a, c, q, f, a + z, c + z, q + z, f + z))
    for seq in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)):
        faces.append(tuple(j + k for k in seq))
        slots.append(m)


blocks = bays = 0
for ps in groups.values():
    if ps[0].index in roof:
        for p in ps:
            p.material_index = 8
        continue
    walls = [p for p in ps if abs(p.normal.z) < 0.05 and len(p.vertices) == 4]
    if not walls:
        continue
    blocks += 1
    style = rng.randrange(5)
    base = rng.choice([0, 2, 2, 4, 4, 5, 5, 3, 6, 1, 7])
    trim = rng.choice([3, 7, 10]) if base in (0, 2, 4, 5, 6) else rng.choice([0, 2, 5])
    for p in ps:
        p.material_index = base if abs(p.normal.z) < 0.9 else 8
    longest = 0
    cap = None
    for p in walls:
        pts = sorted((me.vertices[i].co.copy() for i in p.vertices), key=lambda q: q.z)
        a, c = pts[:2]
        h = pts[-1].z - a.z
        if h < 7:
            continue
        n = p.normal.copy()
        u = Z.cross(n).normalized()
        if (c - a).dot(u) < 0:
            a, c = c, a
        length = (c - a).length
        if length < 2.15:
            continue
        r = math.hypot(p.center.x, p.center.y)
        near = r < 990
        if length > longest:
            longest = length
            cap = ((a + c) * 0.5 + Z * (h + 0.38), u, n)
        if length > 6:
            box(a + u * (length * 0.5) + Z * (h + 0.28), u, n, length, 0.55, 0.68, trim)
        if r > 1200 and n.y * p.center.y + n.x * p.center.x > 0:
            continue
        levels = max(2, round((h - 0.6) / 3.32))
        dz = (h - 0.6) / levels
        bays_n = max(1, round(length / (3.24 if near else 4.45)))
        dx = length / bays_n
        for i in range(bays_n):
            x = a + u * ((i + 0.5) * dx)
            edge = i in (0, bays_n - 1)
            strip = (i % 5 == 2 and style in (1, 3)) or (edge and style == 2)
            if strip or (i % 4 == 0 and length > 15 and near):
                box(
                    x + n * 0.12,
                    u,
                    n,
                    dx * 0.97 if strip else 0.53,
                    0.46,
                    h + 0.16,
                    trim,
                )
            front = x + n * (0.38 if strip else 0.062)
            width = dx * (0.78 if style in (1, 4) else 0.59)
            if strip:
                width = dx * 0.53
            for j in range(levels):
                b0 = front + Z * (0.64 + j * dz + 0.21 * dz) - u * width * 0.5
                sill = b0 + u * width
                high = Z * dz * (0.66 if style == 4 else 0.55)
                pane = rng.choice([12, 12, 14, 14, 15, 13]) if not strip else 14
                quad(b0, sill, sill + high, b0 + high, pane)
                if near and j % 2 == 0 and style in (0, 2, 3) and not strip:
                    box(
                        (b0 + sill) * 0.5 + n * 0.23 - Z * 0.23,
                        u,
                        n,
                        width + 0.27,
                        0.76,
                        0.32,
                        trim,
                    )
                bays += 1
    if longest > 8 and cap:
        pt, u, n = cap
        box(
            pt - n * 3.2,
            u,
            n,
            min(longest * 0.4, 9),
            4.8,
            rng.uniform(1.5, 3.7),
            rng.choice([5, 8, 10]),
        )
        if longest > 20:
            box(pt - n * 3.2 + u * 7, u, n, 2.9, 2.1, 1.25, 3)
detail = b.data.meshes.new("City · Bays")
detail.from_pydata(verts, [], faces)
for mat in mats:
    detail.materials.append(mat)
detail.polygons.foreach_set("material_index", slots)
detail.update()
asset = b.data.objects.new("City · Bays", detail)
city.users_collection[0].objects.link(asset)
print("blocks, window bays, faces", blocks, bays, len(faces), flush=True)
assert bays > 10000 and not b.data.libraries
b.ops.wm.save_as_mainfile(
    filepath=str(Path("engineering/film-work/city.blend").resolve()), compress=True
)
