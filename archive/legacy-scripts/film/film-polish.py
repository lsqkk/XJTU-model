"""Apply once to a v0.1.1 copy. No external image dependencies."""

import bpy as b, bmesh, random, math
from mathutils import Vector
from pathlib import Path

s = b.context.scene
rng = random.Random(846)
U = rng.uniform
assert "Film · South" not in b.data.collections
root = b.data.collections.new("Film · South")
s.collection.children.link(root)


def grade(y):
    return 3.8 if y < -130 else 0.8 + (-64 - y) * 3 / 66 if y < -64 else -y / 80


# Cut all three layers together in flat space, then drape on the piecewise terrain.
track = next(o for o in s.objects if o.name.startswith("15 东南"))
bm = bmesh.new()
bm.from_mesh(track.data)
for v in bm.verts:
    if v.co.x > 0:
        v.co.z -= grade(v.co.y)
for y in (-130, -64):
    bmesh.ops.bisect_plane(
        bm,
        geom=[*bm.verts, *bm.edges, *bm.faces],
        plane_co=(0, y, 0),
        plane_no=(0, 1, 0),
        dist=0.00001,
    )
for v in bm.verts:
    if v.co.x > 0:
        v.co.z += grade(v.co.y)
bm.normal_update()
bm.to_mesh(track.data)
bm.free()


def shader(name, color, rough):
    m = b.data.materials.new(name)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs[0].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    return m


def finish(m, scale, lo, hi):
    t = m.node_tree
    p = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    n = t.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = 5
    t.links.new(t.nodes.new("ShaderNodeTexCoord").outputs["Object"], n.inputs[0])
    a = t.nodes.new("ShaderNodeMapRange")
    a.inputs[3].default_value = lo
    a.inputs[4].default_value = hi
    t.links.new(n.outputs[0], a.inputs[0])
    t.links.new(a.outputs[0], p.inputs["Roughness"])
    bump = t.nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.0006
    bump.inputs["Strength"].default_value = 0.24
    t.links.new(n.outputs[0], bump.inputs["Height"])
    t.links.new(bump.outputs[0], p.inputs["Normal"])


for name in ("Dec · 地砖", "Dec · 浅砖"):
    finish(b.data.materials[name], 2, 0.18, 0.62)
for o in list(s.objects):
    if "连体桌凳" in o.name or "中庭长桌" in o.name:
        for slot in o.material_slots:
            if slot.material.name.endswith(("白漆", "枫木", "橙")):
                mat = slot.material.copy()
                slot.material = mat
                finish(mat, 6, 0.26, 0.64)
        mod = o.modifiers.new("Contact edges", "BEVEL")
        mod.width = 0.004
        mod.segments = 2
        mod.limit_method = "ANGLE"


def instance(mesh, name, x, y, z, h, w):
    o = b.data.objects.new(name, mesh)
    root.objects.link(o)
    o.location = (x, y, z)
    o.scale = (w, w, h)
    o.rotation_euler.z = U(0, 6.28)
    return o


figures = {
    o.active_material.name: o
    for o in s.objects
    if "师生" in o.name and o.type == "MESH" and o.active_material and not o.hide_render
}
people = list(figures.values())
for i, (x, y, a) in enumerate(
    [
        (-0.9, 3.1, 0.2),
        (-1.4, 2.5, 2.8),
        (2.7, -6, 1.4),
        (6, 4.7, 3),
        (9.6, -1, 2),
        (-5.3, -9, 0.4),
        (-5, -10, 2.7),
        (3, 11.8, 1.5),
        (-8, 12, 3.2),
        (6.4, 37, 3),
        (-5, 37, 3),
        (4, -37, 0),
        (-6, -37, 0),
        (-4.7, -36.3, 0.2),
        (8, -13, 1),
    ]
):
    o = people[i % len(people)].copy()
    root.objects.link(o)
    o.name = "Film · Diner"
    o.rotation_euler.z = a
    pts = [
        o.rotation_euler.to_matrix() @ Vector([v[j] * o.scale[j] for j in range(3)])
        for v in o.bound_box
    ]
    c = sum(pts, Vector()) / 8
    o.location = (189 + x - c.x, -207.7 + y - c.y, 3.96 - min(v.z for v in pts))

verts, faces, ids = [], [], []


