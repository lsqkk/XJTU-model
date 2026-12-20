"""Run on the verified pre-lake backup, writing a separate candidate."""

from mathutils import Vector
import bpy as b
import math
import random
import json
import numpy as np
from math import sin, cos, pi, hypot, atan2
from pathlib import Path

s = b.context.scene
assert "Exterior" not in b.data.collections and not b.data.libraries
coll = b.data.collections.new("Exterior")
s.collection.children.link(coll)
banks, routes, trees, structures = json.load(open("exterior-map.json"))
rng = random.Random(901)
U = rng.uniform


def obj(name, data):
    o = b.data.objects.new("Exterior · " + name, data)
    coll.objects.link(o)
    return o


def mat(name, c, rough=0.7, scale=0, strength=0.13):
    m = b.data.materials.new("Exterior · " + name)
    m.use_nodes = True
    t = m.node_tree
    n = t.nodes.new
    link = t.links.new
    p = next(q for q in t.nodes if q.type == "BSDF_PRINCIPLED")
    p.inputs[0].default_value = (*c, 1)
    p.inputs["Roughness"].default_value = rough
    if scale:
        tex = n("ShaderNodeTexCoord")
        a = n("ShaderNodeTexNoise")
        a.inputs["Scale"].default_value = scale
        link(tex.outputs["Object"], a.inputs[0])
        a.inputs["Detail"].default_value = 4
        ramp = n("ShaderNodeValToRGB")
        for e, v, k in zip(ramp.color_ramp.elements, [0.24, 0.76], [0.64, 1.28]):
            e.position = v
            e.color = (*(x * k for x in c), 1)
        link(a.outputs[0], ramp.inputs[0])
        link(ramp.outputs[0], p.inputs[0])
        bump = n("ShaderNodeBump")
        bump.inputs["Strength"].default_value = strength
        bump.inputs["Distance"].default_value = 0.035
        link(a.outputs[0], bump.inputs["Height"])
        link(bump.outputs[0], p.inputs["Normal"])
    return m


water = mat("Lake", (0.046, 0.112, 0.082), 0.19, 2.8, 0.34)
bs = next(q for q in water.node_tree.nodes if q.type == "BSDF_PRINCIPLED")
bs.inputs["IOR"].default_value = 1.333
t = water.node_tree
noise = next(n for n in t.nodes if n.type == "TEX_NOISE")
wave = t.nodes.new("ShaderNodeVectorMath")
wave.operation = "MULTIPLY"
wave.inputs[1].default_value = (0.27, 1, 1)
t.links.new(noise.inputs[0].links[0].from_socket, wave.inputs[0])
t.links.new(wave.outputs[0], noise.inputs[0])
stone = mat("Bank", (0.24, 0.21, 0.17), 0.82, 1.4)
slab = mat("Granite", (0.51, 0.477, 0.419), 0.71, 0.65)
gray = mat("Border", (0.241, 0.253, 0.26), 0.68, 1.6)
roof = mat("Tile", (0.068, 0.076, 0.088), 0.58, 4)
red = mat("Timber", (0.235, 0.045, 0.026), 0.58, 2)
paint = mat("Lime", (0.72, 0.7, 0.61))
yellow = mat("Ochre", (0.67, 0.39, 0.065))
reed = mat("Sedge", (0.13, 0.196, 0.041), 0.88, 1)
grass = mat("Meadow", (0.105, 0.147, 0.045), 0.83, 0.13)
pool = mat("Basin", (0.29, 0.39, 0.41), 0.29, 2)


def find(prefix):
    return next(o for o in s.objects if o.name.startswith(prefix))


lake = find("20 兴庆宫")
lake.data.materials[0] = water
lake.data.materials[1] = grass
old = find("36 兴庆宫")
for v in old.data.vertices:
    if 535 < v.co.y < 625:
        v.co.x *= 0.9
        v.co.y = 642 + (v.co.y - 579) * 0.56
    elif v.co.y > 625:
        v.co.y += 69
old.data.update()
for i, m in enumerate(old.data.materials):
    if m.name == "water":
        old.data.materials[i] = pool
V = []
F = []
M = []
slots = []


def face(v, m):
    i = len(V)
    V.extend(v)
    F.append(tuple(range(i, len(V))))
    if m not in slots:
        slots.append(m)
    M.append(slots.index(m))


