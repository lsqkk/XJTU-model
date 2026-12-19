"""Run on a copy of the December main file, after survey-parts.py. Pass -- --save-survey to write only the candidate."""

import bpy as b, random, math, json
from math import sin, cos, pi, tau
from mathutils import Vector as V
from pathlib import Path

s = b.context.scene
if (
    "Survey · 四处复测" in b.data.collections
    or "December · 东门实拍复校" not in b.data.collections
):
    raise RuntimeError("Use a copy of the December main file before the survey")
random.seed(227)
old = b.data.collections["December · 地面复核"]
root = b.data.collections.new("Survey · 四处复测")
s.collection.children.link(root)
M = {m.name[5:]: m for m in b.data.materials if m.name.startswith("X5 · ")}
M.update({m.name[6:]: m for m in b.data.materials if m.name.startswith("Dec · ")})


def paint(name, color, rough=0.45, lit=0):
    m = b.data.materials.new("Dec · " + name)
    m.use_nodes = True
    bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = rough
    if lit:
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = lit
    M[name] = m


W = "旧瓷面"
I = "暖白"
D = "炭灰"
G = "暗窗"
S = "钝铝"
P = "花岗岩2"
B = "烤漆框"
T = "旧红木门"
A = "灰绿水刷石"
verts = []
faces = []
ids = []
slots = []


def frame(x=0, y=0, z=0, a=0):
    global O, U, L
    O = V((x, y, z))
    U = V((cos(a), sin(a), 0))
    L = V((-sin(a), cos(a), 0))


frame()
Z = V((0, 0, 1))


def pos(x, y, z):
    return O + float(x) * U + float(y) * L + float(z) * Z


def mesh(v, f, m):
    n = len(verts)
    verts.extend(v)
    if m not in slots:
        slots.append(m)
    ids.extend([slots.index(m)] * len(f))
    faces.extend(tuple(n + i for i in p) for p in f)


def box(x, y, z, w, d, h, m, a=0):
    # bottom reference
    c = pos(x, y, z)
    u = (cos(a) * U + sin(a) * L) * (w / 2)
    l = (cos(a) * L - sin(a) * U) * (d / 2)
    mesh(
        [
            c + i * u + j * l + k * Z
            for k in (0, h)
            for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ],
        [
            (3, 2, 1, 0),
            (4, 5, 6, 7),
            (0, 1, 5, 4),
            (1, 2, 6, 5),
            (2, 3, 7, 6),
            (3, 0, 4, 7),
        ],
        m,
    )


def rod(a, b1, r, m, n=10, r2=None):
    p = pos(*a)
    q = pos(*b1)
    v = (q - p).normalized()
    u = v.orthogonal().normalized()
    l = v.cross(u)
    mesh(
        [
            c + (u * cos(i * tau / n) + l * sin(i * tau / n)) * t
            for c, t in ((p, r), (q, r if r2 is None else r2))
            for i in range(n)
        ],
        [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
        + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)],
        m,
    )


def flush(name, bev=0.008):
    o = b.data.objects.new("Survey · " + name, b.data.meshes.new(name))
    root.objects.link(o)
    o.data.from_pydata(verts, [], faces)
    for k in slots:
        o.data.materials.append(M[k])
    o.data.polygons.foreach_set("material_index", ids)
    o.data.update()
    if bev:
        mod = o.modifiers.new("倒角", "BEVEL")
        mod.width = bev
        mod.segments = 2
        mod.use_clamp_overlap = False
        mod.limit_method = "ANGLE"
    for arr in (verts, faces, ids, slots):
        arr.clear()
    return o


def light(x, y, z, size, power):
    d = b.data.lights.new("漫射", "AREA")
    d.energy = power
    d.size = size
    o = b.data.objects.new("Dec · 漫射", d)
    root.objects.link(o)
    o.location = pos(x, y, z)


def retire(key):
    o = next(o for o in s.objects if key in o.name and not o.hide_render)
    o.hide_render = o.hide_viewport = True


def panes(x, y, z, w, h, n, mat=G, bar=B):
    for i in range(n):
        a = x + (i + 0.5 - n / 2) * w / n
        box(a, y, z, w / n, 0.08, h, mat)
        box(a - w / n / 2, y - 0.065, z, 0.065, 0.105, h, bar)
    for dz in (0, h * 0.77, h):
        box(x, y - 0.07, z + dz, w, 0.09, 0.066, bar)
    box(x + w / 2, y - 0.065, z, 0.065, 0.105, h, bar)


def steps(x, y, z, w, n):
    for i in range(n):
        box(x, y + i * 0.33, z, w, 0.335, 0.15 * (i + 1), P)


def mineral(key, rgb, rough=0.74, scale=85, amount=0.0009):
    paint(key, rgb, rough)
    tree = M[key].node_tree
    bs = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Specular IOR Level"].default_value = 0.23
    c = tree.nodes.new("ShaderNodeTexCoord")
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 3.4
    tree.links.new(c.outputs["Object"], noise.inputs[0])
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = amount
    bump.inputs["Strength"].default_value = 0.27
    tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    tree.links.new(bump.outputs[0], bs.inputs["Normal"])


import bmesh, sys


def cut(o, pred):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    # Delete individual structural members by connected component centroid.
    seen = set()
    dead = []
    for v in bm.verts:
        if v in seen:
            continue
        st = [v]
        seen.add(v)
        vs = []
        while st:
            u = st.pop()
            vs.append(u)
            for e in u.link_edges:
                w = e.other_vert(u)
                if w not in seen:
                    seen.add(w)
                    st.append(w)
        c = o.matrix_world @ (sum((u.co for u in vs), V()) / len(vs))
        if pred(*c):
            dead.extend(vs)
    bmesh.ops.delete(bm, geom=dead, context="VERTS")
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def hide(o):
    o.hide_render = o.hide_viewport = True


def newmat(k, rgb, r=0.78, f=50, bump=0.00056):
    mineral(k, rgb, r, f, bump)


