"""Additional local stages for Route 2. Always start from a new folder."""

import json
import random
import shutil
import sys
from math import cos, sin
from pathlib import Path

import bpy as b
import numpy as np

root = Path(__file__).resolve().parents[3]
sys.path[:0] = [
    str(Path(__file__).parent),
    str(root / "archive/legacy-scripts/route-one"),
]
from fabric import D, Kit, V, mat  # noqa: E402
from fronts import Front, grade, samples, surface  # noqa: E402

stage = sys.argv[sys.argv.index("--") + 1]
prev = {
    "court": "before-route-two-detail",
    "walk": "route-two-court",
    "proof": "route-two-walk",
    "check": "route-two-proof",
}[stage]
history = root / "archive/historical-projects"
dest = history / ("route-two-" + stage)
shutil.copytree(history / prev, dest)
zones = dest / "zones"
assembly = dest / "campus-assembly.blend"
random.seed(12709)


def load(p):
    b.ops.wm.open_mainfile(filepath=str(p))


def save(p):
    b.context.preferences.filepaths.save_version = 0
    b.ops.wm.save_as_mainfile(filepath=str(p), compress=True)


def build(name, fn):
    b.ops.wm.read_factory_settings(use_empty=True)
    k = Kit(name)
    k.c.name = "R2 · " + name
    fn(k)
    for o in k.c.objects:
        if o.name.startswith("R1"):
            o.name = "R2" + o.name[2:]
    for m in D.materials:
        if not m.library and m.name.startswith("R1"):
            m.name = "R2" + m.name[2:]
    save(zones / (name + ".blend"))


def grid(k, key, x, y, z, w, h, depth):
    # Local normal +X. First layer is the camera-facing relief.
    a = np.load(samples / (key + ".npy"))
    ny, nx = a.shape
    statue = key.startswith("figure")
    mask = a > 0 if statue else np.ones_like(a, bool)
    ind = np.full(mask.shape, -1)
    ind[mask] = np.arange(mask.sum())
    i, j = np.where(mask)
    uv = np.stack([j / (nx - 1), 1 - i / (ny - 1)], 1)
    d = a[mask] / max(a.max(), 1) * depth
    verts = np.stack([x + d, y + w * (uv[:, 0] - 0.5), z + h * uv[:, 1]], 1)
    q = np.stack([ind[1:, :-1], ind[1:, 1:], ind[:-1, 1:], ind[:-1, :-1]], 2).reshape(
        -1, 4
    )
    q = q[(q >= 0).all(1)]
    faces = q.tolist()
    count = len(faces)
    if statue:
        n = len(verts)
        back = verts.copy()
        back[:, 0] = x - 0.82 * d
        verts = np.concatenate([verts, back])
        uv = np.concatenate([uv, uv])
        faces.extend((q[:, ::-1] + n).tolist())
        edges = set()
        for quad in q.tolist():
            for u, v in zip(quad, quad[1:] + quad[:1]):
                if (v, u) in edges:
                    edges.remove((v, u))
                else:
                    edges.add((u, v))
        faces.extend([[v, u, u + n, v + n] for u, v in edges])
    me = D.meshes.new(key)
    me.from_pydata(verts.tolist(), [], faces)
    me.update()
    layer = me.uv_layers.new()
    loop = np.empty(len(me.loops), dtype=np.int32)
    me.loops.foreach_get("vertex_index", loop)
    layer.data.foreach_set("uv", uv[loop].astype(np.float32).ravel())
    me.materials.append(surface(key, "dedcd6"))
    if statue:
        me.materials.append(
            mat("carved stone reverse", "d7d4ca", tex="granite_tile_03")
        )
    for p in me.polygons:
        p.use_smooth = True
        if p.index >= count:
            p.material_index = 1
    o = D.objects.new("R2 · " + key, me)
    k.c.objects.link(o)
    o["source"] = "0127 " + str(
        ([109, 117, 138.5, 140] if statue else [116, 119, 139, "139+137"])[int(key[-1])]
    )
    o["depth"] = (
        "Silhouette envelope only. Reverse not surveyed."
        if statue
        else "Local contrast, unmeasured."
    )