def ring(x, y, z, rx, ry, h, m, n=4, k=1):
    offset = len(verts)
    for dz, r in ((0, 1), (h, k)):
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            verts.append((x + r * rx * math.cos(a), y + r * ry * math.sin(a), z + dz))
    for i in range(n):
        j = (i + 1) % n
        faces.append((offset + i, offset + j, offset + j + n, offset + i + n))
    faces.append(tuple(range(offset + n, offset + 2 * n)))
    ids.extend([m] * (n + 1))


for x in (1, 4.3, 7.59):
    for y in (-8, -4, 0, 4, 8):
        if rng.random() < 0.26:
            continue
        X, Y = 189 + x + U(-0.76, 0.76), -207.7 + y + U(-0.14, 0.14)
        ring(X, Y, 4.74, 0.26, 0.18, 0.018, 0)
        ring(X - 0.065, Y, 4.758, 0.062, 0.062, 0.072, 1, 20, 1.5)
        ring(
            X + 0.125,
            Y + 0.034,
            4.758,
            0.039,
            0.039,
            U(0.12, 0.19),
            rng.choice([1, 2, 3]),
            16,
        )
for sg in (-1, 1):
    for i in range(50):
        x = 189 + rng.randint(-5, 5) * 3.18 + U(-0.51, 0.51)
        y = -207.7 + sg * (16.6 + rng.choice([2, 3, 5, 6, 7, 8]) * 2.42)
        ring(x, y, 4.732, 0.04, 0.04, 0.18, rng.choice([1, 2, 3]), 16)


def flush(name, mats):
    mesh = b.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    for mat in mats:
        mesh.materials.append(mat)
    mesh.polygons.foreach_set("material_index", ids)
    mesh.update()
    root.objects.link(b.data.objects.new(name, mesh))
    verts.clear()
    faces.clear()
    ids.clear()


flush(
    "Film · Tableware",
    [
        shader("Film · " + str(i), c, 0.38)
        for i, c in enumerate(
            [
                (0.18, 0.24, 0.2),
                (0.74, 0.68, 0.57),
                (0.12, 0.19, 0.22),
                (0.36, 0.084, 0.02),
            ]
        )
    ],
)


# DJI 0845 71%, 0846 2%. Approximate landform and a canopy-level pavilion.
def hill(x, y):
    return 3.77 + 4.3 * max(0, 1 - ((x - 13) / 47) ** 2 - ((y + 367) / 31) ** 2) ** 1.6


for j in range(65):
    for i in range(97):
        x, y = i - 35, j - 399
        verts.append((x, y, hill(x, y)))
        if i and j:
            q = len(verts) - 1
            faces.append((q - 98, q - 97, q, q - 1))
            ids.append(0)
flush("Film · Yanzhi slope", [b.data.materials["grass"]])
z = hill(13, -367)
ring(13, -367, z - 0.29, 3.45, 3.45, 0.42, 0, 6)
for i in range(6):
    a = math.tau * (i + 0.5) / 6
    ring(
        13 + 2.52 * math.cos(a),
        -367 + 2.52 * math.sin(a),
        z + 0.13,
        0.14,
        0.14,
        3,
        1,
        10,
    )
ring(13, -367, z + 3, 3.8, 3.8, 0.56, 2, 6, 0.54)
ring(13, -367, z + 3.56, 2.06, 2.06, 1.35, 2, 6, 0.035)
flush(
    "Film · Pavilion proxy",
    [
        b.data.materials["stone"],
        shader("Film · Wood", (0.15, 0.052, 0.023), 0.6),
        shader("Film · Tile", (0.056, 0.087, 0.079), 0.65),
    ],
)
trees = [
    b.data.meshes[k]
    for k in ("Plane0", "Alder", "Beech", "Plane2")
    if k in b.data.meshes
]
for i in range(163):
    x, y = U(-28, 55), U(-395, -341)
    if (
        x < -16
        and y > -365
        or math.hypot(x - 13, y + 367) < 5
        or abs(x + (0.5 * y + 177)) < 2
    ):
        continue
    h = U(6, 16)
    instance(
        rng.choice(trees), "Film · Grove", x, y, hill(x, y) - 0.08, h, h * U(0.78, 1.1)
    )
# Use street and building footprints as an exclusion mask for distant trees.
import xml.etree.ElementTree as ET