def bs(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def panel(x, y, z, w, h, key):
    d = b.data.meshes.new(key)
    d.from_pydata(
        [
            pos(x + i * w, y, z + j * h)
            for i, j in ((-0.5, 0), (0.5, 0), (0.5, 1), (-0.5, 1))
        ],
        [],
        [(0, 1, 2, 3)],
    )
    uv = d.uv_layers.new()
    for l, p in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l.uv = p
    d.materials.append(M[key])
    o = b.data.objects.new("Survey · " + key, d)
    root.objects.link(o)
    return o


def texture(k, path, strength=0):
    paint(k, (0.3, 0.3, 0.3), 0.68)
    m = M[k]
    nt = m.node_tree
    node = nt.nodes.new("ShaderNodeTexImage")
    node.image = b.data.images.load(str(Path(path).resolve()))
    node.image.pack()
    nt.links.new(node.outputs[0], bs(m).inputs[0])
    if strength:
        nt.links.new(node.outputs[0], bs(m).inputs["Emission Color"])
        bs(m).inputs["Emission Strength"].default_value = strength


def aim(x, y, z, tx, ty, tz, sz, power):
    light(x, y, z, sz, power)
    q = root.objects[-1]
    q.rotation_euler = (
        (pos(tx, ty, tz) - q.location).to_track_quat("-Z", "Y").to_euler()
    )


def get(key):
    return next(o for o in s.objects if key in o.name and not o.hide_render)


W = "粉白"
R = "木栏"
N = "铝框"
D = "槽"
F = "石英"
G = "灰蓝"
T = "浅米"
for k, c, r in [
    (W, (0.65, 0.627, 0.565), 0.83),
    (R, (0.106, 0.031, 0.019), 0.55),
    (N, (0.318, 0.324, 0.31), 0.54),
    (D, (0.034, 0.031, 0.033), 0.78),
    (F, (0.51, 0.49, 0.438), 0.69),
    (G, (0.111, 0.177, 0.211), 0.46),
    (T, (0.389, 0.346, 0.295), 0.78),
    ("红缝", (0.18, 0.071, 0.046), 0.71),
    ("暗木", (0.059, 0.011, 0.008), 0.46),
    ("门蓝", (0.021, 0.048, 0.094), 0.72),
]:
    newmat(k, c, r)
paint("灯", (0.78, 0.76, 0.73), 0.45, 2.8)

for part in ["header", "upper", "reader", "event", "notice", "air", "service", "plane"]:
    texture(part, "archive/survey-parts/" + part + ".jpg", 0.08)


# North library: continuous west wall, two-level return and stair guards
o = get("方格藻井")
cut(
    o,
    lambda x, y, z: (
        (abs(x) < 9.06 and 86.85 < y < 97.1 and 0.19 < z < 7.83 and abs(x) > 3.62)
        or (abs(x) < 9.1 and 86.7 < y < 102.4 and 0.16 < z < 0.191)
    ),
)
for i, sl in enumerate(o.material_slots):
    if i in (0, 1, 3, 4, 11, 12):
        sl.material = M[W if i < 2 else F]
    if i == 2:
        sl.material = M["暗木"]
hide(get("侧廊木门"))
for n in ("Dec · passage", "Dec · gallery"):
    hide(b.data.objects[n])
cut(get("门面分格"), lambda x, y, z: y < 91 and z < 6)
for name in ("passage", "gallery", "hall-top", "hall-door", "hall-right"):
    M[name] = b.data.materials["Dec · " + name]
cut(get("数学楼门牌"), lambda x, y, z: 90 < y < 102 and abs(x) < 10)
cut(get("自助闸机"), lambda x, y, z: 96.6 < y < 97.3 and abs(x) > 5.1)
for o in list(s.objects):
    if (
        o.type == "MESH"
        and "师生" in o.name
        and abs(o.location.x) < 9
        and 90 < o.location.y < 102
        and o.location.y < 101.7
    ):
        hide(o)
frame()
box(0, 94.27, 0.156, 18.09, 15.45, 0.012, "红缝")
for i in range(16):
    for j in range(14):
        box((i - 7.5) * 1.13, 87.16 + j * 1.067, 0.168, 1.01, 0.958, 0.026, F)
for i in range(6):
    x = (i - 2.5) * 1.09
    box(x, 97.8, 0.199, 0.43, 0.37, 0.925, N)
    box(x, 97.69, 1.123, 0.306, 0.271, 0.065, D)
    box(x, 97.58, 1.194, 0.112, 0.085, 0.022, "门蓝")
    for y in (97.95, 98.94):
        rod((x, y, 1.16), (x, y, 1.41), 0.021, N)
    box(x, 98.49, 1.406, 0.048, 1.2, 0.038, N)
for sg in (-1, 1):
    for j in range(13):
        box(sg * (3.766 + j * 0.337), 88.66, 2.124, 0.341, 3.41, 0.153 * (j + 1), F)
    box(sg * 8.52, 91.83, 3.76, 1.51, 10.07, 0.35, W)
    box(
        sg * (7.56 if sg < 0 else 6.44),
        93.15,
        3.76,
        3.01 if sg < 0 else 5.21,
        5.57,
        0.35,
        W,
    )
    for i in range(16):
        x = sg * (3.63 + i * 0.284)
        rod((x, 90.38, 2.11 + i * 0.13), (x, 90.38, 3.12 + i * 0.13), 0.022, N)
    for z in (2.36, 2.98, 3.12):
        rod(
            (sg * 3.63, 90.38, z),
            (sg * 7.89, 90.38, z + 1.95),
            0.052 if z > 3 else 0.021,
            R,
        )
    for j in range(22):
        y = 90.4 + j * 0.263
        box(sg * (6.08 if sg < 0 else 3.855), y, 4.106, 0.038, 0.038, 0.95, R)
    for z in (4.35, 4.83, 5.03):
        box(
            sg * (6.08 if sg < 0 else 3.855),
            93.17,
            z,
            0.103 if z > 5 else 0.032,
            5.56,
            0.075 if z > 5 else 0.031,
            R,
        )
    box(sg * (6.08 if sg < 0 else 3.864), 93.17, 3.79, 0.18, 5.56, 0.32, W)
    box(sg * (6.07 if sg < 0 else 3.88), 90.47, 2.125, 0.37, 0.34, 6.26, W)
    box(sg * 8.78, 96.69, 0.19, 0.54, 0.32, 7.62, W)
    # the wall faces into the hall, the balcony is open on the stair side
    frame(sg * 8.71, 93.47, 0.194, -sg * pi / 2)
    box(0, 0.17, 0, 6.31, 0.26, 7.98, W)
    for z in (0, 3.93):
        box(-sg * 1.2, 0.008, z, 2.86, 0.13, 2.91, "暗木")
        for i in (-1, 1):
            box(-sg * 1.2 + i * 0.67, -0.068, z + 0.045, 1.265, 0.045, 2.19, R)
            box(-sg * 1.2 + i * 0.67, -0.096, z + 2.31, 1.26, 0.034, 0.46, T)
            box(-sg * 1.2 + 0.1 * i, -0.119, z + 0.86, 0.024, 0.055, 0.34, N)
    panel(-sg * 1.2, -0.167, 3.965, 2.53, 2.66, "upper")
    panel(-sg * 1.2, -0.208, 2.934, 2.876, 0.446, "header")
    panel(-sg * 1.2, -0.148, 0.035, 2.26, 2.237, "passage")
    panel(sg * 1.557, -0.04, 0.076, 2.35, 3.22, "gallery")
    box(sg * 1.63, -0.24, 3.94, 1.46, 0.49, 1.63, "门蓝")
    for i in range(6):
        for j in range(5):
            box(
                sg * 1.63 + (i - 2.5) * 0.23, -0.5, 4 + j * 0.306, 0.209, 0.033, 0.28, G
            )
    for i in range(2):
        x = -sg * (3.66 + i * 0.86)
        panel(x, -0.612, 0.085, 0.739, 1.738, "reader" if i == 0 else "event")
        box(x, -0.59, 0.02, 0.77, 0.32, 0.048, N)
        box(x, -0.57, 0.068, 0.751, 0.044, 1.79, W)
        box(x, -0.6, 1.67, 0.748, 0.02, 0.136, "门蓝")
    frame()
# station, brochure trays and bulletin panel
for x in (-4.35, 4.35):
    box(x, 98.94, 0.2, 1.73, 0.91, 0.79, T)
    box(x, 99.08, 0.99, 1.82, 0.934, 0.054, R)
    box(x, 99.07, 1.04, 0.076, 0.082, 0.23, D)
    box(x, 99.07, 1.19, 0.462, 0.074, 0.327, D)
    for j in range(9):
        box(x * 0.84, 97.94, 0.26 + 0.094 * j, 0.792, 0.416, 0.027, N)
    for t in (-1, 1):
        box(x * 0.84 + t * 0.399, 97.94, 0.23, 0.029, 0.416, 0.91, N)
flush("北馆 · 半层楼梯和侧廊门墙", 0.003)

for j in range(13):
    y = 94.65 - j * 0.333
    box(0, y + 0.136, 0.339 + j * 0.149, 7.22, 0.048, 0.008, N)
    for sg in (-1, 1):
        box(3.598 * sg, y, 0.208 + j * 0.149, 0.164, 0.33, 0.21, D)
for sg in (-1, 1):
    rod((sg * 3.6, 94.91, 1.138), (sg * 3.6, 90.35, 3.177), 0.062, R)
    for i in range(4):
        rod(
            (sg * 3.6, 94.91, 1.04 - 0.171 * i),
            (sg * 3.6, 90.35, 3.08 - 0.171 * i),
            0.014,
            N,
        )
for o in s.objects:
    if o.type == "LIGHT" and abs(o.location.x) < 10 and 87 < o.location.y < 103:
        o.data.energy *= 0.58
for x in (-5, 0, 5):
    aim(x, 101.42, 5.18, x, 91.5, 2.5, 4, 285)
bs(M[R]).inputs[0].default_value = (0.064, 0.016, 0.011, 1)
flush("北馆 · 防滑条及栏杆收边", 0.002)

# Move access control and monitors to the floor grid at the first step.
for name in ("方格藻井", "门面分格", "自助闸机", "半层楼梯和侧廊门墙"):
    o = get(name)
    inv = o.matrix_world.inverted()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    seen = set()
    for v in bm.verts:
        if v in seen:
            continue
        st = [v]
        seen.add(v)
        part = []
        while st:
            u = st.pop()
            part.append(u)
            for e in u.link_edges:
                w = e.other_vert(u)
                if w not in seen:
                    seen.add(w)
                    st.append(w)
        p = o.matrix_world @ (sum((u.co for u in part), V()) / len(part))
        if abs(p.x) < 3.1 and 97.28 < p.y < 99.85 and 0.204 < p.z < 1.74:
            for u in part:
                u.co = inv @ ((o.matrix_world @ u.co) - V((0, 0.96, 0)))
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
for x in [-3.16, 3.16]:
    for y in [96.78, 98.36]:
        rod((x, y, 0.2), (x, y, 1.25), 0.024, N)
    rod((x, 96.78, 1.25), (x, 98.36, 1.25), 0.027, N)
for i in range(5):
    box(3.84, 90.69 + i * 1.24, 4.111, 0.136, 0.127, 0.924, R)
box(3.85, 93.16, 5.08, 0.129, 5.63, 0.03, "暗木")
flush("北馆 · 闸机护栏及扶手面", 0.003)

# chip guards, newel posts and wall-mounted lights
for sg in (-1, 1):
    for i in range(12):
        y = 90.75 + i * 0.338
        box(sg * 3.58, y, 1.982 - 0.15 * i, 0.154, 0.343, 0.189, W)
    for y, z in ((90.39, 2.121), (94.78, 0.225)):
        box(sg * 3.59, y, z, 0.101, 0.099, 0.944, R)
    for j in range(6):
        y = 97.49 + j * 0.716
        box(sg * 8.54, y, 7.032, 0.345, 0.53, 0.336, D)
        box(sg * 8.354, y, 7.034, 0.035, 0.484, 0.043, N)
for i in range(10):
    box(-3.246, 96.84, 0.264 + i * 0.081, 0.746, 0.561, 0.028, N)
for i in range(6):
    x = (i - 2.5) * 1.09
    box(x, 96.923, 1.216, 0.183, 0.152, 0.029, "门蓝")
    box(x, 97.568, 1.19, 0.103, 0.109, 0.29, N)
for i in range(3):
    rod(
        (-6.1 - i * 0.75, 91.18, 7.696),
        (-6.1 - i * 0.75, 91.18, 7.755),
        0.125,
        "灯",
        16,
    )
flush("北馆 · 射灯与导向架", 0.002)

for j in range(6):
    x = (j - 2.5) * 3.145
    box(x, 101.21, 0.188, 0.383, 0.119, 7.642, W)
    for z in (3.39, 3.53):
        box(x, 101.19, z, 0.444, 0.245, 0.081, F)
flush("北馆 · 窗柱与腰线", 0.003)


# East elevation. Projecting sign bay terminates against a return, behind which the dining wing recedes.
o = get("东侧凹廊与店面")
cut(
    o,
    lambda x, y, z: (
        (x > 216.35 and z > 4.02 and -215 < y < -200)
        or z > 4.0
        and (
            y < -214.46
            or y > -200.79
            or z > 15.12
            or (x > 216 and z < 5 and y > -214.46)
            or x > 216.86
            or (y > -207.65 and x < 212)
            or y > -201.2
            or (x > 216.38 and z < 5.0)
        )
    ),
)
cut(get("康桥苑 · 外墙分缝"), lambda x, y, z: x > 200)
for o in list(s.objects):
    if o.hide_render:
        continue
    if (
        o.name
        in ("X5 · ad", "X5 · strip", "X5 · strip.001", "X5 · shop", "Dec · 法桐.004")
        or "底层外贴砖" in o.name
    ):
        hide(o)
    if (
        o.name.startswith(("X5 · 英文", "X5 · 康桥苑 · "))
        and min((o.matrix_world @ V(p)).x for p in o.bound_box) > 215
        and min((o.matrix_world @ V(p)).x for p in o.bound_box) < 219
    ):
        o.location.x += 0.063
        o.location.y += 0.314
        o.location.z -= 0.128
        o.material_slots[0].material = M[W]

frame(216.4, -207.7, 3.923, pi / 2)
newmat("铝板", (0.349, 0.33, 0.301), 0.62, 81)
newmat("勒脚", (0.201, 0.185, 0.157), 0.81, 77, 0.003)
newmat("框银", (0.129, 0.135, 0.137), 0.55)
C = "铝板"
B = "框银"


def plate(x, y, z, w, h, n, k, mat=C):
    box(x, y + 0.033, z, w, 0.057, h, B)
    for i in range(n):
        for j in range(k):
            box(
                x + (i + 0.5 - n / 2) * w / n,
                y - 0.015,
                z + j * h / k,
                w / n - 0.016,
                0.043,
                h / k - 0.012,
                mat,
            )


box(-12.53, 2.95, 0, 10.94, 7.66, 16.88, T)
plate(-12.53, -0.883, 0.01, 10.94, 16.86, 7, 13)
box(-12.53, -0.87, 16.87, 11.07, 0.32, 0.116, N)
for i in range(6):
    z = 2.72 + i * 2.61
    box(-13.32, -0.959, z, 9.48, 0.115, 0.086, N)
    box(-17.984, -0.08, z, 0.082, 1.66, 0.078, B)
for i in range(9):
    box(-7.096, -0.25 + i * 0.86, 0.008, 0.21, 0.85, 11.72, C)
for i in range(10):
    box(-12.54 + i * 0.002, -0.96, 0.034 + 0.134 * i, 10.94, 0.16, 0.13, "勒脚")
for side, x, width, d in [(-1, -30.0, 24.0, 3.33), (1, 24.55, 35.04, -0.42)]:
    box(x, 5.56, 0, width, 4.28, 16.61, T)
    for j in range(3):
        z = j * 5.12
        plate(x, d, z, width, 2.23, round(width / 1.82), 2)
        panes(x, d + 0.349, z + 2.21, width, 2.92, round(width / 1.06), G, B)
        box(x, d + 0.2, z + 2.21, width, 0.68, 0.093, N)
        for k in range(5):
            box(x, d + 0.012, z + 4.53 + k * 0.139, width, 0.17, 0.057, B)
    plate(x, d, 15.36, width, 1.59, round(width / 1.82), 2)
    box(x, d, 16.95, width, 0.26, 0.13, N)
    box(x, d, -0.08, width, 0.18, 1.24, "勒脚")
for j in range(13):
    box(-18.054, 1.37, j * 1.298, 0.147, 4.52, 1.286, C)
# recess grid, canopy and northern pier
box(0.02, 3.46, 11.46, 14.32, 7.85, 1.98, T)
plate(0, -0.515, 11.46, 14.26, 1.98, 10, 2)
box(0, 6.13, 13.42, 14.14, 3.01, 3.58, T)
for i in range(16):
    for j in range(9):
        x = -6.67 + i * 0.89
        y = -0.084 + j * 0.876
        box(x, y, 11.394, 0.879, 0.867, 0.066, F)
        if i % 3 == 1 and j % 3 == 1:
            rod((x, y, 11.372), (x, y, 11.395), 0.117, N, 16)
for i in range(14):
    box(7.36, -0.49, 0.005 + i * 1.21, 1.76, 1.49, 1.2, C if i else "勒脚")
box(7.38, 3.21, 15.35, 1.53, 7.13, 1.57, T)
for j in range(14):
    box(7.35, -1.244, 0.01 + j * 1.21, 1.753, 0.046, 1.199, C)
panes(2.94, 7.027, 0.936, 7.95, 10.43, 7, G, B)
for i in range(32):
    box(1.03, 6.721, 3.84 + i * 0.229, 4.16, 0.255, 0.066, B)
for i in range(4):
    box(-0.97 + i * 1.35, 6.56, 3.82, 0.056, 0.126, 7.49, N)
plate(4.96, 6.63, 4.64, 3.58, 3.46, 3, 3)
panes(1.07, 6.53, 0.94, 2.78, 2.78, 2, "暗木", D)
for x in (0.46, 1.68):
    box(x, 6.39, 2.37, 0.43, 0.059, 0.68, G)
box(1.07, 6.32, 3.74, 3.34, 0.51, 0.124, N)
for i in range(4):
    box(3.595, -2.66 + i * 0.477, 0.02, 6.03, 0.482, 0.225 * (i + 1), F)
box(-4.66, -1.52, 0.02, 5.08, 3.22, 0.91, F)
for i in range(20):
    box(-6.8 + i * 0.73, -3.126, 0.031, 0.723, 0.06, 0.017, N)
flush("康桥 · 东入口折角、凹廊、格栅", 0.004)
frame()

frame(216.4, -207.7, 3.923, pi / 2)
for j in range(5):
    box(6.96, 3.5, j * 2.2 + 0.935, 0.05, 7.69, 2.17, G)
box(0, 5.88, 16.86, 14.15, 3.36, 0.31, T)
# The floor slab covers the old roof eave above the portal. Short return on the southern jamb.
for j in range(3):
    box(-18.01, 1.51, j * 5.11 + 2.21, 0.08, 3.52, 2.95, G)
    for i in range(4):
        box(-18.459, 1.51, j * 5.11 + 4.64 + i * 0.12, 0.18, 3.54, 0.054, B)
box(-17.976, -0.962, 0.02, 0.13, 0.112, 16.8, T)
box(-11.84, -1.118, 0.024, 12.43, 0.57, 0.48, "勒脚")
flush("康桥 · 退台压顶和转角分板", 0.004)
frame()

roof = get("0848 · 回字形")
cut(roof, lambda x, y, z: 212.5 < x < 212.75 and z < 21 and y < -207)
box(212.56, -183.17, 20.806, 7.25, 35.3, 0.225, T)
box(210.58, -207.7, 20.806, 3.39, 13.77, 0.225, T)
box(212.56, -220.23, 20.806, 7.25, 11.21, 0.225, T)
box(210.55, -237.75, 20.806, 3.3, 23.84, 0.225, T)
for j in range(6):
    box(212.88, -217.2, 17.43 + j * 0.566, 5.29, 0.11, 0.555, T)
    box(212.85, -200.23, 17.43 + j * 0.566, 5.31, 0.11, 0.555, T)
frame(216.4, -207.7, 3.923, pi / 2)
box(-5.09, -1.79, -0.21, 5.66, 3.47, 1.12, "勒脚")
for t in range(4):
    box(2.04, -3.41 + t * 0.64, -0.08, 8.56, 0.632, 0.313 + 0.232 * t, F)
    box(2.04, -3.724 + t * 0.64, 0.204 + 0.232 * t, 8.56, 0.031, 0.022, N)
box(1.96, -0.557, -0.02, 8.78, 1.37, 0.943, F)
box(-5, -8.62, -0.14, 31.86, 10, 0.141, T)
for i in range(14):
    for j in range(10):
        box(-17.75 + i * 0.777, -4.07 - j * 0.876, 0.002, 0.766, 0.862, 0.026, F)
flush("康桥 · 折角收边及四级石阶", 0.004)
frame()

frame(216.4, -207.7, 3.923, pi / 2)
for j in range(3):
    z = 1.11 + j * 3.49
    box(6.589, 3.07, z, 0.1, 6.1, 2.08, "门蓝")
    for i in range(6):
        box(6.471, 0.49 + i * 1.01, z, 0.089, 0.051, 2.12, B)
    for i in range(9):
        box(6.464, 3.07, z + i * 0.221, 0.148, 6.15, 0.053, N)
plate(4.78, 6.36, 4.41, 3.94, 3.53, 3, 3)
# Offset canopy parapet, hide exposed cooling equipment behind the inner edge
plate(0.06, 4.01, 13.28, 14.13, 4.05, 9, 4)
box(0.06, 4.016, 17.32, 14.17, 0.233, 0.12, N)
box(7.36, -0.44, 16.92, 1.75, 1.55, 0.426, T)
for j in range(4):
    box(2.13, -3.745 + j * 0.64, 0.16 + j * 0.232, 8.55, 0.018, 0.064, B)
flush("康桥 · 侧向横栅及雨棚翻边", 0.003)
frame()


# Vertical pilasters separate curved ribbon windows and the flat east service return.
hide(get("北楼弧窗"))
for o in s.objects:
    if o.name in ("Dec · 法桐.003", "X5 · 东南门内行道树.001"):
        hide(o)
for k, c in [
    ("杏黄", (0.565, 0.302, 0.111)),
    ("阴面", (0.483, 0.219, 0.069)),
    ("砂金", (0.722, 0.46, 0.215)),
    ("帽灰", (0.306, 0.29, 0.254)),
    ("机白", (0.474, 0.456, 0.409)),
    ("篷布", (0.026, 0.079, 0.225)),
]:
    newmat(k, c)
for i, c in enumerate(
    [
        (0.115, 0.166, 0.21),
        (0.17, 0.246, 0.316),
        (0.138, 0.224, 0.338),
        (0.088, 0.114, 0.132),
    ]
):
    newmat("蓝窗" + str(i), c, 0.36, 11, 0.00012)
    bs(M["蓝窗" + str(i)]).inputs["Specular IOR Level"].default_value = 0.146


def arc(a, b1, r, z, h, d, k):
    def v(t, r1, z1):
        return pos(r1 * sin(t), -r1 * cos(t), z1)

    mesh(
        [
            v(t1, r1, z1)
            for z1 in (z, z + h)
            for t1, r1 in ((a, r), (b1, r), (b1, r - d), (a, r - d))
        ],
        [
            (3, 2, 1, 0),
            (4, 5, 6, 7),
            (0, 1, 5, 4),
            (1, 2, 6, 5),
            (2, 3, 7, 6),
            (3, 0, 4, 7),
        ],
        k,
    )


frame(359, -131, 3.89)
random.seed(355)
box(0, 0, -0.32, 19.7, 19.7, 45.21, "杏黄")
for i in range(84):
    a = i * tau / 84
    b1 = a + tau / 84
    for j in range(13):
        z = j * 3.48
        arc(a, b1, 14.74, z, 1.71, 0.57, "杏黄" if j > 3 else "阴面")
        arc(a, b1, 14.77, z + 1.67, 0.245, 0.51, "帽灰")
        arc(
            a,
            b1,
            14.55,
            z + 1.915,
            1.565,
            0.21,
            "蓝窗"
            + str(random.choice([0, 1, 2, 1, 2, 1, 2] if j > 3 else [0, 3, 3, 1])),
        )
        arc(a, a + 0.0037, 14.64, z + 1.91, 1.57, 0.134, N)
        if j < 2:
            for m in range(7):
                arc(
                    a + m * 0.0106,
                    a + m * 0.0106 + 0.001,
                    14.74,
                    z + 1.91,
                    1.57,
                    0.055,
                    B,
                )
    for z, r, h, m in [
        (45.24, 14.82, 0.37, "杏黄"),
        (45.61, 14.94, 0.14, B),
        (45.75, 14.24, 0.68, D),
        (46.43, 14.54, 0.15, N),
    ]:
        arc(a, b1, r, z, h, 0.72, m)
    arc(a, b1, 14.25, 46.41, 0.14, 14.24, "帽灰")
flush("弧楼 · 连续弧形腰线与分片窗", 0)
for a in (pi / 4, -pi / 4, 3 * pi / 4, -3 * pi / 4):
    frame(359 + 14 * sin(a), -131 - 14 * cos(a), 3.89, a)
    box(0, 0, 0, 4.01, 4.02, 48.61, "杏黄")
    for j in range(13):
        box(0, -2.02, j * 3.48 + 1.67, 4.06, 0.11, 0.245, "帽灰")
        box(0.73, -2.081, j * 3.48 + 1.938, 0.758, 0.09, 1.48, G)
        for t in (-0.365, 0.365):
            box(0.73 + t, -2.166, j * 3.48 + 1.93, 0.038, 0.074, 1.49, N)
    for i in range(40):

        def ring(u):
            return (1.02 * cos(u), -2.03, 47.02 + 1.02 * sin(u))

        rod(ring(i * tau / 40), ring((i + 1) * tau / 40), 0.066, "阴面", 6)
# Service wing
frame(359, -131, 3.89)
box(10.5, 1.96, 0, 9.26, 19.65, 16.69, "阴面")
for j in range(5):
    z = 0.012 + 3.48 * j
    box(15.14, 1.93, z + 1.67, 0.075, 19.72, 0.272, "帽灰")
    for i in range(5):
        y = -6.29 + 3.85 * i
        box(15.2, y, z + 1.955, 0.085, 1.66, 1.39, "蓝窗" + str((j + i) % 4))
        for t in (-0.82, 0, 0.82):
            box(15.25, y + t, z + 1.955, 0.052, 0.043, 1.39, N)
for x in [3.1, 3.54, 4.11, 4.64]:
    y = -math.sqrt(14.74**2 - x * x) - 0.25
    rod((x, y, 0.18), (x, y, 19.34), 0.196, B if x < 4 else D, 18)
    for j in range(12):
        rod((x, y, 0.43 + j * 1.45), (x, y, 0.5 + j * 1.45), 0.22, N, 12)
for j in range(10):
    box(12.4, -9.07, 0.14 + 1.69 * j, 1.03, 1.13, 1.67, "帽灰")
    box(12.4, -9.07, 0.14 + 1.69 * j, 1.12, 1.22, 0.088, D)
for x in range(-8, 10):
    y = -math.sqrt(14.74**2 - x * x) - 0.362
    if 3 <= x <= 5 or x in (-7, -2, 1):
        continue
    box(x, y, 3.88, 0.936, 0.47, 0.79, "机白")
    panel(x, y - 0.244, 3.94, 0.85, 0.626, "air")
    rod((x + 0.401, y, 4.02), (x + 0.437, y, 3.53), 0.023, B)
flush("弧楼 · 角塔、通风井与空调", 0.005)
frame(372.77, -145.67, 4.068, 0.74)
for x in (-1.63, 1.63):
    for y in (-1.3, 1.3):
        rod((x, y, 0), (x, y, 2.39), 0.029, N)
mesh(
    [
        pos(-1.77, -1.44, 2.38),
        pos(1.77, -1.44, 2.38),
        pos(1.77, 1.44, 2.38),
        pos(-1.77, 1.44, 2.38),
        pos(0, 0, 3.28),
    ],
    [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)],
    "篷布",
)
box(0, -1.44, 2.19, 3.53, 0.028, 0.215, "篷布")
panel(0.02, -1.464, 2.194, 2.37, 0.23, "service")
box(-1.1, -1.41, 0.03, 0.599, 0.051, 1.844, "篷布")
panel(-1.1, -1.439, 0.043, 0.562, 1.796, "notice")
box(0.32, -1.13, 0.021, 1.91, 0.55, 0.87, "篷布")
flush("弧楼 · 岗棚", 0.003)
frame()