def finish(name):
    if not F:
        return
    me = b.data.meshes.new(name)
    me.from_pydata(V, [], F)
    for m in slots:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", M)
    me.update()
    obj(name, me)
    print(name, len(F), flush=True)
    V.clear()
    F.clear()
    M.clear()
    slots.clear()


def box(x, y, z, w, d, h, m, a=0):
    u, v = cos(a), sin(a)
    p = [
        (x + i * w * u / 2 - j * d * v / 2, y + i * w * v / 2 + j * d * u / 2, z)
        for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    ]
    q = [(X, Y, z + h) for X, Y, _ in p]
    face(q, m)
    if h > 0.008:
        for i in range(4):
            face([p[i - 1], p[i], q[i], q[i - 1]], m)


def ground(y):
    return (
        3.8 if y < -130 else 0.8 + (-64 - y) * 3 / 66 if y < -64 else max(-5.5, -y / 80)
    )


def strip(A, B, w, z, m, off=0):
    x, y = A
    X, Y = B
    length = hypot(X - x, Y - y)
    if length < 0.01:
        return
    u, v = (y - Y) / length, (X - x) / length
    face(
        [
            (i + u * (off + k * w), j + v * (off + k * w), ground(j) + z)
            for i, j, k in [(x, y, -0.5), (X, Y, -0.5), (X, Y, 0.5), (x, y, 0.5)]
        ],
        m,
    )


for p in banks:
    for (x, y), (X, Y) in zip(p, p[1:]):
        length = hypot(X - x, Y - y)
        a = atan2(Y - y, X - x)
        box((X + x) / 2, (Y + y) / 2, -5.49, length + 0.17, 0.72, 0.44, stone, a)
        box((X + x) / 2, (Y + y) / 2, -5.05, length + 0.2, 0.86, 0.09, gray, a)
        if sin(x * 0.08) + cos(y * 0.077) > 0.42:
            for j in range(int(length * 3)):
                k = U(0, 1)
                r = U(0.16, 0.6)
                xx = x + k * (X - x) + U(-0.66, 0.66)
                yy = y + k * (Y - y) + U(-0.66, 0.66)
                for i in range(4):
                    u, v = cos(i * 1.57), sin(i * 1.57)
                    face(
                        [
                            (xx - r * v * 0.42, yy + r * u * 0.42, -5.41),
                            (xx + r * v * 0.42, yy - r * u * 0.42, -5.41),
                            (xx + u * r, yy + v * r, -5 + r),
                        ],
                        reed,
                    )
finish("Shore")
for p, w, bridge in routes:
    for (x, y), (X, Y) in zip(p, p[1:]):
        length = hypot(X - x, Y - y)
        if length < 0.1:
            continue
        a = atan2(Y - y, X - x)
        if bridge and 530 < y < 1180 and abs(x) < 390:
            box((x + X) / 2, (y + Y) / 2, -5.45, length + 0.3, w + 0.6, 0.53, stone, a)
            for j in [-1, 1]:
                for z in [-4.93, -4.12]:
                    box(
                        (x + X) / 2 - j * w * 0.5 * sin(a),
                        (y + Y) / 2 + j * w * 0.5 * cos(a),
                        z,
                        length,
                        0.16,
                        0.15,
                        gray,
                        a,
                    )
                for i in range(math.ceil(length / 2)):
                    k = i / math.ceil(length / 2)
                    box(
                        x + k * (X - x) - j * w * 0.5 * sin(a),
                        y + k * (Y - y) + j * w * 0.5 * cos(a),
                        -4.95,
                        0.18,
                        0.18,
                        1,
                        slab,
                        a,
                    )
        elif w < 8:
            strip((x, y), (X, Y), w, 0.063, slab)
        else:
            for side in [-1, 1]:
                strip((x, y), (X, Y), 0.15, 0.09, paint, side * (w * 0.5 - 0.36))
                strip((x, y), (X, Y), 1.85, 0.051, gray, side * (w * 0.5 + 1))
                if w >= 11:
                    for i in range(0, int(length) - 3, 9):
                        strip(
                            (x + i * cos(a), y + i * sin(a)),
                            (x + (i + 3) * cos(a), y + (i + 3) * sin(a)),
                            0.14,
                            0.094,
                            paint,
                            side * 3.3,
                        )