def courtyard(k):
    f = Front(k, -172.71, -10.6, 1)
    B = f.box
    for j in range(-4, 5):
        u = j * 4.03
        B(u, -0.29, 4.46, 4.03, 1.06, 10.56, f.brick, 0.72)
        B(u, 0.27, 0.33, 4.03, 0.36, 1.58, f.brick, -1)
        f.window(u, 0.29, 3.58, 1.85, 4.69)
        f.window(u, 0.29, 8.32, 1.96, 1.28)
        B(u, 0.34, 9.66, 4.03, 0.76, 0.245, f.wall, 0.89)
        B(u, 0.35, 9.85, 4.03, 0.92, 0.14, k.ink)
    for j, u in enumerate([-10.075, -2.015, 6.045, 14.105]):
        B(u, 0.48, 4.92, 2.044, 0.37, 6.94, k.ink)
        grid(k, "panel-" + str(j), f.x + 0.67, f.y + u, f.z + 1.515, 1.95, 6.81, 0.042)
    for side in [-1, 1]:
        u = side * 22.33
        B(u, -0.5, 3.52, 8.4, 1.28, 8.61, f.brick, 0.53)
        B(u, 0.06, 7.83, 8.54, 0.83, 0.25, k.gr, 0.87)
        for shift in [-2.96, 2.94]:
            f.window(u + shift, -0.03, 3.82, 1.43, 5.27)
        f.pipe(u + side * 4, 0.19, 0.09, 7.62)
        if side < 0:
            for off in [-2.04, 2.04]:
                B(u + off, 0.42, 2.34, 0.42, 1.27, 4.85, f.wall, -0.58)
            B(u, 0.44, 4.73, 4.56, 1.68, 0.37, f.wall, 0.85)
            f.window(u, 0.11, 2.13, 3.43, 4.17, 4, k.ink)
            B(u, 1.51, 0.015, 5.58, 3.49, 0.32, k.gr)
        else:
            f.window(u, -0.03, 3.82, 1.43, 5.27)
    f.end("Art court lower and clerestory bays")
    for i, (y, w, h, base, thick) in enumerate(
        [
            (-25.2, 3.12, 3.85, 1.32, 0.49),
            (-19.16, 2.24, 2.78, 1.74, 0.68),
            (-6.42, 2.55, 3.21, 1.54, 0.65),
            (0.54, 2.72, 2.99, 1.58, 0.66),
        ]
    ):
        x = -167.35
        z = grade(y)
        g = Front(k, x, y, 1)
        g.z = z
        g.box(0, 0, base * 0.5 - 0.03, 1.58, 1.49, base + 0.06, g.brick, -0.95)
        g.plaque("plinth", 0, 0.75, base * 0.5, 1.57, base)
        g.box(0, 0, base, 1.67, 1.61, 0.102, k.gr, 0.77)
        g.end("Carved group plinth " + str(i + 1))
        grid(
            k,
            "figure-" + str(i),
            x,
            y - (0.28 if i == 0 else 0),
            z + base - 0.028,
            w,
            h,
            thick,
        )
    # Cedars in front of reliefs. Use sampled bark on flared stems, branchlets in whorls.
    bark = surface("bark", "66524a", weather=True)
    needles = [
        mat("needle clusters", v) for v in ["354737", "304335", "26392c", "546349"]
    ]
    for x, y in [
        (-169.8, -27.2),
        (-166, -22.3),
        (-168.7, -15.9),
        (-169.5, -9.1),
        (-168.6, -3.25),
        (-165.4, 5.6),
    ]:
        z = grade(y)
        height = random.uniform(13.6, 17.3)
        k.rod((x, y, z - 0.1), (x, y, z + 0.68), 0.42, bark, 18, 0.283)
        k.rod((x, y, z + 0.65), (x, y, z + height), 0.283, bark, 18, 0.051)
        for j in range(54):
            a = j * 2.4 + random.random() * 0.6
            frac = j / 54
            length = (1 - frac * 0.85) * random.uniform(2.2, 4.9)
            p = V((x, y, z + height * (0.43 + 0.56 * frac)))
            u = V((cos(a), sin(a), 0.13))
            v = V((-sin(a), cos(a), 0))
            k.rod(p, p + u * length, 0.059, bark, 6, 0.009)
            for sign in (-1, 1):
                for m in range(8):
                    t = 0.15 + m * 0.105
                    start = p + length * t * u
                    twig = sign * v * (1.14 - t) * 0.96 + u * 0.42 - V((0, 0, 0.26))
                    k.rod(start, start + twig, 0.017, bark, 4, 0.006)
                    for left in range(7):
                        q = start + twig * (left + 0.5) / 7
                        d = v * random.uniform(0.11, 0.3) + V((0, 0, -0.13))
                        e = u * 0.15 + V((0, 0, 0.07))
                        k.emit(
                            [q - d, q + e, q + d, q - e],
                            [(0, 1, 2, 3)],
                            random.choice(needles),
                        )
        k.flush("Art court cedar", 0)