# Align the service frontage with the inside of the gate
from mathutils import Matrix

pivot = V((359, -131, 0))
for o in root.objects:
    if any(
        u in o.name
        for u in ("弧楼", "Survey · service", "Survey · notice", "Survey · air")
    ):
        o.matrix_world = (
            Matrix.Translation(pivot)
            @ Matrix.Rotation(-pi / 2, 4, "Z")
            @ Matrix.Translation(-pivot)
            @ o.matrix_world
        )


# Neighbour: south elevation of west hall 11. Return faces the lane, windows have recessed frames.
cut(
    get("周边屋面 / 天沟与风机"),
    lambda x, y, z: -226.7 < x < -167.8 and -184.25 < y < -166.91 and z > 21,
)
wall = get("校园建筑 / 西11舍")
cut(
    wall,
    lambda x, y, z: y < -183.33 and z > 4.55 and x > -207 and abs(y + 183.67) < 0.4,
)
newmat("宿舍灰", (0.337, 0.306, 0.27), 0.88, 37, 0.002)
newmat("瓦红", (0.544, 0.184, 0.07), 0.89, 53, 0.002)
for i in range(3):
    newmat(
        "纱帘" + str(i),
        [(0.221, 0.303, 0.236), (0.249, 0.237, 0.187), (0.072, 0.099, 0.095)][i],
    )
