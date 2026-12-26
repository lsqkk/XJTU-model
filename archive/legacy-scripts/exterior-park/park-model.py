"""Incremental Xingqing Palace model. Read the pre-survey backup only."""

import bpy as b
import bmesh
import json
import random
import sys
from pathlib import Path
from math import sin, cos, pi, hypot, radians, sqrt
import numpy as np
from mathutils import Matrix, Vector

root = Path(".cache/park")
s = b.context.scene
version = int(sys.argv[sys.argv.index("--") + 1])
assert "Park survey" not in b.data.collections
coll = b.data.collections.new("Park survey")
s.collection.children.link(coll)
rng = random.Random(831)
U = rng.uniform


def obj(name, data):
    o = b.data.objects.new("Park · " + name, data)
    coll.objects.link(o)
    return o


def find(pref):
    return next(o for o in s.objects if o.name.startswith(pref))


def disable(o):
    o.hide_render = o.hide_viewport = True


def mat(name, col, rough=0.64, texture=None, bump=0.14, metal=0):
    m = b.data.materials.new("Park · " + name)
    m.use_nodes = True
    t = m.node_tree
    bs = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs[0].default_value = (*col, 1)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    if texture:
        im = b.data.images.load(
            str((root / (texture + ".png")).resolve()), check_existing=True
        )
        im.pack()
        im.filepath = "//park-textures/" + texture + ".png"
        tex = t.nodes.new("ShaderNodeTexImage")
        tex.image = im
        mix = t.nodes.new("ShaderNodeMixRGB")
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 1
        mix.inputs[2].default_value = (*col, 1)
        t.links.new(tex.outputs[0], mix.inputs[1])
        t.links.new(mix.outputs[0], bs.inputs[0])
        n = t.nodes.new("ShaderNodeBump")
        n.inputs["Strength"].default_value = bump
        n.inputs["Distance"].default_value = 0.022
        t.links.new(tex.outputs[0], n.inputs["Height"])
        t.links.new(n.outputs[0], bs.inputs["Normal"])
    return m


def photo(key, tone=1, rough=0.66):
    return mat(key, (tone,) * 3, rough, key)


tablet = photo("tablet", 1.16)
ribbon = photo("ribbon")
bracket = photo("bracket", 1.25)
beam = photo("beam", 1.54)
door = photo("door", 1.65)
rail = photo("rail", 1.2)
pantile = photo("pantile", 0.51)
tile = photo("roof", 0.61)
long = photo("pavilion", 1.3)
paving = photo("granite", 0.84)
lawn = photo("lawn", 0.62)
flower = photo("flower")
lotus = photo("lotus", 0.75)
red = mat("Lacquer", (0.18, 0.037, 0.025), 0.61)
umber = mat("Truss", (0.064, 0.012, 0.008))
black = mat("Recess", (0.016, 0.009, 0.007))
gold = mat("Gilt", (0.74, 0.40, 0.10), 0.34, metal=0.54)
ridge = mat("Ridge", (0.052, 0.056, 0.061), 0.61)
stone = mat("Stone", (0.39, 0.36, 0.318))
light = mat("Limestone", (0.64, 0.61, 0.565))
gray = mat("Edge", (0.22, 0.219, 0.206))
iron = mat("Steel", (0.107, 0.112, 0.118), 0.31, metal=0.73)
chalk = mat("White", (0.73, 0.72, 0.66))
amber = mat("Lane", (0.72, 0.41, 0.057))
V = []
F = []
M = []
UV = []
slots = []


def face(p, m, uv=None):
    j = len(V)
    V.extend(p)
    F.append(tuple(range(j, j + len(p))))
    if m not in slots:
        slots.append(m)
    M.append(slots.index(m))
    UV.extend(uv if uv is not None else [(0, 0), (1, 0), (1, 1), (0, 1)][: len(p)])


def finish(name):
    if not V:
        return
    me = b.data.meshes.new(name)
    me.from_pydata(V, [], F)
    for m in slots:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", M)
    me.update()
    me.uv_layers.new().data.foreach_set("uv", np.array(UV, dtype="f").ravel())
    obj(name, me)
    print(name, len(F), flush=True)
    for a in (V, F, M, UV, slots):
        a.clear()


def box(x, y, z, w, d, h, m, a=0, uv=None):
    u, v = cos(a), sin(a)
    p = [
        (x + i * w * u / 2 - j * d * v / 2, y + i * w * v / 2 + j * d * u / 2, z)
        for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    ]
    q = [(X, Y, z + h) for X, Y, _ in p]
    face(q, m, uv)
    if h > 0.003:
        for i in range(4):
            face([p[i - 1], p[i], q[i], q[i - 1]], m)


def panel(x, y, z, w, h, m, j=-1):
    face(
        [
            (x + j * w / 2, y, z),
            (x - j * w / 2, y, z),
            (x - j * w / 2, y, z + h),
            (x + j * w / 2, y, z + h),
        ],
        m,
    )


def pole(A, B, r, m, n=8, r2=None):
    a = Vector(A)
    b = Vector(B)
    u = (b - a).normalized()
    v = u.orthogonal().normalized()
    w = u.cross(v)
    for i in range(n):
        f, g = [v * cos(t * 2 * pi / n) + w * sin(t * 2 * pi / n) for t in (i, i + 1)]
        face(
            [
                tuple(a + f * r),
                tuple(a + g * r),
                tuple(b + g * (r2 or r)),
                tuple(b + f * (r2 or r)),
            ],
            m,
        )


def column(x, y, z, r, h, m, n=14):
    pole((x, y, z), (x, y, z + h), r, m, n)


def roof(x, y, z, w, d, h, end, detail=False, fin=False):
    # Four swept surfaces between the eave and ridge.
    for side in range(4):

        def pt(u, t):
            W = w / 2 - (w - end) * 0.5 * t
            D = d / 2 * (1 - t)
            X, Y = [(u * W, -D), (W, u * D), (-u * W, D), (-W, -u * D)][side]
            return (
                x + X,
                y + Y,
                z
                + h * (0.34 * t + 0.66 * t * t)
                + (0.074 * d) * (abs(u) ** 5) * (1 - t) ** 2,
            )

        length = w if side % 2 == 0 else d
        N = max(12, int(length / 0.21)) if detail else 18
        for i in range(N):
            a, c = 2 * i / N - 1, 2 * (i + 1) / N - 1
            for k in range(9):
                t, T = k / 9, (k + 1) / 9
                face(
                    [pt(a, t), pt(c, t), pt(c, T), pt(a, T)],
                    tile,
                    [
                        (i * 0.061, t),
                        ((i + 1) * 0.061, t),
                        ((i + 1) * 0.061, T),
                        (i * 0.061, T),
                    ],
                )
                if detail or i == 0:
                    pole(pt(a, t), pt(a, T), 0.046 if i else 0.145, ridge, 6)
            P, Q = pt(a, 0), pt(c, 0)
            face(
                [(P[0], P[1], P[2] - 0.27), (Q[0], Q[1], Q[2] - 0.27), Q, P],
                ribbon,
                [
                    (i * length / N / 2.9, 0),
                    ((i + 1) * length / N / 2.9, 0),
                    ((i + 1) * length / N / 2.9, 1),
                    (i * length / N / 2.9, 1),
                ],
            )
            face(
                [
                    (x, y, z - 0.28),
                    (P[0], P[1], P[2] - 0.27),
                    (Q[0], Q[1], Q[2] - 0.27),
                ],
                umber,
            )
            if detail:
                pole(P, (P[0], P[1], P[2] - 0.08), 0.067, ridge, 8)
    box(x, y, z + h - 0.06, end + 0.4, 0.38, 0.39, ridge)
    for j in (-1, 1):
        last = (x + j * end / 2, y, z + h)
        for k in range(1, 12):
            t = k / 11
            P = (
                x + j * (end / 2 + 0.32 * sin(pi * t) - 0.45 * t * t),
                y,
                z + h + 1.14 * t,
            )
            pole(last, P, 0.29 * (1 - 0.75 * t), gold if fin else ridge, 9)
            last = P