def audit():
    load(assembly)
    s = b.context.scene
    assert (s.frame_start, s.frame_end, s.camera.name) == (1, 432, "X5 · YifuAir")
    assert all(
        lib.filepath.startswith("//")
        and not lib.is_missing
        and Path(b.path.abspath(lib.filepath, library=lib.parent))
        .resolve()
        .is_relative_to(dest)
        for lib in D.libraries
    )
    assert not [
        i for i in D.images if i.users and i.source == "FILE" and not i.packed_file
    ]
    report = dict(
        objects=len(s.objects),
        active=s.camera.name,
        frames=[s.frame_start, s.frame_end],
        cameras=sum(o.type == "CAMERA" for o in s.objects),
        libraries=len(D.libraries),
        missing=0,
        unpacked=0,
        packed=sum(bool(i.packed_file) for i in D.images),
        zones={
            c.name: len(c.objects)
            for c in s.collection.children
            if c.name.startswith("R2")
        },
    )
    assert report["cameras"] == 185 and all(report["zones"].values())
    print("AUDIT", report, flush=True)
    (root / "engineering/verification" / ("route-two-" + stage + ".json")).write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf8"
    )


def link(parts):
    for name, fn in parts.items():
        build(name, fn)
    load(assembly)
    for name in parts:
        with D.libraries.load(
            str(zones / (name + ".blend")), link=True, relative=True
        ) as (src, out):
            out.collections = ["R2 · " + name]
        b.context.scene.collection.children.link(out.collections[0])
    save(assembly)


if stage == "court":
    path = zones / "campus-core.blend"
    load(path)
    old = D.objects["17 校园建筑 / 唐仲英艺术庭院"]
    # Only lower the implausible envelope along the gallery, leaving the rear wing as found.
    for v in old.data.vertices:
        p = old.matrix_world @ v.co
        if p.x > -189 and p.z > -0.3:
            p.z = -0.3 + (p.z + 0.3) * (0.426 if p.y < 7.5 and p.y > -29 else 0.361)
            v.co = old.matrix_world.inverted() @ p
    save(path)
    build("art-court", courtyard)
    audit()
if stage == "walk":
    import crossings
    import north

    for name in ["campus-core", "perimeter-vegetation"]:
        path = zones / (name + ".blend")
        load(path)
        for o in b.context.scene.objects:
            if o.library:
                continue
            if o.name.startswith("乔木"):
                x, y, z = o.matrix_world @ (sum((V(v) for v in o.bound_box), V()) / 8)
                if (
                    (-143 < x < -108 and abs(y) < 8.1)
                    or (-170 < x < -135 and 389 < y < 418)
                    or (-150 < x < -90 and 404 < y < 425)
                ):
                    o.hide_render = o.hide_viewport = True
            if o.name == "17 校园建筑 / 软件学院西小楼":
                for v in o.data.vertices:
                    p = o.matrix_world @ v.co
                    p.z = -5.3 + (p.z + 5.3) * 0.616
                    v.co = o.matrix_world.inverted() @ p
        save(path)
    link({"engineering-crossing": crossings.build, "north-turn": north.build})
    audit()