frame(-168.17, -183.92, 3.81)
box(-28.86, 0.09, -0.09, 57.8, 0.37, 17.92, "宿舍灰")
for j in range(5):
    z = 0.976 + 3.41 * j
    box(-28.86, -0.142, z - 0.653, 57.8, 0.164, 0.125, "帽灰")
    for i in range(17):
        x = -1.64 - i * 3.396
        box(x, -0.142, z, 1.806, 0.089, 1.947, D)
        for t in (-1, 1):
            box(
                x + t * 0.414,
                -0.209,
                z + 0.086,
                0.794,
                0.032,
                1.756,
                random.choice([G, "纱帘0", "纱帘1", "纱帘2"]),
            )
            box(x + t * 0.853, -0.27, z, 0.058, 0.167, 1.943, W)
            for k in range(5):
                box(
                    x + t * 0.411 + k * 0.043,
                    -0.238,
                    z + 0.106,
                    0.026,
                    0.017,
                    1.396,
                    "纱帘1",
                )
        box(x, -0.255, z + 0.05, 0.046, 0.104, 1.818, W)
        for h in (0, 1.561, 1.91):
            box(x, -0.26, z + h, 1.758, 0.116, 0.054, W)
        box(x, -0.283, z - 0.094, 1.968, 0.454, 0.116, F)
        if (j + i) % 4 != 0:
            box(x - 1.29, -0.336, z - 0.318, 0.744, 0.428, 0.54, "机白")
            panel(x - 1.29, -0.557, z - 0.286, 0.71, 0.494, "air")
            rod((x - 1.29, -0.524, z - 0.364), (x - 1.29, -0.524, z - 0.422), 0.035, B)
for i in range(1, 17, 3):
    rod((-i * 3.396, -0.201, 0.03), (-i * 3.396, -0.201, 17.65), 0.075, N)
box(-28.86, -0.246, 17.67, 58.42, 0.923, 0.246, F)
for t in [-1, 1]:
    mesh(
        [
            pos(x, y, z)
            for x, y, z in [
                (-58.3, 7.99 + 8.63 * t, 17.91),
                (0.52, 7.99 + 8.63 * t, 17.91),
                (0.52, 7.99, 22.78),
                (-58.3, 7.99, 22.78),
            ]
        ],
        [(0, 1, 2, 3)],
        "瓦红",
    )
for i in range(258):
    x = 0.41 - i * 0.227
    rod((x, -0.62, 17.91), (x, 7.99, 22.78), 0.035, "瓦红", 5)
flush("西十一舍 · 南窗纱帘、滴水檐和机架", 0.004)
# Shorten the original parapet behind the tiled roof.
for v in wall.data.vertices:
    p = wall.matrix_world @ v.co
    if p.z > 21.22:
        p.z = 21.22 + (p.z - 21.22) * 0.065
        v.co = wall.matrix_world.inverted() @ p
# Remove isolated balcony pieces from the prior east-end overlay.
cut(get("东侧扶梯封底及邻楼"), lambda x, y, z: y > -186)
frame()
# Mottled bark from the plane tree at the east entrance to Kangqiao.
m = M["梧桐皮"]
nt = m.node_tree
coord = nt.nodes.new("ShaderNodeTexCoord")
scale = nt.nodes.new("ShaderNodeVectorMath")
scale.operation = "MULTIPLY"
scale.inputs[1].default_value = (1.3, 1.3, 0.36)
nt.links.new(coord.outputs["Object"], scale.inputs[0])
im = nt.nodes.new("ShaderNodeTexImage")
im.image = next(n for n in M["plane"].node_tree.nodes if n.type == "TEX_IMAGE").image
im.projection = "BOX"
im.projection_blend = 0.4
nt.links.new(scale.outputs[0], im.inputs[0])
mix = nt.nodes.new("ShaderNodeMixRGB")
mix.inputs[0].default_value = 0.79
nt.links.new(bs(m).inputs[0].links[0].from_socket, mix.inputs[1])
nt.links.new(im.outputs[0], mix.inputs[2])
nt.links.new(mix.outputs[0], bs(m).inputs[0])
bump = nt.nodes.new("ShaderNodeBump")
bump.inputs["Strength"].default_value = 0.61
bump.inputs["Distance"].default_value = 0.022
nt.links.new(im.outputs[0], bump.inputs["Height"])
nt.links.new(bs(m).inputs["Normal"].links[0].from_socket, bump.inputs["Normal"])
nt.links.new(bump.outputs[0], bs(m).inputs["Normal"])
for o in list(s.objects):
    if "分枝与透光掌状叶" in o.name:
        for p in o.data.polygons:
            if o.data.materials[p.material_index] == m and len(p.vertices) == 4:
                p.use_smooth = True
for n in ("通透玻璃", "浅灰绿幕窗", "绿玻"):
    mat = M[n]
    p = bs(mat)
    p.inputs["Roughness"].default_value = 0.235
    p.inputs["Specular IOR Level"].default_value = 0.263
    if n == "浅灰绿幕窗":
        p.inputs[0].default_value = (0.075, 0.121, 0.132, 1)
        p.inputs["Metallic"].default_value = 0.31
    if n == "通透玻璃":
        p.inputs["Metallic"].default_value = 0.31
        p.inputs["Roughness"].default_value = 0.107
        shader = next(n for n in mat.node_tree.nodes if n.type == "MIX_SHADER")
        shader.inputs[0].default_value = 0.54
# correct albedo and roughness on textile/surface scans
for k in (
    "walking-pedestrian-woman",
    "young-man-in-white-t-shirt",
    "walking-pedestrian-man",
    "student-with-backpack",
    "chinese-woman-in-casual-clothes",
    "chinese-man-in-casual-clothes",
    "woman-in-jeans",
    "man-in-varsity-jacket",
    "realistic-young-woman-in-hoodie",
    "young-woman-in-white-t-shirt",
):
    m = b.data.materials.get(k)
    if not m:
        continue
    p = bs(m)
    nt = m.node_tree
    for name, f in [
        ("Metallic", 0),
        ("Roughness", 0.804),
        ("Specular IOR Level", 0.162),
        ("Emission Strength", 0),
    ]:
        slot = p.inputs[name]
        for l in list(slot.links):
            nt.links.remove(l)
        slot.default_value = f
    if p.inputs[0].links:
        tex = p.inputs[0].links[0].from_socket
        if tex.node.type == "TEX_IMAGE":
            for n in nt.nodes:
                if n.type != "TEX_IMAGE":
                    continue
                kind = (
                    "albedo"
                    if n == tex.node
                    else "normal"
                    if any(l.to_node.type == "NORMAL_MAP" for l in n.outputs[0].links)
                    else ""
                )
                if kind:
                    n.image = b.data.images.load(
                        str(
                            Path(
                                "archive/survey-parts", k + "-" + kind + ".jpg"
                            ).resolve()
                        )
                    )
                    n.image.colorspace_settings.name = (
                        "sRGB" if kind == "albedo" else "Non-Color"
                    )
                    n.image.pack()
        shade = nt.nodes.new("ShaderNodeGamma")
        shade.inputs[1].default_value = 1.61
        nt.links.new(tex, shade.inputs[0])
        nt.links.new(shade.outputs[0], p.inputs[0])