def hall(x, y, z, w, d, h, bays, main=False):
    step = w / bays
    for j in (-1, 1):
        for i in range(bays + 1):
            X = x - w / 2 + i * step
            Y = y + j * d / 2
            column(X, Y, z, 0.32, h, red, 24)
            column(X, Y, z, 0.43, 0.29, stone)
            for k in range(4):
                box(
                    X,
                    Y,
                    z + h - 1.36 + 0.29 * k,
                    0.54 + k * 0.31,
                    0.8 + 0.22 * k,
                    0.29,
                    umber,
                )
            panel(X, Y + j * 0.8, z + h - 1.42, 1.53, 1.27, bracket, j)
            if i == bays:
                continue
            C = X + step / 2
            box(C, Y, z + h - 1.42, step, 0.54, 1.33, umber)
            panel(C, Y + j * 0.31, z + h - 1.42, step, 1.35, beam, j)
            panel(C, Y + j * 0.32, z + h - 2.39, step, 0.97, rail, j)
            box(C, Y, z + h - 2.42, step, 0.32, 0.12, red)
            if abs(C - x) < 0.5:
                box(C, Y + j * 0.61, z + h - 1.44, 3.17, 0.17, 1.32, umber)
                panel(
                    C,
                    Y + j * 0.707,
                    z + h - 1.435,
                    3.15,
                    1.30,
                    tablet if main else long,
                    j,
                )
            if main:
                column(C, Y - j * 0.65, z + h - 3.29, 0.44, 0.66, red, 18)
                column(C, Y - j * 0.65, z + h - 3.43, 0.18, 0.14, gold)
                if i in (0, 1, bays - 1, bays - 2):
                    box(C, y + j * 1.45, z, step, 0.3, h - 1, umber)
                    for member_index in range(5):
                        panel(
                            C + (member_index - 2) * step / 5,
                            y + j * 1.61,
                            z + 0.12,
                            step / 5,
                            h - 2.15,
                            door,
                            j,
                        )
    for j in [-1, 1]:
        if main:
            box(x + j * w / 2, y, z, 0.48, d, h - 0.2, red)
        for k in range(1, 4):
            column(x + j * w / 2, y + (k - 2) * d / 4, z, 0.31, h, red)
    if main:
        roof(x, y, z + h, w + 4.7, d + 4.4, 3.4, w - 9, True)
    else:
        roof(x, y, z + h, w + 6, d + 6, 2.2, w - 6)
        box(x, y, z + h + 1.45, w - 1, d - 2, 2.3, umber)
        roof(x, y, z + h + 3.94, w + 1, d + 1, 3.4, w * 0.44, True, True)


def fence(a, c, z, count):
    x, y = a
    X, Y = c
    for i in range(count + 1):
        u = i / count
        box(x + u * (X - x), y + u * (Y - y), z, 0.22, 0.22, 1.14, light)
    for h in (0.29, 0.85):
        pole((x, y, z + h), (X, Y, z + h), 0.095, light)
    for i in range(count * 4):
        u = i / (count * 4)
        box(x + u * (X - x), y + u * (Y - y), z + 0.24, 0.09, 0.09, 0.64, stone)


disable(find("36 兴庆宫"))
hall(0, 519, -4.78, 31, 10.6, 6.77, 7, True)
box(0, 519, -5.47, 34, 14, 0.69, stone)
for j in (-1, 1):
    for i in range(4):
        box(0, 519 + j * (7.23 + i * 0.38), -5.4, 21, 0.4, 0.61 - 0.145 * i, light)
    for i in range(15):
        X = j * (18.4 + 3.9 * i)
        column(X, 509, -5.38, 0.17, 3.38, red)
        column(X, 512, -5.38, 0.17, 3.38, red)
        box(X, 511.6, -5.4, 3.93, 0.32, 3.28, light)
    box(j * 46, 510, -2.22, 59, 4.8, 0.25, umber)
    for side in [-1, 1]:
        face(
            [
                (j * 16, 510 + side * 2.5, -2),
                (j * 76, 510 + side * 2.5, -2),
                (j * 76, 510, -0.63),
                (j * 16, 510, -0.63),
            ],
            tile,
            [(0, 0), (18, 0), (18, 1), (0, 1)],
        )
    box(j * 46, 510, -0.7, 60, 0.27, 0.28, ridge)
    for X in [40, 75]:
        roof(j * X, 510, -1.52, 9, 8.6, 2.56, 0.4)
    for i in range(2):
        box(j * 17, 514 + i * 1.5, -5.43, 3.8, 2, 3.1, stone, 0.45 * j)
    # Folding crowd barriers from the front elevation.
    for x in [2.3, 6.72, 11.18]:
        X = x * j
        for i in range(13):
            Y = 501 + i * 0.68
            column(X, Y, -5.32, 0.032, 1.16, iron, 6)
            for k in [0, 1]:
                pole(
                    (X, Y, -5.23 + k * 0.96),
                    (X, Y + 0.68, -4.27 - k * 0.96),
                    0.024,
                    iron,
                    5,
                )
        pole((X, 501, -4.17), (X, 509.86, -4.17), 0.04, iron)
finish("South gate")
hall(0, 738, -4.35, 21, 18, 6.92, 5)
box(0, 738, -5.55, 31, 28, 1.2, stone)
for j in [-1, 1]:
    for i in range(7):
        box(0, 738 + j * (14.2 + i * 0.43), -5.5, 19, 0.45, 1.13 - i * 0.16, light)
    fence((j * 14, 725), (j * 14, 751), -4.35, 13)
box(0, 766, -5.5, 35, 23, 0.46, paving)
box(0, 785, -5.52, 28, 17, 0.28, stone)
for j in [-1, 1]:
    fence((j * 13, 778), (j * 13, 792), -5.24, 7)
    fence((j * 13, 792), (0, 793), -5.24, 7)
    fence((j * 17, 756), (j * 17, 777), -5.04, 11)
    for i in range(5):
        box(j * 7, 778 + i * 0.36, -5.42, 9, 0.38, 0.39 - 0.055 * i, light)
box(0, 779, -5.28, 4.4, 3, 0.32, gray)
finish("Double eaves and landing")


# Retire only obsolete entrance pieces, retaining the plaza, paths and planting.
def prune(o, fn):
    me = o.data
    bm = bmesh.new()
    bm.from_mesh(me)
    faces = [f for f in bm.faces if fn(*f.calc_center_median())]
    bmesh.ops.delete(bm, geom=faces, context="FACES")
    bm.to_mesh(me)
    bm.free()
    me.update()