finish("Street and bridge details")
box(0, 497, -5.48, 151, 29, 0.12, slab)
box(0, 625, -5.48, 17, 207, 0.141, slab)
box(0, 642, -5.46, 136, 7, 0.111, slab)
for j in [-1, 1]:
    for x in [6, 8.2, 20]:
        box(j * x, 571, -5.34, 0.36 if x < 10 else 3.6, 90, 0.007, gray)
    box(j * 40, 495, -5.36, 9, 9, 0.29, stone)
    box(j * 40, 495, -5.07, 7, 7, 0.25, reed)
    for x in [14, 15, 16, 17, 18, 19, 20]:
        box(j * x, 465, -5.39, 0.48, 29, 0.003, paint)
    for x in range(24, 76, 4):
        box(j * x, 508, -5.49, 0.38, 0.38, 3.6, red)
for y in range(538, 618, 12):
    box(0, y, -5.33, 2.4, 4, 0.3, stone)
    box(0, y, -5.03, 2.2, 3.8, 0.37, reed)
    for i in range(20):
        box(U(-1, 1), y + U(-1.8, 1.8), -4.66, 0.28, 0.29, U(0.08, 0.27), yellow)
for i in range(96):
    a = i * pi / 48
    for r, m in [(31, gray), (32, slab), (37, gray)]:
        x, y = r * cos(a), 642 + r * 0.56 * sin(a)
        box(
            x,
            y,
            -5.29,
            0.067 * r * hypot(sin(a), 0.56 * cos(a)),
            0.35,
            0.08,
            m,
            atan2(0.56 * cos(a), -sin(a)),
        )


def hall(x, y, z, w, d, h):
    box(x, y, z, w * 0.84, d * 0.8, h, red)
    for i in range(-3, 4):
        box(x + i * w * 0.13, y - d * 0.41, z, w * 0.103, 0.2, h * 0.81, roof)
    for j in range(12):
        k = j / 12
        box(
            x,
            y,
            z + h + 3.8 * k * k,
            w * (1 - 0.25 * k),
            d * (1 - k),
            0.16 + 0.64 * k,
            roof,
        )
    box(x, y, z + h + 3.8, w * 0.77, 0.46, 0.35, gray)


for j in [-1, 1]:
    hall(j * 75, 510, -5.45, 9, 9, 4.4)
hall(64, 989, 2.88, 38, 26, 4)
hall(64, 989, 10.5, 29, 19, 3)
hall(162, 745, 2.86, 22, 20, 2)
finish("Garden axis")
# Extend along mapped residential blocks beyond the previous cutoff.
walls = [
    b.data.materials["District · " + x]
    for x in ("warm stone", "ivory", "cool concrete", "sand")
]
glass = b.data.materials["District · sky"]
for p, n in structures:
    if p[0] == p[-1]:
        p = p[:-1]
    if len(p) < 3:
        continue
    h = 3.2 * (n or rng.choice([6, 9, 15, 21, 25]))
    if not n and min(np.ptp(np.array(p), axis=0)) > 11 and h >= 64:
        h *= 1.64
    m = rng.choice(walls)
    face([(x, y, h - 5.5) for x, y in p], gray)
    for (x, y), (X, Y) in zip(p, p[1:] + p[:1]):
        length = hypot(X - x, Y - y)
        if length < 0.2:
            continue
        face([(x, y, -5.6), (X, Y, -5.6), (X, Y, h - 5.5), (x, y, h - 5.5)], m)
        if length > 6 and abs(X - x) > abs(Y - y):
            for i in range(int(h / 3.2)):
                z = -4.6 + 3.2 * i
                dy = 0.085
                face(
                    [
                        (x, y - dy, z),
                        (X, Y - dy, z),
                        (X, Y - dy, z + 1.55),
                        (x, y - dy, z + 1.55),
                    ],
                    glass,
                )
finish("North blocks")
for o in b.data.collections["外围植被"].objects:
    x, y, z = o.location
    if 482 < y < 1178 and abs(x) < 387:
        o.hide_render = o.hide_viewport = True
proto = next(
    o
    for o in s.objects
    if o.name.startswith("Film · Grove") and len(o.data.vertices) == 5350
)
available = [
    m
    for m in b.data.meshes
    if m.name in ("tree02", "tree12", "tree22", "tree32", "tree42")
]


def plant(x, y, h, detail):
    me = (
        b.data.meshes[rng.choice(["Plane0", "Alder", "Beech", "Alder"])]
        if detail
        else rng.choice(available)
    )
    o = obj("Canopy", me)
    o.rotation_euler.z = U(0, 6.28)
    k = (
        h / (max(v[2] for v in proto.bound_box) - min(v[2] for v in proto.bound_box))
        if detail
        else h
    )
    o.scale = (k * U(1.02, 1.41), k * U(1.00, 1.32), k)
    o.location = (x, y, ground(y) - 0.03)