for o in s.objects:
    if o.type == "LIGHT" and o.data.type == "SUN":
        print("SUN", o.name, o.data.energy, o.data.angle)
        o.data.angle = 0.124
        o.data.energy *= 0.74
    if o.type == "LIGHT" and -178 < o.location.x < -160 and -231 < o.location.y < -208:
        o.data.energy *= 0.59
# Trunk and twig silhouettes at the northeast service lane and east dining entrance
rng = random.Random(186)


def twig(p, q, r, r2):
    mid = (p + q) * 0.5 + V(
        (rng.uniform(-0.17, 0.17), rng.uniform(-0.16, 0.16), 0.067)
    ) * (1 if r > 0.03 else 0.24)
    d = q - p
    direction = d.normalized()
    a = direction.orthogonal().normalized()
    b1 = direction.cross(a)
    rings = 7 if r > 0.03 else 3
    count = 14 if r > 0.03 else 6
    points = []
    polys = []
    for i in range(rings):
        t = i / (rings - 1)
        c = p.lerp(q, t) + 4 * t * (1 - t) * (mid - (p + q) * 0.5)
        for k in range(count):
            ang = k * tau / count
            radius = (r * (1 - t) + r2 * t) * (1 + 0.067 * sin(5 * ang + 3 * t))
            points.append(pos(*(c + (a * cos(ang) + b1 * sin(ang)) * radius)))
            if i:
                j = i * count + k
                l = i * count + (k + 1) % count
                polys.append((j - count, l - count, l, j))
    mesh(points, polys, "梧桐皮")


for o in list(s.objects):
    if (
        o.name.startswith("乔木.")
        and o.name.split(".")[1].isdigit()
        and int(o.name.split(".")[1])
        in (*range(2114, 2120), *range(2150, 2156), 7883, 5349, 10494)
    ):
        hide(o)
    if "师生" in o.name and 220 < o.location.x < 226 and -215 < o.location.y < -202:
        o.location.y += 7.28
for x, y, z, dx, dy, h in [
    (338, -141, 3.86, 0.29, 0.18, 16),
    (351.2, -148.38, 3.85, -0.22, 0.4, 19),
    (344.8, -150.4, 3.85, 0.2, -0.25, 17),
    (225.16, -208.43, 3.97, 0.05, -0.18, 14),
    (226.2, -191.42, 3.96, -0.18, 0.2, 18),
    (223, -184, 3.97, 0.23, 0.04, 14),
    (225, -174, 3.96, 0.06, -0.17, 13),
]:
    frame(x, y, z)
    p = V((0, 0, 0))
    fork = V((dx, dy, 3.16))
    twig(p, fork, 0.324, 0.249)

    def limb(a, d, r, n):
        b1 = a + d
        twig(a, b1, r, 0.67 * r)
        if n > 0:
            for i in range(3):
                a1 = a.lerp(b1, rng.uniform(0.55, 1) if i else 1)
                ang = rng.random() * tau
                v = (
                    d.normalized() * 0.79
                    + V((cos(ang), sin(ang), rng.uniform(-0.45, 0.46))) * 0.84
                ).normalized()
                limb(a1, v * d.length * rng.uniform(0.58, 0.79), r * 0.54, n - 1)
        else:
            for i in range(16 if x > 300 else 24):
                c = b1 + V((rng.gauss(0, 0.28), rng.gauss(0, 0.28), rng.gauss(0, 0.23)))
                a2 = rng.random() * tau
                size = rng.uniform(0.044, 0.106) * (1 if x < 300 else 0.79)
                u = V((cos(a2), sin(a2), rng.uniform(-0.68, 0.68))) * size
                v = V((-sin(a2), cos(a2), rng.uniform(-0.6, 0.6))) * size
                mesh(
                    [
                        pos(*(c + u * dx + v * dy))
                        for dx, dy in (
                            (-0.81, 0),
                            (-0.43, 0.36),
                            (0, 0.89),
                            (0.45, 0.43),
                            (0.83, -0.11),
                            (0, -0.76),
                        )
                    ],
                    [(0, 1, 2, 3, 4, 5)],
                    "梧桐叶" + str(rng.randrange(5)),
                )

    for j in range(5):
        a = j * tau / 5 + x
        limb(
            fork,
            V((cos(a) * 2.68, sin(a) * 2.72, (h - 3) * rng.uniform(0.29, 0.52))),
            0.139,
            4,
        )
    flush("路侧法桐 · 分枝与透光树冠", 0)
frame()

# Furniture and glazing at the dining hall.
frame(-177.6, -218, 3.95, pi / 2)
for i in range(10):
    x = -3.96 + i * 1.015
    for z in (1.339, 3.065, 3.965):
        box(x, -2.391, z, 0.916, 0.033, 0.021, B)
    for t in (-1, 1):
        box(x + 0.45 * t, -2.391, 1.34, 0.026, 0.042, 1.73, B)
    if i % 2:
        rod((x + 0.362, -2.487, 1.39), (x + 0.362, -2.487, 2.038), 0.022, N)
for i in range(3):
    x = 13.861 + i * 1.041
    box(x, -5.302, 7.214, 0.986, 0.031, 0.048, D)
box(11.87, -10.93, 0.057, 0.898, 0.291, 0.069, N)
box(11.87, -10.9, 0.126, 0.881, 0.05, 1.712, "纱帘0")
for j in range(3):
    box(11.87, -10.94, 0.46 + j * 0.358, 0.72, 0.024, 0.139, W)
flush("梧桐苑 · 门扇压条、橱窗和立架", 0.002)
frame()
# Irregular street shadows are cast by leaves, not painted on the wall.
for o in list(s.objects):
    if (
        o.name.startswith("Dec · ")
        and o.type == "MESH"
        and o.active_material
        and o.active_material.name
        in (
            "walking-pedestrian-woman",
            "young-man-in-white-t-shirt",
            "walking-pedestrian-man",
            "student-with-backpack",
            "chinese-woman-in-casual-clothes",
            "chinese-man-in-casual-clothes",
            "woman-in-jeans",
            "man-in-varsity-jacket",
            "realistic-young-woman-in-hoodie",
            "young-woman-in-white-t-shirt",
        )
        and -177 < o.location.x < -160
        and -227 < o.location.y < -198
    ):
        if o.location.z < 4.12:
            o.rotation_euler.z += rng.uniform(-0.58, 0.46)
            if o.location.y < -218:
                o.location.y -= 1.4
        m = o.active_material
        if rng.random() < 0.54:
            clone = m.copy()
            clone.name = "Survey · 衣料 " + o.name
            o.material_slots[0].link = "OBJECT"
            o.material_slots[0].material = clone
            p = bs(clone)
            nt = clone.node_tree
            c = nt.nodes.new("ShaderNodeHueSaturation")
            c.inputs["Saturation"].default_value = 0.52
            c.inputs["Value"].default_value = rng.uniform(0.59, 0.88)
            nt.links.new(p.inputs[0].links[0].from_socket, c.inputs["Color"])
            nt.links.new(c.outputs[0], p.inputs[0])
# East-facing courtyard returns
frame(345, -145, 3.92)
newmat("慢行路", (0.078, 0.079, 0.075), 0.91, 185, 0.005)
box(0, 0, -0.176, 23, 12.7, 0.212, "慢行路")
for i in range(33):
    box(i * 0.57 - 9.18, -5.06, 0.022, 0.563, 0.236, 0.117, F)
for i in range(14):
    box(i * 0.69 - 4.29, 0.18, 0.036, 0.684, 2.71, 0.111, "勒脚")
for x, y in [(-7, 4), (6.2, -3.38), (-0.2, -5.4)]:
    for k in (-1, 1):
        box(x + 0.71 * k, y, 0.027, 0.123, 1.5, 0.22, F)
        box(x, y + 0.71 * k, 0.027, 1.5, 0.115, 0.22, F)
    box(x, y, 0.039, 1.36, 1.36, 0.094, "茶")
flush("弧楼 · 车道、树池和路缘", 0.004)
frame()
bike = next(o for o in s.objects if o.name.startswith("X5 · X4 · 停车 · blue"))


def place(o, x, y, z, a):
    q = o.copy()
    q.name = "Dec · " + o.name[10:]
    root.objects.link(q)
    q.rotation_euler.z = a
    q.location = (0, 0, 0)
    q.scale *= random.uniform(0.947, 1.042)
    from mathutils import Matrix

    r = q.rotation_euler.to_matrix()
    pts = [
        r @ V((p[0] * q.scale.x, p[1] * q.scale.y, p[2] * q.scale.z))
        for p in q.bound_box
    ]
    c = sum(pts, V()) / 8
    q.location = (x - c.x, y - c.y, z - min(p.z for p in pts))


for i in range(15):
    place(
        bike,
        344.85 + i * 0.696,
        -147.35 + rng.uniform(-0.54, 0.35),
        3.961,
        rng.uniform(-1.7, 1.72),
    )


# Contact occlusion only in seams and sheltered recesses
def deposits(m, d, amount, variation, scale):
    nt = m.node_tree
    p = bs(m)
    original = p.inputs[0]

    def node(t):
        return nt.nodes.new("ShaderNode" + t)

    col = node("MixRGB")
    col.blend_type = "MULTIPLY"
    col.inputs[0].default_value = amount
    if original.links:
        nt.links.new(original.links[0].from_socket, col.inputs[1])
    else:
        col.inputs[1].default_value = original.default_value
    ao = node("AmbientOcclusion")
    ao.inputs["Distance"].default_value = d
    ao.samples = 3
    nt.links.new(ao.outputs[1], col.inputs[2])
    uv = node("TexCoord")
    grain = node("TexNoise")
    grain.inputs["Scale"].default_value = scale
    grain.inputs["Detail"].default_value = 5
    nt.links.new(uv.outputs["Object"], grain.inputs[0])
    ramp = node("ValToRGB")
    ramp.color_ramp.elements[0].position = 0.285
    ramp.color_ramp.elements[1].position = 0.695
    nt.links.new(grain.outputs[0], ramp.inputs[0])
    mix = node("MixRGB")
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = variation
    nt.links.new(ramp.outputs[0], mix.inputs[2])
    nt.links.new(col.outputs[0], mix.inputs[1])
    nt.links.new(mix.outputs[0], original)
    rough = node("MapRange")
    rough.inputs["To Min"].default_value = 0.61
    rough.inputs["To Max"].default_value = 0.921
    nt.links.new(grain.outputs[0], rough.inputs[0])
    nt.links.new(rough.outputs[0], p.inputs["Roughness"])