prune(
    find("Exterior · Garden axis"),
    lambda x, y, z: (
        (505 < y < 515 and abs(x) > 20)
        or (y > 675 and abs(x) < 20)
        or (abs(x) < 39 and 619 < y < 663 and z > -5.31)
    ),
)
prune(find("Exterior · Lakeside platform"), lambda x, y, z: y > 700)
prune(find("Exterior · Entrance court"), lambda x, y, z: abs(x) < 9 or (507 < y < 513))
box(0, 499, -5.33, 12, 8, 0.16, stone)
box(0, 499, -5.17, 11, 7.2, 0.58, flower)
# Elliptical basin and central bronze structure.
basin = mat("Fountain", (0.119, 0.167, 0.17), 0.275)
for i in range(144):
    a = pi * i / 72
    t = a + pi / 72

    def ellipse(r, A, z):
        return (r * cos(A), 642 + r * 0.569 * sin(A), z)

    face([(0, 642, -4.98), ellipse(25, a, -4.98), ellipse(25, t, -4.98)], basin)
    for R, r, z, m in [
        (25, 25.9, -4.89, gray),
        (25.9, 29, -5.05, stone),
        (29, 37, -5.17, paving),
    ]:
        face(
            [ellipse(R, a, z), ellipse(r, a, z), ellipse(r, t, z), ellipse(R, t, z)], m
        )
    for R, z, h in [(25, -5.38, 0.49), (25.9, -5.38, 0.49), (37, -5.5, 0.33)]:
        face(
            [
                ellipse(R, a, z),
                ellipse(R, t, z),
                ellipse(R, t, z + h),
                ellipse(R, a, z + h),
            ],
            stone,
        )
for i in range(18):
    a = i * pi / 9
    x, y = 1.66 * cos(a), 642 + 1.66 * sin(a)
    pole(
        (x, y, -5),
        (x * 0.4, 642 + (y - 642) * 0.4, -3.5 + 0.43 * sin(5 * a)),
        0.135,
        iron,
    )
finish("Basin and plaza")
# Xianning West Road: shoulders, cross-hatched no-stopping area and cycle approaches.
asphalt = mat("Road", (0.082, 0.081, 0.088), 0.8)
box(0, 462, -5.309, 21, 27, 0.024, asphalt)
for sign in [-1, 1]:
    for n in range(-20, 21, 4):
        x0 = max(-9, -12 - n)
        x1 = min(9, 12 - n)
        if x1 > x0:
            box(
                (x0 + x1) / 2,
                462 + sign * ((x0 + x1) / 2 + n),
                -5.276,
                (x1 - x0) * sqrt(2),
                0.084,
                0.003,
                amber,
                sign * pi / 4,
            )
    for k in [0, 1]:
        box(sign * 9.5, 462, -5.271, 0.11, 25, 0.003, amber)
        box(0, 462 + sign * 12.5, -5.271, 19, 0.11, 0.003, amber)
    for X in range(22, 375, 8):
        box(X * sign, 462, -5.274, 7.83, 0.42, 0.004, stone)
        for Y in [450.6, 473.4]:
            box(X * sign, Y, -5.265, 8, 0.1, 0.004, chalk)
    for x in range(23, 366, 30):
        for side in [-1, 1]:
            X = x * sign
            Y = 462 + side * 13
            pole((X, Y, -5.46), (X, Y, 3.4), 0.119, iron, 7, 0.065)
            pole((X, Y, 3.15), (X, Y - side * 2.4, 4.07), 0.062, iron)
            box(X, Y - side * 2.4, 3.98, 0.36, 0.94, 0.12, iron)
    for i in range(1, 34):
        X = sign * (22 + i * 1.54)
        box(X, 477, -5.48, 1.5, 0.27, 0.24, stone)
finish("Xianning junction")
# Registration from the September sparse model is trusted near the southern shore only.
plants, coast = json.load(open(root / "plants.json"))
for o in list(b.data.collections["Exterior"].objects):
    x, y, z = o.location
    if o.name.startswith("Exterior · Canopy"):
        if (
            (abs(x) < 22 and 516 < y < 801)
            or (abs(x) < 38 and 713 < y < 782)
            or (-235 < x < 117 and 530 < y < 719 and o.scale.z < 13)
            or (abs(x) < 84 and 486 < y < 516)
        ):
            disable(o)
        elif 485 < y < 1180 and abs(x) < 375:
            o.scale.z *= 1.12
            o.scale.x *= 1.13
            o.scale.y *= 1.13
    if o.name.startswith("Exterior · Visitor") and y < 511 and (abs(x) < 19 or x > 0):
        disable(o)


def tree(mesh, x, y, h, z=-5.54):
    o = obj("Planting", b.data.meshes[mesh])
    o.location = (x, y, z)
    o.scale = (h * U(0.89, 1.22), h * U(0.87, 1.25), h)
    o.rotation_euler.z = U(0, 2 * pi)


for x, y, h, k in plants:
    if abs(x) < 27 and y > 713 and y < 794:
        continue
    if k == "willow":
        tree("Willow", x, y, h)
    elif k == "survey":
        tree(rng.choice(["Alder", "Beech", "Plane0"]), x, y, h)
    else:
        tree("Shrub" + rng.choice("abcd"), x, y, h)
cedar = b.data.meshes["雪松 · 垂枝与针簇"].copy()
cedar.name = "Park cedar"

cedar.transform(Matrix.Translation((-0.68, -388.2, 4.91)))
for j in [-1, 1]:
    for y in range(535, 613, 13):
        o = obj("Cedar", cedar)
        o.location = j * 14.5, y, -5.55
        o.rotation_euler.z = U(0, 6.28)
        u = U(0.77, 1.13)
        o.scale = (u, u, u)
    for i in range(8):
        tree("Shrub" + rng.choice("abcd"), j * U(20, 28), U(700, 757), U(1, 3))
    for y in range(749, 781, 9):
        tree("Willow", j * (22 if j < 0 else 19), y, U(9, 15))
    for x in range(26, 382, 10):
        tree(rng.choice(["Plane0", "Alder"]), x * j, 443 + U(-2, 1), U(14, 21))
        if x > 87:
            tree("Plane0", x * j, 481 + U(-1, 2), U(13, 20))
for x, y in [
    (-28, 714),
    (31, 718),
    (-65, 711),
    (-43, 751),
    (61, 697),
    (-126, 690),
    (-178, 580),
]:
    tree("Willow", x, y, U(11, 15))
# Darker wind-ruffled lake with low-frequency depth variation.
water = find("20 兴庆宫").data.materials[0]
t = water.node_tree
bs = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
bs.inputs["Roughness"].default_value = 0.268
ramp = next(n for n in t.nodes if n.type == "VALTORGB")
for e, c in zip(
    ramp.color_ramp.elements, [(0.023, 0.061, 0.041, 1), (0.081, 0.129, 0.069, 1)]
):
    e.color = c
noise = next(n for n in t.nodes if n.type == "TEX_NOISE")
slow = t.nodes.new("ShaderNodeTexNoise")
slow.inputs["Scale"].default_value = 0.022
slow.inputs["Detail"].default_value = 2
t.links.new(
    next(n for n in t.nodes if n.type == "TEX_COORD").outputs["Object"], slow.inputs[0]
)
t.links.new(slow.outputs[0], ramp.inputs[0])
next(n for n in t.nodes if n.type == "BUMP").inputs["Strength"].default_value = 0.138
noise.inputs["Scale"].default_value = 1.43
# Photo samples on ground surfaces, independent of active camera.
fc = photo("forecourt", 0.92)
walk = photo("walk", 0.86)
box(0, 495.5, -5.35, 152, 27, 0.004, fc)
box(0, 571.5, -5.327, 16, 87, 0.002, walk)
for j in [-1, 1]:
    box(j * 5.9, 570, -5.321, 0.23, 85, 0.002, gray)
    for k in range(16):
        box(j * 5.35, 528 + 5.4 * k, -5.32, 5, 0.026, 0.003, gray)
    for x in range(28, 73, 8):
        tree("Shrubc", j * x, 501, U(0.9, 1.5))