for x, y, h, inside in trees:
    plant(x, y, h, inside)
for j in [-1, 1]:
    for y in range(531, 616, 9):
        plant(j * 15, y, U(9, 14), True)
    for x in range(24, 190, 10):
        plant(j * x, 483, U(10, 16), True)
cars = [
    o.data
    for o in s.objects
    if o.name.startswith("X4 · 驻车") and o.type == "MESH" and 4 < o.dimensions.y < 5.4
]


def vehicle(x, y, z, a):
    o = obj("Traffic", rng.choice(cars))
    o.location = x, y, z
    o.rotation_euler.z = a + U(-0.018, 0.018)


for j in [-1, 1]:
    for lane in range(3):
        y = 462 + j * (2.3 + lane * 3.73)
        for x in range(-369, 371, 10):
            if abs(x) > 22 and rng.random() < (0.43 if abs(x) < 120 else 0.22):
                vehicle(x + U(-1.4, 1.4), y + U(-0.23, 0.23), -5.31, j * pi / 2)
            if lane and abs(x) > 20:
                box(x, y - j * 1.8, -5.30, 4, 0.14, 0.004, paint)
    for x in range(24, 380, 11):
        plant(j * x, 479, U(12, 19), True)
        plant(j * x, 443, U(12, 20), True)
    for y in range(-232, 1140, 14):
        # Follow the mapped twin carriageways, avoiding the junction at Xianning Road.
        if abs(y - 462) < 32:
            continue
        axis = (403 if j > 0 else -405) + max(0, y - 462) * 0.005
        plant(axis + j * 17, y, U(10, 17), True)
    for x in [-1, 1]:
        for y in range(525, 617, 7):
            plant(j * 27 + U(-3, 3), y + U(-2, 2), U(6, 14), True)
    for k in range(9):
        box(j * (23 + 5.9 * k), 497, -5.35, 0.09, 20, 0.004, gray)
    for k in range(6):
        box(j * 46, 487 + k * 3, -5.35, 56, 0.09, 0.004, gray)
    for y in (493, 534, 611, 671, 716):
        for i in range(3):
            box(j * (8 + i * 0.32), y, -5.33, 0.23, 4, 0.022, gray)
for p, w, bridge in routes:
    if w < 11:
        continue
    for (x, y), (X, Y) in zip(p, p[1:]):
        if max(abs(x), abs(X)) < 385 or abs(Y - y) < 20 or abs(x) > 780:
            continue
        length = hypot(X - x, Y - y)
        a = atan2(Y - y, X - x)
        for i in range(12, int(length) - 9, 17):
            xx = x + i * cos(a)
            yy = y + i * sin(a)
            if abs(yy - 465) < 26 or rng.random() < 0.47:
                continue
            vehicle(xx, yy, ground(yy) + 0.06, a - pi / 2)
finish("Crossings and paving")
# Additional concave shoreline canopy pockets and clipped entry hedges.
for j in [-1, 1]:
    for y in range(530, 613, 3):
        box(j * 10.6, y, -5.48, 1.35, 3.1, U(0.82, 1.15), reed)
    for x in range(26, 76, 3):
        box(j * x, 505, -5.46, 3.12, 1.5, U(0.92, 1.34), reed)
for x, y in [
    (-109, 591),
    (-126, 602),
    (-104, 603),
    (-98, 666),
    (-82, 689),
    (57, 696),
    (88, 679),
    (106, 678),
    (-89, 563),
]:
    for i in range(6):
        plant(x + U(-6, 6), y + U(-6, 6), U(10, 19), True)
finish("Hedges")

# Two nested map outlines at the ceremonial gate used to produce apartment walls.
# Drop only the enclosed faces, including their window inserts.
for block in (find("18 西安"), b.data.objects["City · Bays"]):
    me = block.data
    xyz = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", xyz)
    x, y, z = xyz.reshape(-1, 3).T
    ids = np.flatnonzero((abs(x) < 17) & (y > 720) & (y < 755))
    if len(ids):
        import bmesh

        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.verts[int(i)] for i in ids], context="VERTS")
        bm.to_mesh(me)
        bm.free()
        me.update()