for k, d, t, v, f in [
    ("门下铺装", 0.62, 0.69, 0.15, 4.1),
    ("陶面砖", 0.43, 0.49, 0.09, 3.1),
    ("乳胶漆", 0.73, 0.52, 0.089, 2.8),
    ("宿舍灰", 0.53, 0.74, 0.146, 2.3),
    ("慢行路", 0.52, 0.54, 0.21, 1.3),
    ("铝板", 0.38, 0.49, 0.092, 2.21),
    ("浅米", 0.41, 0.5, 0.086, 1.6),
    ("杏黄", 0.38, 0.59, 0.113, 1.3),
    ("阴面", 0.42, 0.71, 0.136, 1.1),
    ("粉白", 0.26, 0.43, 0.052, 2.8),
    ("石英", 0.34, 0.58, 0.081, 12.4),
]:
    deposits(M[k], d, t, v, f)
for o in s.objects:
    if (
        o.type == "LIGHT"
        and o.name.startswith("Dec · 漫射")
        and -178 < o.location.x < -175
        and -229 < o.location.y < -208
    ):
        o.data.energy *= 0.56
# Return at the fascia, horizontal flashing and parapet
frame(216.4, -207.7, 3.923, pi / 2)
box(-10.7, -1.96, -0.27, 22.42, 2.18, 0.307, T)
box(7.32, -0.913, 17.29, 1.99, 1.14, 0.181, N)
box(23.99, -0.74, 17.12, 33, 0.84, 0.29, "铝板")
box(7.35, -0.136, 11.45, 1.17, 1.35, 4.88, "铝板")
for i in range(10):
    box(-6.58, -0.051 + i * 0.70, 0.91, 0.93, 0.711, 10.59, "铝板")
box(-2.68, -1.59, 0.035, 1.11, 3.041, 0.874, "勒脚")
box(-3.87, -1.76, 0.881, 3.91, 3.02, 0.077, F)
flush("康桥 · 入口侧壁及雨棚压边", 0.004)
frame()


# Allow a real top landing. Shorten the projecting foot independently of the apron.
def tuck(x):
    return -176.2 + (x + 176.2) * 0.832


for name in ("独立扶梯", "东侧扶梯封底"):
    ob = get(name)
    inv = ob.matrix_world.inverted()
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    seen = set()
    for v in bm.verts:
        if v in seen:
            continue
        stack = [v]
        seen.add(v)
        vs = []
        while stack:
            u = stack.pop()
            vs.append(u)
            for e in u.link_edges:
                w = e.other_vert(u)
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        p = ob.matrix_world @ (sum((u.co for u in vs), V()) / len(vs))
        if -210.21 < p.y < -204.54 and p.z < 9.61:
            for u in vs:
                q = ob.matrix_world @ u.co
                q.x = tuck(q.x)
                u.co = inv @ q
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
for o in s.objects:
    if (
        o.name.startswith("Dec · ")
        and o.type == "MESH"
        and -210.21 < o.location.y < -204.54
        and -175 < o.location.x < -166
        and 4.11 < o.location.z < 8.3
    ):
        o.location.x = tuck(o.location.x)
frame(-177.6, -218, 3.95, pi / 2)
for j in range(14):
    y = -6.2 + j * 0.276
    box(7.625, y, 1.171, 0.033, 0.04, 0.49, N)
rod((7.625, -6.2, 1.659), (7.625, -2.61, 1.659), 0.034, N)
# glazed shop return
for j in range(5):
    y = -4.82 + j * 0.742
    box(13.451, y, 6.211, 0.051, 0.705, 2.196, "浅灰绿幕窗")
    box(13.4, y - 0.342, 6.211, 0.063, 0.051, 2.196, D)
    box(13.4, y, 7.234, 0.063, 0.732, 0.057, D)
flush("梧桐苑 · 北侧橱窗转角与花池护栏", 0.002)
frame()


# North door detail check from the opposite half landing.
frame()
for k, g in [
    ("canopy-view", 0.69),
    ("sky-view", 1.49),
    ("outside-view", 1.25),
    ("outside-top", 0.63),
    ("desk-sign", 0.04),
    ("steel-duct", 0.02),
    ("poster", 0.09),
]:
    texture(k, "archive/survey-parts/" + k + ".jpg", g)
for o in list(s.objects):
    if o.name.startswith(("Dec · hall-door", "Dec · hall-top", "Dec · hall-right")):
        hide(o)
for key in (
    "方格藻井",
    "门面分格",
    "自助闸机",
    "半层楼梯和侧廊门墙",
    "闸机护栏及扶手面",
    "射灯与导向架",
):
    o = get(key)
    cut(
        o,
        lambda x, y, z: (
            abs(x) < 3.94
            and 95.91 < y < 99.36
            and 0.211 < z < 1.74
            or abs(x) < 8.1
            and 101.395 < y < 101.898
            and z < 7.79
            and z > 0.41
            and key in ("方格藻井", "门面分格")
        ),
    )
for j in range(-2, 3):
    x = j * 3.145
    for z, h in ((4.046, 3.71), (0.204, 3.071)):
        upper = z > 4
        if upper:
            for i in range(3):
                panel(
                    x,
                    101.764,
                    z + i * h / 3,
                    2.7,
                    h / 3,
                    "sky-view"
                    if i == 2 or (j in (-1, 0) and i == 1)
                    else "canopy-view",
                )
        else:
            panel(x, 101.765, z + 0.02, 2.707, 2.21, "outside-view")
            panel(x, 101.765, z + 2.23, 2.707, h - 2.23, "outside-top")
        for t in (-1, 1):
            box(x + t * 1.338, 101.597, z, 0.133, 0.212, h, "暗木")
        for i in range(4):
            if upper:
                box(x, 101.571, z + h * i / 3, 2.732, 0.17, 0.117, "暗木")
        if upper:
            for t in (-0.778, 0.778):
                box(x + t, 101.567, z, 0.12, 0.18, h, "暗木")
        else:
            for dz in (0, 2.216, 3.048):
                box(x, 101.571, z + dz, 2.747, 0.174, 0.108, "暗木")
            for t in (-0.815, 0.815):
                box(x + t, 101.575, z + 2.216, 0.099, 0.18, 0.821, "暗木")
            if j != 0:
                for dx in (-0.874, 0, 0.874):
                    box(x + dx, 101.55, z, 0.124, 0.17, 2.24, "暗木")
                for dz, key in (
                    (0.61, "暗木"),
                    (1.134, "帽灰"),
                    (1.19, "篷布"),
                    (1.24, "杏黄"),
                ):
                    box(x, 101.512, z + dz, 2.644, 0.066, 0.047, key)
            else:
                for side in (-1, 1):
                    ang = -side * 0.57
                    box(
                        x + side * 1.153, 101.096, z, 0.047, 1.22, 2.19, "通透玻璃", ang
                    )
                    for t in (-0.582, 0.582):
                        box(
                            x + side * 1.153 - t * sin(ang),
                            101.096 + t * cos(ang),
                            z,
                            0.079,
                            0.074,
                            2.19,
                            "暗木",
                        )
                    for u in (0, 0.68, 2.135):
                        box(
                            x + side * 1.153,
                            101.096,
                            z + u,
                            0.074,
                            1.22,
                            0.058,
                            "暗木",
                            ang,
                        )
                    rod(
                        (x + side * 0.95, 100.66, 0.938),
                        (x + side * 0.95, 100.66, 1.61),
                        0.017,
                        N,
                    )
box(0, 101.25, 3.648, 0.416, 0.094, 0.153, "门蓝")
for i in range(4):
    x = (i - 1.5) * 1.19
    box(x, 97.46, 0.196, 0.344, 1.842, 0.888, N)
    box(x, 97.46, 1.084, 0.35, 1.851, 0.076, B)
    box(x, 96.71, 1.164, 0.243, 0.337, 0.039, D)
    box(x, 96.65, 1.216, 0.174, 0.124, 0.01, "门蓝")
    for y in (96.942, 97.923):
        rod((x, y, 1.131), (x, y, 1.461), 0.023, B)
        box(x, y, 1.46, 0.224, 0.077, 0.331, D)
        box(x, y - 0.042, 1.477, 0.18, 0.026, 0.288, "灯")
    for t in (-1, 1):
        box(x + t * 0.172, 97.45, 0.266, 0.019, 1.75, 0.091, B)
    if i < 3:
        for t in (0, 1):
            box(x + 0.229 + t * 0.719, 97.36, 0.223, 0.026, 0.651, 0.861, "通透玻璃")
            mesh(
                [
                    pos(x + 0.179 + t * 0.831 + u * (1 - 2 * t), 97.29, 0.992 + v)
                    for u, v in [(0, 0), (0.39, -0.28), (0, -0.614)]
                ],
                [(0, 1, 2)],
                "蓝贴",
            )
for j in range(9):
    box(-2.462, 96.95, 0.264 + j * 0.084, 0.756, 0.693, 0.029, N)
for x in (-2.851, -2.078):
    box(x, 96.95, 0.193, 0.035, 0.693, 0.843, N)
for t in (-1, 1):
    box(-4.15 + t * 0.31, 100.29, 0.209, 0.584, 0.449, 0.72, "消防红")
    box(-4.15 + t * 0.31, 100.055, 0.395, 0.4, 0.019, 0.126, F)
# Dark polished stone joints and a thin glossy coating on walked terrazzo.
newmat("浅水磨石", (0.502, 0.46, 0.398), 0.286, 142, 0.00036)
for i in range(16):
    for j in range(14):
        x = (i - 7.5) * 1.13
        y = 87.16 + j * 1.067
        if y > 94.7 or abs(x) > 3.7:
            box(x, y, 0.192, 1.01, 0.958, 0.004, "浅水磨石")
flush("北馆 · 四机三通道和实构钢窗", 0.002)
# Paper board on the service stand and AC brackets
frame(344.33, -144.77, 4.068, 0.74 - pi / 2)
panel(0.32, -1.421, 0.048, 1.88, 0.764, "desk-sign")
for x in (-1.63, 1.63):
    for y in (-1.3, 1.3):
        box(x, y, -0.276, 0.155, 0.152, 0.279, B)
flush("弧楼 · 岗棚底座", 0.002)
frame(359, -131, 3.89, -pi / 2)
for j in range(10):
    panel(12.4, -9.688, 0.228 + 1.69 * j, 1.018, 1.573, "steel-duct")