for y in range(539, 615, 12):
    box(0, y, -4.35, 2.38, 4, 0.11, flower)
# Mixed lotus clusters follow the western cove shown in 0831 and 0832.
outline = max(coast, key=len)


def inside(x, y):
    a = False
    for (X, Y), (Q, R) in zip(outline, outline[1:]):
        if (Y > y) != (R > y) and x < (Q - X) * (y - Y) / (R - Y) + X:
            a = not a
    return a


pads = [
    mat("Pad " + str(i), c, 0.55)
    for i, c in enumerate(
        [(0.058, 0.148, 0.06), (0.115, 0.215, 0.07), (0.09, 0.17, 0.096)]
    )
]
for (x, y), (X, Y) in zip(outline, outline[1:]):
    if not (-237 < x < -106 and 563 < y < 680 or -105 < x < -60 and 773 < y < 828):
        continue
    for k in range(int(hypot(X - x, Y - y) * 2.5)):
        f = U(0, 1)
        u = x + (X - x) * f + U(-6, 6)
        v = y + (Y - y) * f + U(-6, 6)
        if not inside(u, v):
            continue
        for i in range(7):
            q = u + U(-1.4, 1.4)
            r = v + U(-1.4, 1.4)
            if not inside(q, r):
                continue
            z = -5.406 + U(0.01, 0.11)
            a = U(0, 6.28)
            d = U(0.17, 0.48)
            for member_index in range(6):
                A = a + member_index
                B = A + 1
                face(
                    [
                        (q, r, z),
                        (q + d * cos(A), r + d * sin(A), z + 0.063),
                        (q + d * cos(B), r + d * sin(B), z + 0.063),
                    ],
                    rng.choice(pads + [lotus]),
                )
finish("Lotus garden and ground finishes")
# Waterfront details on the mapped piers, three small islands and the lakeside stair.
for x, y in [(-28, 862), (-3, 877), (20, 865), (-17, 970), (196, 1009)]:
    for i in range(14):
        a = U(0, 6.28)
        d = U(0, 5)
        tree("Shrubc", x + cos(a) * d, y + sin(a) * d, U(2, 5), -5.19)
for x, y, a in [(-120, 864, 0.6), (117, 866, 1.57)]:
    for j in [-1, 1]:
        for i in range(5):
            X = x + (i - 2) * 5 * cos(a) - j * 4 * sin(a)
            Y = y + (i - 2) * 5 * sin(a) + j * 4 * cos(a)
            box(X, Y, -5.44, 1.85, 4, 0.51, red, a)
            box(X, Y, -4.94, 1.51, 3.55, 0.08, umber, a)
            box(X, Y, -4.86, 1.58, 1.6, 0.29, red, a)
for x, y in [
    (-55, 867),
    (61, 896),
    (72, 936),
    (-78, 931),
    (29, 946),
    (-50, 996),
    (22, 819),
    (-14, 826),
    (75, 850),
]:
    if inside(x, y):
        a = U(-1, 1)
        box(x, y, -5.48, 5.4, 2.34, 0.56, red, a)
        box(x, y, -4.92, 4.5, 2.12, 0.09, stone, a)
        for j in [-1, 1]:
            column(x + j * cos(a), y + j * sin(a), -4.85, 0.073, 1.4, iron)
        box(x, y, -3.45, 3.2, 2.3, 0.19, red, a)
for x, y in [(-160, 620), (-157, 620), (45, 836), (-64, 907)]:
    for i in range(31):
        a = 2 * pi * i / 31
        r = U(0.6, 1.8)
        pole(
            (x, y, -5.4),
            (x + r * cos(a), y + r * sin(a), -5.2 + U(0, 1.4)),
            0.027,
            light,
            4,
            0.009,
        )
finish("Lake details")
# Arched garden crossing at the eastern side of the pavilion.
for k in range(22):
    f = k / 22
    x = 34 + 18 * f
    y = 726 + 2 * f
    z = -4.84 + 2.62 * sin(pi * f)
    box(x, y, z, 0.9, 3.83, 0.24, stone, 0.11)
    for j in [-1, 1]:
        box(x, y + j * 1.78, z, 0.16, 0.16, 1.16, light)
        pole(
            (x, y + j * 1.78, z + 1.09),
            (x + 0.82, y + j * 1.78 + 0.09, -3.75 + 2.62 * sin(pi * (f + 1 / 22))),
            0.114,
            light,
        )
finish("Garden crossing")
# Rectified window bays on vertical faces only, from 0901. Preserve original window meshes.
facades = [photo("facade" + str(i), 0.79) for i in range(8)]
for block in [find("18 西安"), find("Exterior · North blocks")]:
    me = block.data
    uv = me.uv_layers.active or me.uv_layers.new()
    start = len(me.materials)
    for m in facades:
        me.materials.append(m)
    for f in me.polygons:
        if abs(f.normal.z) > 0.1 or len(f.vertices) != 4:
            continue
        vs = [me.vertices[i].co for i in f.vertices]
        z = min(v.z for v in vs)
        h = max(v.z for v in vs) - z
        if h < 4 or (abs(f.center.x) < 395 and 460 < f.center.y < 1150):
            continue
        u = Vector((-f.normal.y, f.normal.x, 0))
        p = min(v.dot(u) for v in vs)
        f.material_index = start + int(abs(f.center.x * 0.83 + f.center.y * 1.29)) % 8
        for idx, v in zip(f.loop_indices, vs):
            uv.data[idx].uv = ((v.dot(u) - p) / 21, (v.z - z) / 49)
    me.update()
# Vary haze with distance rather than washing all the streets out.
for m in b.data.materials:
    if m.name.startswith("District ·") and m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == "MAP_RANGE":
                n.inputs[4].default_value = 0.235
# Distant blocks extend beyond mapped coverage, as a visual envelope only.
for j in [-1, 1]:
    for lane in range(5):
        for i in range(-32, 33):
            x = i * 61 + U(-16, 16)
            y = j * (1760 + lane * 185 + U(-58, 58))
            w = U(26, 57)
            d = U(19, 46)
            h = U(55, 129) if lane < 3 else U(66, 157)
            if abs(x) < 150 and j < 0:
                h *= 0.73
            box(x, y, -6, w, d, h, rng.choice(facades))
            box(x, y, h - 6, w * 0.43, d * 0.55, 4, gray)
    for lane in range(3):
        for i in range(-24, 25):
            x = j * (835 + lane * 130 + U(-34, 34))
            y = i * 64
            h = U(42, 110)
            box(x, y, -6, U(25, 46), U(25, 46), h, rng.choice(facades))
finish("Distant city envelope")
# Architectural details surveyed from numbered ground photographs, retained as 3D components.
carving = photo("carving", 1.12)
gable = photo("gable")
doors = photo("doorway", 1.04)
upper = photo("upper")
blue = photo("blue", 2.4)
blue_sign = photo("blue-sign", 3)
cloud = photo("cloud", 1.6)
octsign = photo("round")
truss = photo("round-truss", 0.93)
slats = photo("round-window", 0.85)
engraved = photo("carved-walk", 0.84)
court = photo("courtyard", 0.85)
concrete = photo("concrete", 1.31)
relief = photo("relief")
ends = photo("eave-end", 0.94)
slate = photo("slate", 0.68)
jade = mat("Glazed tile", (0.037, 0.092, 0.073), 0.32)