def materials():
    for m in D.materials:
        if m.library or not m.use_nodes:
            continue
        n = m.node_tree.nodes
        p = next((q for q in n if q.type == "BSDF_PRINCIPLED"), None)
        if not p:
            continue
        if "pane" in m.name or "glass curtain" in m.name or "laminated glass" in m.name:
            # Vary obscuration between casements while retaining real, angle-dependent reflections.
            p.inputs["Metallic"].default_value = 0.04
            p.inputs["Specular IOR Level"].default_value = 0.36
            if p.inputs["Roughness"].is_linked:
                m.node_tree.links.remove(p.inputs["Roughness"].links[0])
            p.inputs["Roughness"].default_value = random.uniform(0.187, 0.317)
            if "pane" in m.name:
                mix = next((q for q in n if q.type == "MIX_RGB"), None)
                if mix:
                    mix.inputs[0].default_value = random.uniform(0.044, 0.165)
                scale = next((q for q in n if q.type == "VECT_MATH"), None)
                if scale:
                    scale.inputs["Scale"].default_value = random.uniform(0.23, 0.54)
            else:
                p.inputs["Transmission Weight"].default_value = 0.19
        if "porcelain" in m.name:
            for q in n:
                if q.type == "TEX_BRICK":
                    q.inputs["Color1"].default_value = (0.79, 0.77, 0.71, 1)
                    q.inputs["Color2"].default_value = (0.71, 0.7, 0.67, 1)
        if "figure-" in m.name:
            p.inputs["Specular IOR Level"].default_value = 0.18
            for q in n:
                if q.type == "BUMP":
                    q.inputs["Distance"].default_value = 0.009


def deepen():
    # The views show only the reveals. Move the photographic backstop behind real frames.
    for o in b.context.scene.objects:
        if o.name == "R2 · passage":
            o.location.x += 0.396
        if "SMBA layered" in o.name:
            for v in o.data.vertices:
                if abs(v.co.y - 318.94) < 1.22 and abs(v.co.x + 140.86) < 0.107:
                    v.co.x += 0.422
        if o.name == "R2 · foyer":
            o.location.x -= 0.72
        if "Materials glass lobby" in o.name:
            for q in o.data.polygons:
                if (
                    "glass curtain" in o.material_slots[q.material_index].name
                    and q.center.z < 0.7
                    and abs(q.center.y - 212) < 2.24
                ):
                    for i in q.vertices:
                        if o.data.vertices[i].co.x > -162.64:
                            o.data.vertices[i].co.x -= 0.44


def extra(k):
    # Return cheeks and thresholds frame the shallow interior samples.
    f = Front(k, -140.06, 318.94, -1)
    for u in [-1.03, -0.006]:
        f.box(u, 0.748, 1.54, 0.043, 0.547, 2.85, k.ink)
    f.box(-0.51, 0.749, 2.97, 1.09, 0.56, 0.176, k.ink)
    f.box(-0.51, 0.725, 0.137, 1.035, 0.56, 0.053, k.gr)
    f.end("Timber entry rebate")
    g = Front(k, -163.72, 212, 1)
    for u in [-2.07, 2.07]:
        g.box(u, 1.1, 1.63, 0.15, 1.1, 3.29, k.ink)
    g.box(0, 1.06, 3.193, 4.11, 1.07, 0.056, k.steel)
    g.box(0, 1.31, 0.195, 4.13, 0.09, 0.028, k.steel)
    g.end("Materials entrance returns")


def plane_layers():
    src = D.objects["R2 plane"].data
    variants = []
    for idx in range(4):
        me = src.copy()
        v = np.empty(len(me.vertices) * 3, dtype="f")
        me.vertices.foreach_get("co", v)
        a = v.reshape(-1, 3)
        z = a[:, 2].copy()
        h = z / z.max()
        # Root flare, trunk taper and a mild azimuth-dependent lean above the crotch.
        a[:, :2] *= (
            1
            + np.exp(-np.maximum(z, 0) * 2.2) * 0.36
            + np.clip(1 - z / 6, 0, 1) * (0.22 + 0.05 * idx)
        )[:, None]
        a[:, 0] += np.sin(z * 0.32 + idx) * h * (idx + 0.5) * 0.37
        a[:, 1] += np.cos(z * 0.39 - idx) * h * 0.73
        a[:, 2] += h * np.sin(a[:, 0] * 0.59 + idx) * 0.79
        me.vertices.foreach_set("co", v)
        me.update()
        variants.append(me)
    for ob in b.context.scene.objects:
        if ob.name.startswith("R2 plane") and ob.data == src:
            ob.data = random.choice(variants)