box(0, 736, -5.52, 35, 27, 0.36, stone)
for j in [-1, 1]:
    for i in range(12):
        box(j * 19, 726 + i * 1.9, -5.46, 0.38, 0.38, 1.3, slab)
    box(j * 19, 736, -4.2, 0.26, 22, 0.16, slab)
    for k in range(6):
        box(j * (19 + k * 1.5), 727, -5.45, 1.45, 5, 0.36, gray)
    for x in (34, 68):
        box(x * j, 496, -5.34, 5, 6, 0.18, gray)
        box(x * j, 496, -5.16, 4, 5, 0.42, reed)
for k in range(3):
    box(0, 488 + k * 1.2, -5.35, 22, 1.2, 0.06 + 0.06 * k, gray)
# Approximate fountain bases in the western pool, DJI 0832.
for x in (-160, -157):
    for k in range(10):
        a = k * pi / 5
        box(x + 1.1 * cos(a), 620 + 1.1 * sin(a), -5.43, 0.16, 0.16, 0.14, stone)
finish("Lakeside platform")

# Match the mapped east frontage to the apparent roof heights in DJI 0848.
# Apply the same vertical transform to the pre-existing window inserts.
for x0, x1, y0, y1, top in [
    (445, 469, -183, -111, 82),
    (518, 564, -261, -221, 88),
    (520, 558, -310, -274, 89),
    (434, 493, 58, 84, 83),
    (439, 478, 160, 192, 79),
]:
    for block in (find("18 西安"), b.data.objects["City · Bays"]):
        me = block.data
        xyz = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", xyz)
        x, y, z = xyz.reshape(-1, 3).T
        mask = (x > x0) & (x < x1) & (y > y0) & (y < y1)
        if not mask.any():
            continue
        if block.name.startswith("18 "):
            base = ground((y0 + y1) / 2)
            factor = min(2.15, (top - base) / (max(z[mask]) - base))
        z[mask] = base + (z[mask] - base) * factor
        me.vertices.foreach_set("co", xyz)
        me.update()
# Gate court, central planting and visitor groups.
box(0, 499, -5.35, 12, 8, 0.21, gray)
box(0, 499, -5.14, 10, 6, 0.36, reed)
for row in range(3):
    box(0, 497 + row * 1.7, -4.78, 9.5, 1.6, 0.32, red if row != 1 else yellow)
for j in [-1, 1]:
    for x in range(19, 72, 3):
        box(j * x, 510, -1.67, 0.12, 4.9, 0.14, gray)
    box(j * 75, 499, -5.52, 2.8, 21, 3.3, slab)
    box(j * 75, 499, -2.22, 3.7, 21, 0.55, roof)
    box(j * 95, 489, -5.52, 39, 2, 3.1, slab)
    box(j * 95, 489, -2.42, 39, 2.8, 0.53, roof)
    for x in range(81, 113, 7):
        plant(j * x, 484, U(6, 10), True)
finish("Entrance court")
people = [
    o
    for o in s.objects
    if "师生" in o.name
    and o.type == "MESH"
    and not o.hide_render
    and 1.5 < o.dimensions.z < 1.94
]
if people:
    for i in range(102):
        x, y = (
            (rng.choice([-1, 1]) * U(6.8, 27), U(488, 505))
            if i < 64
            else (rng.choice([-1, 1]) * U(2, 7), U(535, 610))
        )
        src = rng.choice(people)
        o = obj("Visitor", src.data)
        o.scale = src.scale
        o.rotation_euler = src.rotation_euler
        o.rotation_euler.z = U(0, 6.28)
        o.location = (
            x,
            y,
            -5.34 - min((o.matrix_basis.to_3x3() @ Vector(v)).z for v in src.bound_box),
        )


views = json.load(open("exterior-views.json"))
for name, (x, y, z, yaw, pitch, f) in views.items():
    if name == "832-34":
        continue
    if name == "831-97":
        pitch += 0.44
    if name == "848-4":
        yaw -= 0.6
    cam = obj(name, b.data.cameras.new(name))
    cam.location = (x, y, z)
    cam.rotation_euler = (math.radians(90 - pitch), 0, -math.radians(yaw))
    cam.data.clip_end = 4700
    cam.data.lens = f * 36 / 800
assert not b.data.libraries and s.frame_end == 432
b.ops.wm.save_as_mainfile(
    filepath=str(Path("lake-candidate.blend").resolve()), compress=True
)