def orb(x, y, z, r, h, m, N=16):
    for i in range(N):
        for k in range(8):

            def pt(i, k):
                a = i * 2 * pi / N
                t = (k - 4) * pi / 8
                return (
                    x + r * cos(t) * cos(a),
                    y + r * cos(t) * sin(a),
                    z + h * sin(t),
                )

            face([pt(i, k), pt(i + 1, k), pt(i + 1, k + 1), pt(i, k + 1)], m)


def finial(x, y, z, sz=1):
    for H, r, h in [
        (0.11, 0.47, 0.11),
        (0.25, 0.4, 0.08),
        (0.5, 0.34, 0.24),
        (0.93, 0.23, 0.27),
    ]:
        orb(x, y, z + H * sz, r * sz, h * sz, gold, 22)
    pole((x, y, z + 1 * sz), (x, y, z + 1.72 * sz), 0.175 * sz, gold, 20, 0.008)


def radial(x, y, z, r, R, h, n, m, edges=0):
    # Roof rolls follow the curve. Polygonal corner rise for the square and octagonal structures.
    freq = 144 if n == 0 else n * 24

    def point(i, k, off=0):
        a = i * 2 * pi / freq
        t = k / 10
        phi = (a + pi / n) % (2 * pi / n) - pi / n if n else 0
        rad = (r * (1 - t) + R * t) / cos(phi)
        Z = z + h * (0.28 * t + 0.72 * t * t) + off
        if n:
            Z += edges * (phi * n / pi) ** 4 * (1 - t) ** 2
        return (x + rad * cos(a), y + rad * sin(a), Z)

    for i in range(freq):
        for k in range(10):
            P, Q, A, B = (
                point(i, k),
                point(i + 1, k),
                point(i + 1, k + 1),
                point(i, k + 1),
            )
            face(
                [P, Q, A, B],
                m,
                [
                    (i / 16, k / 10),
                    ((i + 1) / 16, k / 10),
                    ((i + 1) / 16, (k + 1) / 10),
                    (i / 16, (k + 1) / 10),
                ],
            )
            if i % 2 == 0 and k < 9:
                pole(P, B, 0.057 if n != 4 else 0.083, ridge if m != jade else jade, 6)
            if n and i % 24 == 12:
                pole(P, B, 0.17, ridge, 8)
        P, Q = point(i, 0), point(i + 1, 0)
        face(
            [point(i, 0, -0.24), point(i + 1, 0, -0.24), Q, P],
            ends,
            [(i / 10, 0), ((i + 1) / 10, 0), ((i + 1) / 10, 1), (i / 10, 1)],
        )
        face([(x, y, z - 0.44), point(i + 1, 0, -0.24), point(i, 0, -0.24)], umber)
        if i % 2 == 0:
            pole(point(i, 0, -0.17), point(i, 3, -0.39), 0.072, red, 6)
            orb(*point(i, 0, -0.12), 0.059, 0.063, stone, 6)


def wallring(x, y, z, r, h, m, n=8):
    for i in range(n):
        a = (i - 0.5) * 2 * pi / n
        c = (i + 0.5) * 2 * pi / n
        A = (x + r * cos(a), y + r * sin(a))
        B = (x + r * cos(c), y + r * sin(c))
        face([(*A, z), (*B, z), (*B, z + h), (*A, z + h)], m)
        column(*A, z, 0.18, h, red)
        for k in range(1, 6):
            X, Y = (1 - k / 6) * A[0] + k / 6 * B[0], (1 - k / 6) * A[1] + k / 6 * B[1]
            column(X, Y, z + 0.31, 0.035, h - 0.64, red, 6)
        for dz in [0.22, h - 0.33, h - 0.04]:
            pole((*A, z + dz), (*B, z + dz), 0.085, red)
        for k in range(3):
            box(
                A[0],
                A[1],
                z + h - 0.74 + k * 0.24,
                0.42 + 0.26 * k,
                0.46 + 0.25 * k,
                0.21,
                umber,
                a,
            )


def clearplot(x, y, w, d):
    for o in list(coll.objects) + list(b.data.collections["Exterior"].objects):
        if (
            o.name.startswith(("Park · Planting", "Exterior · Canopy", "Park · Cedar"))
            and abs(o.location.x - x) < w
            and abs(o.location.y - y) < d
        ):
            disable(o)


# Green-glazed pavilion within a square raised court.
prune(
    find("Exterior · Garden axis"),
    lambda x, y, z: (130 < x < 185 and y > 711) or (41 < x < 90 and y > 950),
)
for block in [find("18 西安"), find("City · Bays")]:
    me = block.data
    v = np.empty(len(me.vertices) * 3, "f")
    me.vertices.foreach_get("co", v)
    x, y, z = v.reshape(-1, 3).T
    mask = (x > 152) & (x < 173) & (y > 735) & (y < 758)
    z[mask] = -5.5 + (z[mask] + 5.5) * 0.26
    me.vertices.foreach_set("co", v)
    me.update()
clearplot(162, 746, 26, 25)
box(162, 746, -5.6, 50, 51, 1.03, stone)
box(162, 746, -4.57, 45, 46, 1.08, concrete)
for j in [-1, 1]:
    for i in range(7):
        box(162, 746 + j * (23 + i * 0.4), -5.55, 9, 0.46, 2.06 - i * 0.27, stone)
    fence((162 + j * 22, 724), (162 + j * 22, 768), -3.49, 21)
    fence((162 + j * 5, 724), (162 + j * 22, 724), -3.49, 8)
    for k in range(6):
        column(162 + j * 8, 738 + k * 3.2, -3.48, 0.36, 6.7, red)
        column(154 + k * 3.2, 746 + j * 8, -3.48, 0.34, 6.8, red)
    for k in range(5):
        X = 155.6 + k * 3.2
        panel(X, 746 + j * 8.25, 1.69, 3.18, 1.47, blue, j)
        for u in [-1, 1]:
            box(X + u * 1.45, 746 + j * 8.16, 2.54, 0.88, 0.95, 0.48, jade)
radial(162, 746, 3.3, 10.1, 6.1, 1.95, 4, jade, 1.25)
box(162, 746, 4.4, 13.5, 13.5, 2.4, umber)
panel(162, 739.2, 4.71, 12.9, 1.9, blue)
panel(162, 739.14, 4.81, 4.25, 1.69, blue_sign)
radial(162, 746, 6.7, 8.1, 0.24, 5.91, 4, jade, 1.5)
finial(162, 746, 12.59, 1.18)
for i in range(20):
    x = 142 + i * 2
    tree("Shrubc", x, 730, U(1.27, 2.39), -3.5)
    panel(x, 723.84, -3.4, 1.93, 0.56, cloud)
finish("Green pavilion")
# Western courtyard and its elevated front bay.
clearplot(-181, 738, 27, 31)
box(-181, 734, -5.56, 53, 53, 0.22, court)
for j in [-1, 1]:
    box(-181 + j * 17, 744, -5.45, 19, 11, 6.55, light)
    roof(-181 + j * 17, 744, 1.1, 21, 13, 2.9, 14)
    for k in range(6):
        X = -181 + j * (8 + 3.14 * k)
        column(X, 737.8, -5.37, 0.19, 6.8, red)
        panel(X + 1.48 * j, 738.38, -5.25, 2.81, 4.65, doors)
        panel(X + 1.48 * j, 737.59, -0.39, 3.13, 1.27, carving)
box(-181, 740, -5.5, 15.6, 13, 0.9, gray)
for i in range(4):
    box(-181, 733 - i * 0.4, -5.4, 5, 0.44, 0.77 - 0.18 * i, stone)