def roof():
    o = D.objects["27 周边屋面 / 天沟与风机"]
    for v in o.data.vertices:
        p = o.matrix_world @ v.co
        if -189.15 < p.x < -171.5 and -39 < p.y < 17 and 19 < p.z < 25:
            p.z = -0.3 + (p.z + 0.3) * (0.426 if -29 < p.y < 7.5 else 0.361)
            v.co = o.matrix_world.inverted() @ p
    for o in b.context.scene.objects:
        if not o.library and o.name.startswith("乔木"):
            x, y, z = o.matrix_world @ (sum((V(v) for v in o.bound_box), V()) / 8)
            if (-146 < x < -129 and 73 < y < 87) or (-167 < x < -141 and 395 < y < 406):
                o.hide_render = o.hide_viewport = True


if stage == "proof":
    import crossings
    import street_life

    build("engineering-crossing", crossings.build)
    for name in [
        "campus-core",
        "wutong-west",
        "art-court",
        "teaching-west",
        "centre-three",
        "centre-hall",
        "west-two",
        "strength-east",
        "wutong-shops",
        "engineering-crossing",
        "north-turn",
    ]:
        path = zones / (name + ".blend")
        load(path)
        if name == "campus-core":
            roof()
        elif name == "wutong-west":
            plane_layers()
        else:
            materials()
            if name in ("centre-three", "strength-east"):
                deepen()
        save(path)
    link({"street-life": lambda k: street_life.build(k, zones), "entry-returns": extra})
    audit()


def clear_door():
    glass = D.materials.new("R2 · foyer clear leaf")
    glass.use_nodes = True
    nodes = glass.node_tree.nodes
    link_socket = glass.node_tree.links.new
    p = nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (0.12, 0.21, 0.22, 1)
    p.inputs["Roughness"].default_value = 0.145
    mix = nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = 0.074
    link_socket(nodes.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
    link_socket(p.outputs[0], mix.inputs[2])
    link_socket(mix.outputs[0], nodes.get("Material Output").inputs[0])
    count = 0
    for o in b.context.scene.objects:
        if "Materials glass lobby" in o.name:
            o.data.materials.append(glass)
            for q in o.data.polygons:
                if (
                    "glass curtain" in o.material_slots[q.material_index].name
                    and q.center.z < 0.7
                    and abs(q.center.y - 212) < 2.75
                ):
                    q.material_index = len(o.data.materials) - 1
                    count += 1
        if o.name == "R2 · foyer":
            m = o.active_material
            p = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED")
            m.node_tree.links.new(
                p.inputs[0].links[0].from_socket, p.inputs["Emission Color"]
            )
            p.inputs["Emission Strength"].default_value = 0.28
    assert count


if stage == "check":
    for name in ["strength-east", "campus-core", "perimeter-vegetation", "north-turn"]:
        path = zones / (name + ".blend")
        load(path)
        if name == "strength-east":
            clear_door()
        elif name == "north-turn":
            with D.libraries.load(str(zones / "art-court.blend"), link=False) as (
                source,
                target,
            ):
                target.objects = [
                    key for key in source.objects if "Art court cedar" in key
                ][:3]
            trees = target.objects
            for tree in trees:
                D.collections["R2 · north-turn"].objects.link(tree)
            b.context.view_layer.update()
            for i, (x, y, h, w) in enumerate(
                [
                    (-114.1, 393, 8, 0.45),
                    (-109, 392.4, 9, 0.61),
                    (-101.7, 392.7, 7.8, 0.58),
                ]
            ):
                src = trees[i]
                ob = src
                ob.name = "R2 · north garden conifer"
                base = sum((V(v) for v in src.bound_box), V()) / 8
                base.z = min(v[2] for v in src.bound_box)
                ob.scale = (
                    w,
                    w,
                    h / (max(v[2] for v in src.bound_box) - base.z),
                )
                ob.location = (
                    V((x, y, grade(y) - 0.05)) - ob.matrix_basis.to_3x3() @ base
                )
        else:
            for o in b.context.scene.objects:
                if o.library or not o.name.startswith("乔木"):
                    continue
                x, y, z = o.matrix_world @ (sum((V(v) for v in o.bound_box), V()) / 8)
                if -111 < x < -100 and 390 < y < 409:
                    o.hide_render = o.hide_viewport = True
                elif -190 < x < -144 and 410 < y < 450 and len(o.data.polygons) < 8000:
                    mod = o.modifiers.new("Distant crown silhouette", "SUBSURF")
                    mod.levels = 1
                    mod.render_levels = 2
                    for q in o.data.polygons:
                        q.use_smooth = True
        save(path)
    audit()