for i in range(5):
    y = -5.97 + i * 3.64
    frame(359 + y, -146.41, 3.89)
    panel(0, 0, 0.354, 1.761, 1.186, "poster")
frame()

# Student traffic follows the entrance, distributing walkers over separate paths
actors = {}
for o in s.objects:
    if (
        o.type == "MESH"
        and o.active_material
        and o.active_material.name
        in (
            "walking-pedestrian-woman",
            "walking-pedestrian-man",
            "student-with-backpack",
            "chinese-man-in-casual-clothes",
            "chinese-woman-in-casual-clothes",
            "woman-in-jeans",
            "young-woman-in-white-t-shirt",
            "realistic-young-woman-in-hoodie",
        )
    ):
        actors.setdefault(o.active_material.name, o)
frame(-177.6, -218, 3.95, pi / 2)
for x, y, z, a, k in [
    (5.24, -8.03, 0.042, 2.74, "walking-pedestrian-man"),
    (9.446, -10.31, 0.042, 0.76, "woman-in-jeans"),
    (10.46, -10.72, 0.042, 0.67, "walking-pedestrian-man"),
    (11.35, -11.17, 0.042, 1.46, "chinese-woman-in-casual-clothes"),
    (2.61, -6.12, 0.042, -1.82, "young-woman-in-white-t-shirt"),
    (1.05, -8.54, 0.042, 1.04, "realistic-young-woman-in-hoodie"),
    (-1.24, -3.98, 0.65, -0.27, "chinese-man-in-casual-clothes"),
    (5.11, -3.47, 0.65, 0.72, "student-with-backpack"),
    (8.45, -10.52, 0.043, 2.51, "walking-pedestrian-woman"),
    (12.45, -10.49, 0.043, 0.41, "student-with-backpack"),
]:
    if k not in actors:
        continue
    place(actors[k], *pos(x, y, z), a)
    o = root.objects[-1]
    m = o.active_material.copy()
    o.material_slots[0].link = "OBJECT"
    o.material_slots[0].material = m
    n = bs(m)
    nt = m.node_tree
    if n.inputs[0].links:
        c = nt.nodes.new("ShaderNodeHueSaturation")
        c.inputs["Saturation"].default_value = 0.55
        c.inputs["Value"].default_value = rng.uniform(0.51, 0.82)
        nt.links.new(n.inputs[0].links[0].from_socket, c.inputs["Color"])
        nt.links.new(c.outputs[0], n.inputs[0])
frame()


# The two courtyard wings of Pengkang Hall follow the existing surveyed footprint.
for n in [
    319,
    920,
    804,
    847,
    914,
    1021,
    1187,
    1236,
    1424,
    1918,
    1920,
    2528,
    7321,
    7421,
    7441,
    8830,
    8891,
    9511,
    9657,
    9740,
    10049,
    3844,
    4246,
    6793,
    7727,
    8572,
    9379,
]:
    o = b.data.objects.get("乔木." + str(n))
    if o:
        hide(o)
peng = get("校园建筑 / 彭康楼")
cut(peng, lambda x, y, z: -150 < x < -104 and -237 < y < -191 and z > 18)
for v in peng.data.vertices:
    p = peng.matrix_world @ v.co
    if p.z > 4:
        p.z = 4 + (p.z - 4) * 0.655
        v.co = peng.matrix_world.inverted() @ p
cut(
    get("周边屋面 / 天沟与风机"),
    lambda x, y, z: (
        -152.1 < x < -82.3
        and -243.4 < y < -166.3
        and z > 18.3
        and (x > -103.56 or y > -190.2)
    ),
)
newmat("灰白粉刷", (0.582, 0.55, 0.497), 0.87, 52, 0.001)
for x0, y0, a, w in [
    (-152, -189.73, -0.011, 49),
    (-103.43, -189.93, -pi / 2 + 0.009, 53),
]:
    frame(x0, y0, 3.88, a)
    P = "灰白粉刷"
    count = round(w / 3.03)
    step = w / count
    box(w / 2, 0.46, 0, w, 1.41, 12.59, P)
    box(w / 2, -0.492, 12.44, w + 0.71, 1.151, 0.265, W)
    for j in range(count):
        x = (j + 0.5) * step
        for h in range(3):
            z = 1.11 + h * 3.77
            panes(
                x,
                -0.296,
                z,
                1.52,
                2.396,
                2,
                rng.choice(["纱帘0", "纱帘1", "浅灰绿幕窗"]),
                B,
            )
            box(x, -0.371, z - 0.096, 1.751, 0.403, 0.097, F)
            for t in (-0.754, 0.754):
                box(x + t, -0.391, z, 0.058, 0.164, 2.41, N)
        box(x, -0.291, 3.556, 1.553, 0.102, 1.214, N)
        box(x, -0.291, 7.315, 1.553, 0.102, 1.213, N)
        if j % 4 == 1:
            rod((x + 1.15, -0.36, 0.01), (x + 1.15, -0.36, 12.52), 0.066, N)
    for y in (-0.994, 21.03):
        mesh(
            [
                pos(xx, yy, z)
                for xx, yy, z in [
                    (-0.55, y, 12.68),
                    (w + 0.55, y, 12.68),
                    (w + 0.55, 10.1, 16.51),
                    (-0.55, 10.1, 16.51),
                ]
            ],
            [(0, 1, 2, 3)],
            "瓦红",
        )
    for i in range(round(w * 4.2)):
        x = i / 4.2
        rod((x, -0.984, 12.68), (x, 10.1, 16.51), 0.037, "瓦红", 5)
    flush("彭康楼 · 内院长窗与坡瓦", 0.004)
frame()
box(-125.4, -214, 3.51, 41.8, 46, 0.464, "勒脚")
box(-149.0, -221, 3.44, 5.46, 8.76, 0.496, T)
for j in range(66):
    box(-125.4, -236.5 + j * 0.689, 3.97, 41.76, 0.682, 0.018, F)
for j in range(57):
    box(-146.34, -236.31 + j * 0.804, 3.98, 0.267, 0.793, 0.125, "杏黄")
flush("彭康楼 · 停车场路缘", 0.003)
for j in range(10):
    for i in range(25):
        if rng.random() < 0.13:
            continue
        place(
            bike,
            -142.28 + j * 3.75 + rng.uniform(-0.22, 0.22),
            -232.4 + i * 1.59 + rng.uniform(-0.09, 0.09),
            3.991,
            rng.choice((0.08, 3.12)) + rng.uniform(-0.36, 0.39),
        )
for j, (x, y) in enumerate(
    [
        (-143.1, -222.7),
        (-145, -210),
        (-145, -197),
        (-134, -229),
        (-135, -202),
        (-116, -193),
        (324, -169),
        (327, -201),
        (313, -198),
        (156, 353),
        (159, 323),
        (173, 341),
    ]
):
    template = next(
        o for o in root.objects if "路侧法桐" in o.name and o.name.endswith(".004")
    )
    o = template.copy()
    root.objects.link(o)
    center = V((226.2, -191.42, 3.96))
    h = 4.01 if x < 0 else (3.94 if x > 300 else -4.29)
    factor = rng.uniform(0.84, 1.086)
    o.matrix_world = (
        Matrix.Translation((x, y, h))
        @ Matrix.Rotation(j * 1.835, 4, "Z")
        @ Matrix.Scale(factor, 4)
        @ Matrix.Translation(-center)
    )
# South podium facing the campus
frame(333.2, -186, 3.9, -pi / 2)
newmat("入口灰石", (0.201, 0.175, 0.152), 0.82, 92, 0.002)
newmat("粗面踏石", (0.283, 0.263, 0.231), 0.74, 149, 0.001)
deposits(M["入口灰石"], 0.51, 0.68, 0.151, 1.29)
deposits(M["粗面踏石"], 0.246, 0.63, 0.111, 6.6)
fac = get("南楼台阶、门廊")
for i, sl in enumerate(fac.material_slots):
    if i == 0 or sl.material.name.endswith("米白花岗岩挂板"):
        sl.material = M["入口灰石"]
cut(fac, lambda x, y, z: x < 333.09 and z < 6.95 and abs(y + 186) < 8.67)
for i in range(11):
    y = -13.16 + 0.417 * i + (3.04 if i >= 6 else 0)
    h = 0.15 * (i + 1)
    for j in range(11):
        box((j - 5) * 1.58, y, -0.02, 1.574, 0.425, h, "粗面踏石")
        box((j - 5) * 1.58, y - 0.197, h - 0.023, 1.574, 0.081, 0.033, F)
        for t in range(3):
            box((j - 5) * 1.58, y - 0.15 + 0.027 * t, h + 0.002, 1.556, 0.008, 0.004, N)
box(0, -9.349, -0.06, 17.411, 3.058, 0.961, "粗面踏石")
box(0, -2.991, -0.053, 17.48, 5.985, 1.686, "粗面踏石")
for side in (-1, 1):
    for i in range(11):
        y = -13.17 + i * 0.417 + (3.04 if i >= 6 else 0)
        z = 0.15 + i * 0.15
        rod((side * 8.44, y, z), (side * 8.44, y, z + 0.946), 0.026, N)
    for y0, y1, h0, h1 in (
        (-13.17, -11.085, 1.096, 1.846),
        (-11.085, -7.63, 1.846, 1.996),
        (-7.63, -5.96, 1.996, 2.596),
    ):
        rod((side * 8.44, y0, h0), (side * 8.44, y1, h1), 0.042, N)
    box(side * 6, -4.051, 1.63, 1.21, 1.237, 4.196, "入口灰石")
    for i in range(8):
        box(side * 6, -4.674, 1.653 + i * 0.512, 1.204, 0.042, 0.026, N)
    box(side * 6, -4.76, 2.038, 0.743, 0.112, 3.39, "铜字")
for z in [5.83, 6.07, 6.29]:
    box(0, -6.78, z, 15.71, 0.29, 0.078, N)
for i in range(12):
    x = (i - 5.5) * 0.904
    box(x, -0.921, 1.64, 0.879, 0.101, 3.71, "暗窗")
    box(x - 0.441, -1.018, 1.64, 0.059, 0.099, 3.72, N)
    box(x, -1.021, 4.49, 0.907, 0.139, 0.074, N)
    box(x - 0.304, -1.079, 2.51, 0.033, 0.061, 0.72, F)
for i in range(16):
    for j in range(6):
        box((i - 7.5) * 0.94, -1.14 - j * 0.93, 5.751, 0.921, 0.917, 0.06, "入口灰石")
for i in range(9):
    x = -19.47 + i * 4.4
    box(x, -0.024, 9.86, 0.026, 0.112, 1.171, N)