box(-181, 742, -4.61, 12, 12, 12.48, light)
panel(-181, 735.97, -4.52, 5.41, 5.41, doors)
panel(-181, 735.96, 2.05, 10.74, 4.86, upper)
for j in [-1, 1]:
    for off in [4.39, 6.4]:
        column(-181 + j * off, 734.7, -4.63, 0.277, 12.91, red)
        for k in range(4):
            box(
                -181 + j * off,
                734.71,
                0.82 + k * 0.22,
                0.52 + 0.22 * k,
                0.56 + 0.18 * k,
                0.21,
                umber,
            )
box(-181, 740, 1.22, 15, 14, 0.47, red)
panel(-181, 732.96, 0.95, 15, 0.68, carving)
for i in range(13):
    column(-188 + i * 1.16, 733.1, 1.7, 0.075, 1.03, red)
for z in [1.79, 2.39, 2.71]:
    box(-181, 733.12, z, 14.4, 0.14, 0.11, red)
roof(-181, 740, 7.91, 18.4, 15.6, 3.7, 10, True)
panel(-181, 732.49, 6.47, 5.2, 1.82, gable)
for j in [-1, 1]:
    face([(-181, 732, 11.8), (-181 + j * 4.4, 732, 8.9), (-181, 732, 8.9)], red)
    pole((-181, 731.9, 11.9), (-181 + j * 4.65, 731.9, 8.76), 0.16, ridge)
tree("Alder", -169, 734, 9)
finish("West court")
# Curved bays, balustrade and gilt finials from the round pavilion photographs.
for X, Y, n in [(-144, 777, 0), (177, 882, 8)]:
    clearplot(X, Y, 9, 9)
    box(X, Y, -5.55, 14, 14, 0.69, stone)
    wallring(X, Y, -4.86, 4.33, 5.8, slats)
    radial(X, Y, 1, 6.63, 3, 1.66, n, pantile, 0.71)
    wallring(X, Y, 2.29, 3.12, 3.26, truss)
    for i in range(8):
        a, c = (i - 0.5) * pi / 4, (i + 0.5) * pi / 4
        P = X + 3.73 * cos(a), Y + 3.73 * sin(a)
        Q = X + 3.73 * cos(c), Y + 3.73 * sin(c)
        column(*P, 2.31, 0.098, 1.17, red)
        for z in [2.32, 2.65, 3.24]:
            pole((*P, z), (*Q, z), 0.095, red)
    radial(X, Y, 5.55, 4.72, 0.14, 3.65, n, slate, 0.93)
    finial(X, Y, 9.21, 1.8)
    if not n:
        panel(X, Y - 3.91, 2.59, 1, 2.28, octsign)
        for i in range(10):
            column(X - 6 - i * 2.6, Y + 2, -5.46, 0.151, 4.57, red)
            column(X - 6 - i * 2.6, Y + 5, -5.46, 0.151, 4.57, red)
        roof(X - 17.6, Y + 3.5, -0.93, 28, 5, 1.32, 23)
        fence((X - 7, Y - 6), (X + 7, Y - 6), -4.86, 9)
        tree("Beech", X - 8, Y + 11, 23)
finish("Timber towers")
# Northern waterside hall, its outer gallery and stepped river wall.
clearplot(65, 991, 20, 26)
for j in [-1, 1]:
    for k in range(10):
        column(65 + j * 16.6, 970 + k * 4.41, -5.4, 0.32, 11.43, red)
        if k < 9:
            box(65 + j * 16.21, 972 + k * 4.41, -4.35, 0.3, 4.09, 6.21, umber)
    for k in range(9):
        x = 49 + k * 4
        column(x, 991 + j * 21.9, -5.38, 0.25, 11.4, red)
        panel(x, 991 + j * 22.2, -3.6, 3.73, 5.7, upper, j)
        panel(x, 991 + j * 22.3, 2.2, 3.94, 1.45, carving, j)
roof(65, 991, 4.04, 39, 49, 4.1, 16)
box(65, 991, 7.25, 30, 37, 4.15, red)
for j in [-1, 1]:
    for k in range(8):
        panel(52 + k * 3.72, 991 + j * 18.6, 7.58, 3.5, 3.55, upper, j)
roof(65, 991, 11.4, 35, 43, 5.25, 13)
finish("North hall")
# Preserve the photographed sightlines and refine entrance joins.
clearplot(0, 687, 12, 29)
clearplot(-147, 767, 3.8, 7)
clearplot(43, 705, 6, 16)
clearplot(165, 855, 7, 13)
prune(
    find("Park · South gate"),
    lambda x, y, z: (
        (16 < abs(x) < 18.75 and 512.5 < y < 517 and z < -1.45)
        or (abs(x) < 15 and 500.8 < y < 510.4 and z < -4)
    ),
)
for j in [-1, 1]:
    for i in range(7):
        X = (i - 3) * 31 / 7
        orb(X, 519 + j * 4.65, -0.998, 0.48, 0.44, red, 18)
        for a in range(6):
            column(
                X + 0.064 * cos(a),
                519 + j * 4.65 + 0.064 * sin(a),
                -1.83,
                0.015,
                0.39,
                gold,
            )
    for i in range(6):
        column(j * 15.7, 514 + i * 1.72, -5.22, 0.18, 5.42, red)
    for k in range(3):
        X = j * (2.27 + 4.43 * k)
        for i in range(14):
            y = 502 + i * 0.54
            column(X, y, -5.29, 0.039, 1.05, iron, 7)
            for member_index in [0, 1]:
                pole(
                    (X, y, -5.21 + member_index * 0.91),
                    (X, y + 0.54, -4.3 - member_index * 0.91),
                    0.034,
                    iron,
                    6,
                )
        pole((X, 502, -4.24), (X, 509.7, -4.24), 0.05, iron)
box(0, 501, -5.32, 34, 18, 0.004, court, 0, [(0, 0), (7, 0), (7, 4), (0, 4)])
box(0, 505, -5.306, 1.04, 9, 0.004, engraved, 0, [(0, 0), (1, 0), (1, 3), (0, 3)])
box(0, 738, -4.34, 7.9, 6, 0.25, relief)
for j in [-1, 1]:
    fence((4.4 * j, 734), (4.4 * j, 742), -4.34, 5)
for i in range(7):
    x = U(-1.54, 1.54)
    y = 642 + U(-0.72, 0.72)
    orb(x, y, -4.8, U(0.42, 0.85), U(0.64, 1.73), gray, 9)