osm = ET.parse("engineering/maps/area.osm")
nodes = {
    n.get("id"): (
        (float(n.get("lon")) - 108.979) * 92100 + 2.4,
        (float(n.get("lat")) - 34.246) * 111000 - 260,
    )
    for n in osm.findall("node")
}
blocked = set()
for way in osm.findall("way"):
    tags = {t.get("k"): t.get("v") for t in way.findall("tag")}
    if not {"building", "highway", "water"} & tags.keys():
        continue
    p = [nodes[n.get("ref")] for n in way.findall("nd")]
    if "highway" in tags:
        segments = []
        for a, c in zip(p, p[1:]):
            if min(a[1], c[1]) > -570 or max(a[1], c[1]) < -1100:
                continue
            steps = max(1, math.ceil(math.dist(a, c) / 6))

            def point(j):
                return tuple(v + (w - v) * j / steps for v, w in zip(a, c))

            segments.extend((point(j), point(j + 1)) for j in range(steps))
    else:
        segments = [(min(x for x, y in p), max(x for x, y in p))]
    for a, c in segments:
        if "highway" in tags:
            x1, x2 = sorted((a[0], c[0]))
            y1, y2 = sorted((a[1], c[1]))
        else:
            x1, x2 = a, c
            y1, y2 = min(y for x, y in p), max(y for x, y in p)
        if y1 > -570 or y2 < -1100 or x1 > 670 or x2 < -670:
            continue
        for j in range(int(max(-1100, y1 - 4) // 5), int(min(-570, y2 + 4) // 5) + 1):
            for i in range(int(max(-670, x1 - 4) // 5), int(min(670, x2 + 4) // 5) + 1):
                blocked.add((i, j))
# Instance small existing meshes, preserving the original campus assets.
small = (
    sorted(
        {
            o.data
            for o in s.objects
            if o.name.startswith("乔木")
            and o.type == "MESH"
            and o.data.name.startswith("tree")
            and o.data.polygons
        },
        key=lambda m: (len(m.vertices), m.name),
    )[:9]
    or trees
)
occupied = set()
for i in range(11000):
    x, y = U(-617, 617), U(-948, -624)
    if (x // 5, y // 5) in blocked:
        continue
    cell = (x // 7, y // 7)
    if cell in occupied:
        continue
    occupied.add(cell)
    h = U(7, 18)
    instance(rng.choice(small), "Film · City canopy", x, y, 3.76, h, h * 0.93)
# Break continuous horizontal strips into bays on distant blocks.
city = next(o for o in s.objects if o.name.startswith("18 西安"))
for slot in city.material_slots:
    old = slot.material
    m = shader("Film · City " + old.name, (0.39, 0.36, 0.33), 0.78)
    slot.material = m
    t = m.node_tree
    p = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    geo = t.nodes.new("ShaderNodeNewGeometry")
    xyz = t.nodes.new("ShaderNodeSeparateXYZ")
    t.links.new(geo.outputs["Position"], xyz.inputs[0])

    def calc(op, a, c):
        n = t.nodes.new("ShaderNodeMath")
        n.operation = op
        t.links.new(a, n.inputs[0])
        if isinstance(c, float):
            n.inputs[1].default_value = c
        else:
            t.links.new(c, n.inputs[1])
        return n.outputs[0]

    def band(a, scale, width):
        return calc("LESS_THAN", calc("FRACT", calc("MULTIPLY", a, scale), 0.0), width)

    win = band(calc("ADD", xyz.outputs[0], xyz.outputs[1]), 0.31, 0.62)
    if old.name != "lit":
        win = calc("MULTIPLY", win, band(xyz.outputs[2], 0.31, 0.48))
    normal = t.nodes.new("ShaderNodeSeparateXYZ")
    t.links.new(geo.outputs["Normal"], normal.inputs[0])
    win = calc(
        "MULTIPLY",
        win,
        calc("LESS_THAN", calc("ABSOLUTE", normal.outputs[2], 0.0), 0.5),
    )
    mix = t.nodes.new("ShaderNodeMixRGB")
    mix.inputs[1].default_value = (
        *rng.choice(
            [
                (0.48, 0.43, 0.39),
                (0.36, 0.34, 0.33),
                (0.59, 0.53, 0.48),
                (0.33, 0.35, 0.37),
            ]
        ),
        1,
    )
    mix.inputs[2].default_value = (0.079, 0.104, 0.128, 1)
    t.links.new(win, mix.inputs[0])
    t.links.new(mix.outputs[0], p.inputs[0])
    p.inputs["Emission Color"].default_value = (0.33, 0.41, 0.53, 1)
    p.inputs["Emission Strength"].default_value = 0.23
assert not b.data.libraries
b.ops.wm.save_as_mainfile(
    filepath=str(Path("engineering/film-work/final.blend").resolve()), compress=True
)