for z in (10.01, 10.99, 11.31):
    box(2.99, -0.23, z, 47.975, 0.534, 0.12, N)
flush("东南门南楼 · 台阶分石与雨篷", 0.003)
frame()

frame(333.2, -186, 3.9, -pi / 2)
for k in ["finance", "finance-left", "finance-mark"]:
    texture(k, "archive/survey-parts/" + k + ".jpg")
panel(-6, -4.822, 2.052, 0.73, 3.349, "finance-left")
panel(6, -4.822, 2.052, 0.73, 3.349, "finance")
panel(-15.25, -0.551, 4.08, 3.34, 1.069, "finance-mark")
frame()

# A mix of frame finishes in the bike parking rather than fleet duplicates.
for k, c in [
    ("黑漆", (0.019, 0.026, 0.031)),
    ("铬灰", (0.213, 0.232, 0.248)),
    ("漆白", (0.68, 0.632, 0.571)),
    ("旧黄", (0.53, 0.312, 0.049)),
]:
    newmat(k, c, 0.5)
for o in root.objects:
    if o.type != "MESH" or not (-146 < o.location.x < -100 or 341 < o.location.x < 357):
        continue
    for sl in o.material_slots:
        if sl.material and "天蓝" in sl.material.name and rng.random() > 0.21:
            sl.link = "OBJECT"
            sl.material = M[rng.choice(["黑漆", "黑漆", "铬灰", "漆白", "旧黄"])]
# North-facing laboratory corner and the adjacent planting bed.
frame(166, 333, -4.42, pi)
for x in (-1.39, -2.1):
    box(x, -0.823, 0.54, 0.726, 0.412, 0.567, "机白")
    panel(x, -1.042, 0.588, 0.702, 0.486, "air")
rod((-1.41, -0.826, 1.09), (-1.41, -0.826, 4.39), 0.025, N)
rod((-1.41, -0.826, 4.39), (-1.91, -0.826, 4.71), 0.025, N)
frame(166, 333, -4.42, -pi / 2)
rod((2.675, -0.618, 5.14), (2.675, -0.726, 5.14), 0.193, D, 32)
box(2.675, -0.739, 5.135, 0.361, 0.016, 0.024, N)
for i in range(14):
    box(i * 1.98 + 0.944, -0.724, -0.014, 1.969, 0.24, 0.19, T)
flush("东二 · 北侧空调、落管与气孔", 0.003)
for i in range(13):
    place(bike, 158.49, 329.81 - i * 0.861, -4.106, rng.uniform(-0.29, 0.24))
frame()
# Avoid the remaining flat proxy glazing on the podium
frame(333.2, -186, 3.9, -pi / 2)
for i in range(12):
    x = (i - 5.5) * 0.904
    box(x, -1.023, 1.64, 0.778, 0.023, 2.778, "蓝窗3")
    box(x, -1.037, 4.62, 0.769, 0.022, 0.675, "蓝窗0")
for i in range(7):
    for j in range(3):
        x = 9.12 + i * 2.16
        box(-x, -0.127, 6.102 + j * 1.16, 2.13, 0.036, 1.14, "入口灰石")
for z in (9.86, 10.44):
    for i in range(11):
        box(-17.28 + i * 3.61, -0.381, z, 0.29, 0.15, 0.282, "入口灰石")
flush("南楼 · 入口分格与窗上压条", 0.003)
frame()

# Local palms along the lab walls. Fan blades are split into individual folded leaflets.
for o in list(s.objects):
    if o.name.startswith(("Dec · 棕榈列", "Dec · 东二楼棕榈")):
        hide(o)
newmat("棕榈干", (0.113, 0.076, 0.041), 0.88, 32, 0.009)
newmat("纤维", (0.187, 0.118, 0.061), 0.88, 37, 0.003)
for row in range(2):
    for j in range(8):
        x, y, z = (
            (163.88, 329.6 - j * 3.41, -4.33)
            if row
            else (162.94, 355.52 + j * 3.49, -4.4)
        )
        frame(x, y, z)
        h = rng.uniform(2.65, 3.43)
        lean = rng.uniform(-0.11, 0.14)
        rod((0, 0, -0.19), (lean, 0, h), 0.147, "棕榈干", 13, 0.212)
        for q in range(23):
            t = q / 23
            rod(
                (lean * t, 0, h * t),
                (lean * t, 0, h * t + 0.068),
                0.177 + 0.044 * t,
                "纤维",
                10,
                0.189 + 0.052 * t,
            )
        for q in range(24):
            a = q * 2.4
            d = V((cos(a), sin(a), 0))
            v = V((-sin(a), cos(a), 0))
            slope = (q / 23 - 0.43) * 2.16
            p = V((lean, 0, h))
            c = p + d * rng.uniform(0.41, 0.72) + Z * slope * 0.65
            rod(tuple(p), tuple(c), 0.02, "纤维", 5, 0.011)
            m = "梧桐叶" + str(rng.choice([0, 1, 2, 4]))
            for k in range(19):
                f = (k - 9) / 9
                u = (d + Z * slope + v * f * 1.09).normalized()
                end = c + u * rng.uniform(0.84, 1.14) - Z * (0.63 - 0.24 * slope)
                mid = c + u * 0.592 - Z * 0.104
                mesh(
                    [
                        pos(*t)
                        for t in (
                            c,
                            mid - v * 0.038,
                            mid + Z * 0.024,
                            mid + v * 0.038,
                            end,
                        )
                    ],
                    [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3)],
                    m,
                )
        flush("实验楼 · 扇叶棕榈", 0)
frame()
for k in ("砌体", "门下铺装"):
    for node in M[k].node_tree.nodes:
        if node.type == "TEX_BRICK":
            for name in ("Color1", "Color2"):
                c = node.inputs[name].default_value
                if k == "砌体":
                    c[0] *= 0.79
                    c[1] *= 0.812
                    c[2] *= 0.841
for m in b.data.materials:
    if m.name.startswith(("Dec · pressed", "Dec · clay")):
        c = bs(m).inputs[0].default_value
        c[0] *= 0.746
        c[1] *= 0.694
        c[2] *= 0.676


# Infill utility elements and localized wear under the service ducts
frame(359, -131, 3.89, -pi / 2)
for i in range(5):
    y = -5.97 + i * 3.64
    box(15.24, y, 0.05, 0.07, 3.54, 1.72, "阴面")
    for j in range(2):
        box(15.32, y + j * 0.938 - 0.54, 0.41, 0.038, 0.825, 1.021, "帽灰")
        for k in range(4):
            box(
                15.35,
                y + j * 0.938 - 0.54,
                0.56 + k * 0.167,
                0.024,
                0.635,
                0.065,
                "机白",
            )
for i in range(6):
    x = 6.1 + i * 0.995
    y = -math.sqrt(14.74**2 - x * x) - 0.412
    box(x, y, 0.117, 0.825, 0.272, 2.94, "帽灰")
    for j in range(6):
        box(x - 0.332 + j * 0.132, y - 0.157, 0.144, 0.034, 0.055, 2.88, D)
for i in range(14):
    x = -4.9 + i * 0.695
    y = -math.sqrt(14.74**2 - x * x) - 0.374
    rod((x, y, 3.744), (x + 0.038, y, 2.79 + 0.611 * (i % 3)), 0.016, B)
for i in range(4):
    box(10.57, -12.47, 0.031 + i * 0.66, 1.04, 0.614, 0.625, N)
    panel(10.57, -12.799, 0.06 + i * 0.66, 0.949, 0.547, "air")
flush("弧楼 · 管线、机座与侧向布告栏", 0.003)
frame()
# Tree pits encircle the roots without obstructing the approach.
for x, y in ((225.16, -208.43), (226.2, -191.42), (223, -184), (225, -174)):
    for t in (-1, 1):
        box(x + t * 0.62, y, 3.949, 0.095, 1.31, 0.084, N)
        box(x, y + t * 0.62, 3.949, 1.29, 0.095, 0.084, N)
    box(x, y, 3.94, 1.139, 1.139, 0.061, "茶")
flush("康桥 · 树池边框", 0.004)
# Break up wear with directional joint residue on exposed metal sills only.
frame(216.4, -207.7, 3.923, pi / 2)
newmat("收口灰", (0.233, 0.215, 0.189), 0.81, 60)
for z in (2.72, 5.33, 7.94, 10.55, 13.16):
    for x in [-17.86, -16.431, -14.86, -8.58]:
        top = z - 0.014
        for n in range(rng.randint(2, 5)):
            u = x + rng.uniform(-0.052, 0.052)
            h = rng.uniform(0.047, 0.346)
            mesh(
                [
                    pos(u + a, -0.924, top - v)
                    for a, v in [
                        (-0.012, 0),
                        (0.016, 0),
                        (0.007, h * 0.64),
                        (0.002, h),
                        (-0.006, h * 0.52),
                    ]
                ],
                [(0, 1, 2, 3, 4)],
                "收口灰",
            )
for i in range(4):
    box(-12.8, -1.122, 0.993 + i * 0.208, 10.491, 0.046, 0.007, B)
flush("康桥 · 压条端部积灰", 0)
frame()
# Soften sky gradients and restore reflection contrast without mirror finishes.
world = s.world.node_tree
bg = next(n for n in world.nodes if n.type == "BACKGROUND")
base = bg.inputs[0].links[0].from_socket
tc = world.nodes.new("ShaderNodeTexCoord")
cloud = world.nodes.new("ShaderNodeTexNoise")
cloud.inputs["Scale"].default_value = 3.7
cloud.inputs["Detail"].default_value = 6
world.links.new(tc.outputs["Normal"], cloud.inputs[0])
v = world.nodes.new("ShaderNodeMapRange")
v.inputs["From Min"].default_value = 0.28
v.inputs["From Max"].default_value = 0.75
v.inputs["To Min"].default_value = 0.034
v.inputs["To Max"].default_value = 0.486
world.links.new(cloud.outputs[0], v.inputs[0])
mix = world.nodes.new("ShaderNodeMixRGB")
mix.inputs[2].default_value = (0.91, 1.05, 1.23, 1)
world.links.new(v.outputs[0], mix.inputs[0])
world.links.new(base, mix.inputs[1])
world.links.new(mix.outputs[0], bg.inputs[0])
for o in s.objects:
    if o.type == "LIGHT" and o.data.type == "SUN":
        o.data.angle = 0.057
# Lighting and cache checks take place before camera evaluation.
b.context.view_layer.update()

# The survey is a candidate, never replace the approved scene from here.
if "--save-survey" in sys.argv:
    b.context.preferences.filepaths.save_version = 0
    s["survey_note"] = "实景复测候选，保留原相机和时间轴。"
    b.ops.wm.save_as_mainfile(
        filepath=str(Path("archive/survey-candidate.blend").resolve()), compress=True
    )