finish("Court finishing")
# Small-scale reflectance and relief on wood, tile and dressed stone.
for m in [stone, gray, red, umber, ridge, light, gold, jade, iron, black]:
    t = m.node_tree
    link = t.links.new
    n = t.nodes.new
    bs = next(q for q in t.nodes if q.type == "BSDF_PRINCIPLED")
    wood = m in [red, umber]
    C = bs.inputs[0].default_value[:3]
    tex = n("ShaderNodeTexCoord")
    stretch = n("ShaderNodeVectorMath")
    stretch.operation = "MULTIPLY"
    stretch.inputs[1].default_value = (9, 9, 0.47) if wood else (1, 1, 1)
    link(tex.outputs["Object"], stretch.inputs[0])
    noise = n("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3 if wood else 16
    noise.inputs["Detail"].default_value = 4
    link(stretch.outputs[0], noise.inputs[0])
    ramp = n("ShaderNodeValToRGB")
    for e, k in zip(ramp.color_ramp.elements, [0.47, 1.33]):
        e.color = (*(i * k for i in C), 1)
    link(noise.outputs[0], ramp.inputs[0])
    link(ramp.outputs[0], bs.inputs[0])
    rough = n("ShaderNodeMapRange")
    rough.inputs[3].default_value = max(
        0.19, bs.inputs["Roughness"].default_value - 0.18
    )
    rough.inputs[4].default_value = 0.83
    link(noise.outputs[0], rough.inputs[0])
    link(rough.outputs[0], bs.inputs["Roughness"])
    bump = n("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.009
    bump.inputs["Strength"].default_value = 0.23
    link(noise.outputs[0], bump.inputs["Height"])
    link(bump.outputs[0], bs.inputs["Normal"])
# Build the stone spandrels around the open arch.
prune(find("Park · Garden crossing"), lambda x, y, z: z < -1.95)
for i in range(64):

    def course(i):
        x = 34 + 18 * i / 64
        deck = -4.64 + 2.57 * sin(pi * i / 64)
        arch = -5.55 + 2.86 * sqrt(max(0, 1 - ((x - 43) / 3.35) ** 2))
        return x, deck, arch

    x, z, a = course(i)
    X, Z, A = course(i + 1)
    for j in [-1, 1]:
        y = 726 + (x - 34) / 9 + j * 1.93
        Y = 726 + (X - 34) / 9 + j * 1.93
        face([(x, y, a), (X, Y, A), (X, Y, Z), (x, y, z)], stone)
        face([(x, y, z), (X, Y, Z), (X, Y, Z + 0.12), (x, y, z + 0.12)], light)
    face(
        [
            (x, 726 + (x - 34) / 9 - 1.92, a),
            (X, 726 + (X - 34) / 9 - 1.92, A),
            (X, 726 + (X - 34) / 9 + 1.92, A),
            (x, 726 + (x - 34) / 9 + 1.92, a),
        ],
        gray,
    )
    face(
        [
            (x, 726 + (x - 34) / 9 - 1.92, z),
            (X, 726 + (X - 34) / 9 - 1.92, Z),
            (X, 726 + (X - 34) / 9 + 1.92, Z),
            (x, 726 + (x - 34) / 9 + 1.92, z),
        ],
        stone,
    )
# Relief plinth and perforated garden rock, observed in the hall reference.
rock = mat("Weathered limestone", (0.22, 0.208, 0.178), 0.91)
for dx, dy, z, r, h in [
    (-1.25, 0, -3.2, 0.82, 1.3),
    (0.8, 0.8, -3.3, 1.1, 1.42),
    (0.3, -0.72, -4.8, 1.8, 0.54),
    (1.42, -0.31, -3.7, 0.7, 0.92),
    (-1, 0.47, -2.52, 0.91, 0.64),
    (0.4, 0.55, -2.14, 0.88, 0.43),
]:
    for i in range(12):

        def P(k, A):
            t = k * pi / 8
            return (
                8 + dx + cos(A) * sin(t) * r * U(0.86, 1.12),
                727 + dy + sin(A) * sin(t) * r * U(0.87, 1.13),
                z + h * cos(t),
            )

        A = i * pi / 6
        B = A + pi / 6
        for k in range(8):
            face([P(k, A), P(k + 1, A), P(k + 1, B), P(k, B)], rock)
box(8, 727, -5.48, 5.3, 4.6, 0.37, stone)
# Connect the gable directly into the tiled roof.
for j in [-1, 1]:
    face(
        [
            (-181, 732.08, 11.78),
            (-181 + j * 4.52, 732.08, 8.81),
            (-181 + j * 4.36, 737.1, 8.81),
            (-181, 737.1, 11.36),
        ],
        slate,
    )
panel(-181, 732.07, 8.23, 8.68, 0.7, umber)
finish("Masonry and gable")
# Sparse distant relief visible in the south-facing references.
mount = mat("Distant mountains", (0.144, 0.206, 0.247), 0.96)
for i in range(240):
    x = -8500 + i * 72

    def profile(x):
        return (
            339
            + 93 * sin(x / 930)
            + 46 * cos(x / 450)
            + 22 * sin(x / 153)
            + 12 * cos(x / 82)
        )

    face(
        [
            (x, -8500, 22),
            (x + 72, -8500, 22),
            (x + 72, -8500, profile(x + 72)),
            (x, -8500, profile(x)),
        ],
        mount,
    )
finish("Southern mountain silhouette")
# Maintain clear views of the eaves while preserving the riverside tree belt.
clearplot(152, 719, 5.8, 9)
clearplot(157, 727, 4.6, 11)
clearplot(145, 850, 4, 12)
for o in s.objects:
    if (
        o.type == "MESH"
        and 709 < o.location.y < 730
        and 146 < o.location.x < 161
        and o.dimensions.z > 4
    ):
        o.hide_render = o.hide_viewport = True
# Tighten the photographed balcony repeats on tower envelopes.
for o in [find("Park · Distant city envelope")]:
    for f in o.data.polygons:
        if f.normal.z > 0.7:
            f.material_index = next(
                i for i, m in enumerate(o.data.materials) if m == gray
            )
        elif abs(f.normal.z) < 0.1:
            for i in f.loop_indices:
                uv = o.data.uv_layers.active.data[i].uv
                uv.x *= max(1, min(3, (f.area**0.5) / 21))


# Northern platform paving, amphitheatre steps and the adjacent circular lawn.
clearplot(81, 727, 25, 24)
for i in range(112):
    a = i * pi / 56
    b0 = a + pi / 56

    def arc(r, A, z):
        return (81 + r * cos(A), 727 + 0.94 * r * sin(A), z)

    face(
        [
            arc(19.6, a, -5.104),
            arc(24.2, a, -5.104),
            arc(24.2, b0, -5.104),
            arc(19.6, b0, -5.104),
        ],
        stone,
    )
    face(
        [
            arc(19.4, a, -5.065),
            arc(19.7, a, -5.065),
            arc(19.7, b0, -5.065),
            arc(19.4, b0, -5.065),
        ],
        gray,
    )
tree("Beech", 81, 727, 14.5)
for j in [-1, 1]:
    for k in range(7):
        y = 780 + k * 0.71
        box(j * 8.6, y, -5.28, 11.6, 0.73, max(0.06, 0.69 - 0.085 * k), stone)
    for k in range(16):
        y = 753 + 1.46 * k
        box(j * 13, y, -5.0, 0.04, 1.44, 0.003, gray)
    for x in range(2, 17, 2):
        box(j * x, 773, -5.01, 0.032, 15, 0.003, gray)
    for y in range(754, 775, 3):
        box(j * 7.9, y, -5.011, 15.7, 0.035, 0.003, gray)
    for x in range(2, 16, 3):
        for k in range(2):
            y = 775 + k * 2.2
            box(j * x, y, -5.008, 2.8, 0.055, 0.003, gray)
clearplot(0, 766, 15, 22)
people = [
    o
    for o in s.objects
    if o.type == "MESH"
    and o.name.startswith("Film · Diner")
    and 1.45 < o.dimensions.z < 2.1
]
if people:
    for i in range(32):
        src = rng.choice(people)
        o = obj("Lakeside visitor", src.data)
        o.rotation_euler = src.rotation_euler.copy()
        o.rotation_euler.z = U(0, 6.28)
        o.scale = src.scale.copy()
        o.location = (U(-14, 14), U(753, 788), -5.005)
# Use the combined water tone, with ripple reflections and reduced mottling.
ramp = next(n for n in water.node_tree.nodes if n.type == "VALTORGB")
bs = next(n for n in water.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
for e, c in zip(
    ramp.color_ramp.elements, [(0.023, 0.062, 0.044, 1), (0.036, 0.081, 0.052, 1)]
):
    e.color = c
bs.inputs["Roughness"].default_value = 0.205
n = next(n for n in mount.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
n.inputs["Emission Color"].default_value = (0.212, 0.282, 0.338, 1)
n.inputs["Emission Strength"].default_value = 0.63
n.inputs[0].default_value = (0.26, 0.32, 0.37, 1)
finish("Northern platform and circular lawn")


# The gate reference shows an open east gallery and stone guardian on a plinth.
prune(
    find("Park · South gate"),
    lambda x, y, z: 16.4 < abs(x) < 19.2 and 513 < y < 518 and z < -0.8,
)
prune(
    find("Exterior · Entrance court"),
    lambda x, y, z: abs(x) > 18.5 and abs(x) < 26 and 510 < y < 518,
)
for j in (-1, 1):
    for i in range(5):
        X = j * (17.6 + 2.82 * i)
        for Y in (513, 516.2):
            column(X, Y, -5.44, 0.145, 3.59, red)
    roof(j * 23.4, 514.6, -1.75, 15.1, 5.4, 1.53, 10.8)
    box(j * 19.3, 509.2, -5.44, 1.9, 1.64, 0.33, stone)
    X = j * 19.3
    for dx, dy, h, r, H in [
        (0, 0.34, 0.78, 0.52, 0.54),
        (0, -0.12, 0.84, 0.48, 0.6),
        (0, -0.29, 1.52, 0.47, 0.5),
        (0, -0.49, 1.49, 0.32, 0.332),
        (0, -0.69, 1.42, 0.21, 0.16),
        (-0.31, -0.31, 0.33, 0.19, 0.35),
        (0.31, -0.31, 0.33, 0.19, 0.35),
    ]:
        orb(X + dx, 509.2 + dy, -5.11 + h, r, H, light, 13)
    for i in range(21):
        a = 0.299 * i
        orb(
            X + 0.37 * cos(a),
            509.06 + 0.35 * sin(a),
            -3.6 + 0.25 * cos(2 * a),
            0.12,
            0.135,
            stone,
            9,
        )
    for dx in [-0.28, 0.28]:
        orb(X + dx, 508.77, -4.97, 0.24, 0.115, light, 12)
    for dx in [-0.17, 0.17]:
        orb(X + dx, 508.56, -3.56, 0.077, 0.08, gray, 9)
    for y in [510.9, 511.62, 512.32]:
        box(j * 19.3, y, -5.425, 3.1, 0.72, 0.08, concrete)
finish("Side galleries and stone guardians")


# Rafters, bracket clusters and the sculpted guardrail caps visible in reference 03.
for z, reach in [(3.22, 10.05), (6.65, 8.05)]:
    for j in (-1, 1):
        for i in range(52):
            t = (i - 25.5) / 26
            lift = 1.25 * abs(t) ** 4
            pole(
                (162 + j * reach * t, 746 + j * reach, z + lift - 0.16),
                (
                    162 + j * (reach - 0.96) * t,
                    746 + j * (reach - 0.96),
                    z + lift - 0.27,
                ),
                0.052,
                red,
                6,
            )
            pole(
                (162 + j * reach, 746 + j * reach * t, z + lift - 0.16),
                (
                    162 + j * (reach - 0.96),
                    746 + j * (reach - 0.96) * t,
                    z + lift - 0.27,
                ),
                0.052,
                red,
                6,
            )
        for t in [-0.69, -0.45, -0.21, 0.21, 0.45, 0.69]:
            for h in range(3):
                box(
                    162 + reach * t,
                    746 + j * (reach - 0.75),
                    z - 0.69 + 0.21 * h,
                    0.38 + 0.17 * h,
                    0.62 + 0.22 * h,
                    0.19,
                    jade,
                )
for j in (-1, 1):
    for k in range(9):
        x = 162 + j * (5 + 17 * k / 8)
        column(x, 724, -3.49, 0.145, 1.14, stone)
        orb(x, 724, -2.28, 0.165, 0.227, stone, 18)
    for k in range(7):
        x = 162 + j * (6.5 + 2.2 * k)
        tree("Shruba", x, 725.6, U(1.3, 2.27), -3.49)
finish("Pavilion rafters and balustrade")

# Paving and exposed rafter ends visible in reference photos 07 and 08.
box(-153.6, 767.5, -5.492, 28, 25, 0.045, concrete, 0, [(0, 0), (8, 0), (8, 9), (0, 9)])
for X, Y, sides in [(-144, 777, 0), (177, 882, 8)]:
    for height, radius in [(1, 6.63), (5.55, 4.72)]:
        for i in range(88):
            a = i * 2 * pi / 88
            d = radius / cos((a + pi / 8) % (pi / 4) - pi / 8) if sides else radius
            lift = 0.5 * abs(sin(4 * a)) ** 8 if sides else 0
            pole(
                (
                    X + (d - 0.78) * cos(a),
                    Y + (d - 0.78) * sin(a),
                    height - 0.34 + lift,
                ),
                (X + d * cos(a), Y + d * sin(a), height - 0.18 + lift),
                0.062,
                red,
                6,
            )
        for i in range(8):
            a = i * pi / 4
            r = 4.15 if height < 2 else 3.04
            for k in range(3):
                box(
                    X + r * cos(a),
                    Y + r * sin(a),
                    height - 0.88 + k * 0.24,
                    0.49 + 0.19 * k,
                    0.69 + 0.23 * k,
                    0.19,
                    red,
                    a,
                )
finish("Round pavilion paving and eaves")

cams = json.load(open(root / "review.json"))
cams.update(
    {
        "entry": [8.3, 486, -3.58, 0, -13.1, 881, 800, 657],
        "sign": [0, 494, -3.45, 0, -15.4, 1280, 800, 585],
    }
)
cams["gate"] = [-1, 479, -3.53, 1, -9.3, 780, 1200, 770]
cams["entry"] = [-2.6, 491.8, -3.71, 23.5, -13.2, 822, 800, 657]
cams["green"] = [149.9, 718.1, -2.78, 23, -14.4, 699, 624, 832]
cams["round"] = [-154, 761, -3.53, 16, -14, 620, 466, 828]
cams["tower"] = [127, 853, -3.4, 60, -8.7, 1090, 592, 900]
cams["court"] = [-180, 705, -3.8, -1.6, -13.6, 784, 800, 514]
cams["hall"] = [0, 681, -3.78, 0, -7.4, 930, 800, 600]
cams["island"] = [28, 915, -3.9, 25, -5.8, 893, 912, 600]
cams["bridge"] = [47, 701, -4.2, -9, -1.4, 1030, 800, 610]
cams["road"] = [-2, 404, 58, 1, 39, 840, 1200, 675]
for key, c in cams.items():
    x, y, z, yaw, pitch, f, w, h = c
    o = obj(key, b.data.cameras.new(key))
    o.location = x, y, z
    o.rotation_euler = (radians(90 - pitch), 0, -radians(yaw))
    o.data.lens = 36 * f / max(w, h)
    o.data.clip_end = 14000
    o.data.clip_start = 0.075
    o["aspect"] = w / h
if "save" in sys.argv:
    assert not b.data.libraries
    b.ops.wm.save_as_mainfile(
        filepath=str(Path("park-candidate.blend").resolve()), compress=True
    )
