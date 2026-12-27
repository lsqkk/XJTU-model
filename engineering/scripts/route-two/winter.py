"""Route 2, winter pass. Run winter-samples.py first, then Blender 4.5.3."""

import shutil
import sys
import math
from pathlib import Path
import bpy as b
import bmesh
import numpy as np

root = Path(__file__).resolve().parents[3]
history = root / "archive/historical-projects"
stage = sys.argv[sys.argv.index("--") + 1]
parent = {
    "profiles": "before-route-two-winter",
    "winter": "route-two-profiles",
    "parallax": "route-two-winter",
}[stage]
dest = history / ("route-two-" + stage)
shutil.copytree(history / parent, dest)
samples = root / ".cache/winter"
D = b.data


def shader(m):
    return next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED")


def replace(m, key):
    im = D.images.load(str(samples / (key + ".png")))
    im.pack()
    n = next(q for q in m.node_tree.nodes if q.type == "TEX_IMAGE")
    n.image = im
    n.extension = "EXTEND"


def windows():
    # In stage eight the first MixRGB belonged to the stone/noise branch.
    # Follow the connected base color instead. Keep only a trace of the baked view.
    for m in D.materials:
        if m.library or not m.name.split(".")[0] == "R2 · pane":
            continue
        p = shader(m)
        mix = p.inputs[0].links[0].from_node
        assert (
            mix.type == "MIX_RGB"
            and mix.inputs[2].links[0].from_node.type == "TEX_IMAGE"
        )
        mix.inputs[0].default_value = 0.025
        p.inputs["Roughness"].default_value = 0.085 + 0.065 * m.diffuse_color[1]
        p.inputs["Specular IOR Level"].default_value = 0.54
        p.inputs["Metallic"].default_value = 0
        for q in m.node_tree.nodes:
            if q.type == "BUMP":
                q.inputs["Strength"].default_value = 0.02


def figures():
    # Slant-view spans (px at 768 width), sampled from feet to head.
    # Use only the broad silhouette below the raised spear, never carve unseen features.
    for i, (t, height, widths) in enumerate(
        [
            (111, 286, [50, 44, 56, 65, 90, 100, 83, 59, 28]),
            (120, 190, [145, 131, 118, 116, 78, 101, 93, 65, 28]),
            (121.5, 201, [90, 81, 92, 104, 118, 89, 79, 66, 72]),
            (142, 210, [102, 93, 168, 158, 161, 179, 78, 62, 29]),
        ]
    ):
        ob = D.objects["R2 · figure-" + str(i)]
        me = ob.data
        a = np.empty((len(me.vertices), 3), "f")
        me.vertices.foreach_get("co", a.ravel())
        n = len(a) // 2
        front, back = a[:n], a[n:]
        h = np.ptp(front[:, 2])
        z = (front[:, 2] - front[:, 2].min()) / h
        torso = 0.85 if i == 0 else 1
        span = np.interp(z / torso, np.linspace(0.035, 0.94, 9), widths) * h / height
        depth = (front[:, 0] - back[:, 0]) * 0.5
        # Soft bound, avoiding a flat clip at the head, waist or pedestal.
        radius = span * 0.42
        rounded = radius * np.tanh(depth / radius)
        if not i:
            rounded = np.where(z > 0.85, depth, rounded)
        front[:, 0] = -167.35 + rounded * 1.08
        back[:, 0] = -167.35 - rounded * 0.92
        me.vertices.foreach_set("co", a.ravel())
        bm = bmesh.new()
        bm.from_mesh(me)
        for _ in range(8):
            bmesh.ops.smooth_vert(
                bm,
                verts=bm.verts[:],
                factor=0.54,
                use_axis_x=True,
                use_axis_y=True,
                use_axis_z=True,
            )
        bm.to_mesh(me)
        bm.free()
        me.update()
        ob["oblique"] = str(t) + "s, width prior only. Reverse not observed."
        # Retain diffuse texture and use small-scale shading for the carving.

        for q in me.materials[0].node_tree.nodes:
            if q.type == "BUMP":
                q.inputs["Distance"].default_value = 0.017


def relief():
    a = D.objects["R2 · east-a"]
    old = a.data
    mat = old.materials[0]
    replace(mat, "frieze")
    D.objects["R2 · east-b"].hide_render = True
    D.objects["R2 · east-b"].hide_viewport = True
    me = D.meshes.new("Engineering west frieze")
    depth = np.load(samples / "height.npy").astype(float)
    rows, cols = depth.shape
    i, j = np.indices(depth.shape)
    u = j.ravel() / (cols - 1)
    v = 1 - i.ravel() / (rows - 1)
    # Top edge tied to existing masonry. Do not extend south beyond registered area.
    verts = np.column_stack(
        (
            -139.526 - 0.048 * np.clip((depth.ravel() - 50) / 110, 0, 1),
            -15.6 - 21.2 * u,
            1.141 + 3.05 * v,
        )
    )
    k = np.arange(rows * cols).reshape(rows, cols)[1:, :-1].ravel()
    me.from_pydata(
        verts.tolist(), [], np.column_stack((k, k + 1, k + 1 - cols, k - cols)).tolist()
    )
    me.materials.append(mat)
    uv = me.uv_layers.new()
    idx = np.empty(len(me.loops), "i")
    me.loops.foreach_get("vertex_index", idx)
    uv.data.foreach_set("uv", np.column_stack((u, v))[idx].astype("f").ravel())
    for q in me.polygons:
        q.use_smooth = True
    me.update()
    a.data = me
    a.name = "R2 · Engineering west frieze"
    a["source"] = "0127 100s with 98,101.5,92. Occlusions blank. Tonal height only."


def lobby():
    o = D.objects["R2 · foyer"]
    replace(o.active_material, "lobby")
    o.location.x = -0.98
    # Match four glass leaves and the two pull handles at 307s.
    me = next(
        q.data for q in b.context.scene.objects if "Materials glass lobby" in q.name
    )
    assert len(me.vertices) == 7528

    def box(i, x, y, w, d):
        for v in me.vertices[i : i + 8]:
            v.co.x = x + (d / 2 if v.co.x > xc else -d / 2)
            v.co.y = y + (w / 2 if v.co.y > yc else -w / 2)

    for j in range(5):
        for offset in [0, 8]:
            i = 6872 + 64 * j + offset
            xc, yc, _ = np.mean([v.co[:] for v in me.vertices[i : i + 8]], axis=0)
            if not offset:
                if j == 4:
                    box(i, -162.46, 214.39, 0.54, 0.024)
                else:
                    box(i, -162.43, 212 + (j - 1.5) * 1.05, 1.046, 0.024)
            else:
                box(i, -162.43, 212 + (j - 2) * 1.05, 0.009, 0.032)
    for j in range(3):
        i = 7408 + 8 * j
        xc, yc, _ = np.mean([v.co[:] for v in me.vertices[i : i + 8]], axis=0)
        box(i, -162.41, 212 + (j - 1) * 1.05, 0.012, 0.026)
    me.update()


def passage():
    # Recess the blind return, preserve the timber leaf. Limit to space before backing wall.
    me = next(q.data for q in b.context.scene.objects if "SMBA layered" in q.name)
    assert len(me.vertices) == 1416
    for v in me.vertices[592:600]:
        v.co.x += 0.18
    o = D.objects["R2 · passage"]
    o.location.x += 0.176
    p = shader(o.active_material)
    o.active_material.node_tree.links.new(
        p.inputs[0].links[0].from_socket, p.inputs["Emission Color"]
    )
    p.inputs["Emission Strength"].default_value = 0.33
    me.update()


def returns():
    for o in b.context.scene.objects:
        if o.library:
            continue
        for v in o.data.vertices:
            if "Timber entry" in o.name and v.co.x > -140.6:
                v.co.x += 0.16
            if "Materials entrance" in o.name and v.co.x < -163.1:
                v.co.x -= 0.24
        o.data.update()


def edit(z, fn):
    path = dest / "zones" / (z + ".blend")
    b.ops.wm.open_mainfile(filepath=str(path))
    if fn:
        fn()
    if stage == "profiles" and z != "entry-returns":
        windows()
    b.context.preferences.filepaths.save_version = 0
    b.ops.wm.save_as_mainfile(filepath=str(path), compress=True)


if stage == "profiles":
    for z, fn in {
        "art-court": figures,
        "engineering-crossing": relief,
        "strength-east": lobby,
        "centre-three": passage,
        "entry-returns": returns,
        "teaching-west": None,
        "west-two": None,
        "wutong-shops": None,
        "north-turn": None,
        "centre-hall": None,
    }.items():
        edit(z, fn)


def winter_trees():
    meshes = sorted(
        {o.data for o in b.context.scene.objects if o.name.startswith("R2 plane")},
        key=lambda m: m.name,
    )
    assert len(meshes) == 4
    # Leaf retention by branch sector, height and crown edge. Preserve bark and limewash.
    for j, me in enumerate(meshes):
        bm = bmesh.new()
        bm.from_mesh(me)
        leaves = []
        for f in bm.faces:
            if "梧桐叶" not in me.materials[f.material_index].name:
                continue
            x, y, z = f.calc_center_median()
            angle = math.atan2(y, x)
            cluster = math.sin(4 * angle + j + z * 0.54) + 0.63 * math.cos(
                7 * angle - z * 0.91 + j
            )
            threshold = 0.24 + 0.023 * (z - 10) + 0.12 * cluster
            if ((f.index * 7919 + 311 * j) % 10007) / 10007 > threshold:
                leaves.append(f)
        print("winter fall", me.name, len(leaves), flush=True)
        bmesh.ops.delete(bm, geom=leaves, context="FACES")
        bm.to_mesh(me)
        bm.free()
        me.update()
    # December brown foliage instead of summer chlorophyll.
    for i, m in enumerate(meshes[0].materials):
        if "梧桐叶" not in m.name:
            continue
        color = [
            (0.24, 0.103, 0.04, 1),
            (0.34, 0.18, 0.075, 1),
            (0.16, 0.074, 0.03, 1),
            (0.30, 0.133, 0.046, 1),
            (0.21, 0.117, 0.054, 1),
        ][i - 1]
        for q in m.node_tree.nodes:
            if q.type in ("BSDF_PRINCIPLED", "BSDF_TRANSLUCENT"):
                q.inputs[0].default_value = color


def vehicles():
    cars = [q for q in b.context.scene.objects if "C4 estate" in q.name]
    assert len(cars) == 22
    for o in cars:
        if abs(o.location.y - 64) < 0.1:
            # 178-181: white notchback directly behind the two bins. Front towards south.
            o.location.y -= 6.95
            o.location.z += 6.95 * 0.0125
            o.data = o.data.copy()
            o.data.name = "C4 white saloon"
        if abs(o.location.y + 3.7) < 0.1:
            o.rotation_euler.z = math.pi
            o.rotation_euler.x = 0.0125
        mod = o.modifiers.new("Rolled edges", "BEVEL")
        mod.width = 0.026
        mod.segments = 3
        mod.angle_limit = 0.36
        mod.harden_normals = True
        o.modifiers.new("Body panel highlights", "WEIGHTED_NORMAL")
    for me in {o.data for o in cars}:
        saloon = "saloon" in me.name
        for v in me.vertices:
            x, y, z = v.co
            # Taper bumper corners and crown the bonnet. Keep tyre radii and axle locations.
            if z < 0.65 and abs(y) < 1.74:
                continue
            v.co.x *= 1 - 0.129 * max(0, (abs(y) - 1.74) / 0.58) ** 2
            if y > 1.25 and z > 0.5:
                v.co.z -= 0.094 * ((y - 1.25) / 1.06) ** 2
            if z > 0.95:
                v.co.z -= (z - 0.95) * (0.11 if saloon else 0.034)
                if saloon:
                    v.co.z -= (
                        max(0, min(1, (-y - 0.55) / 1.25)) ** 1.6 * (z - 0.95) * 0.91
                    )
                    v.co.y += (
                        0.32
                        * max(0, min(1, (-y - 0.38) / 1.25))
                        * min(1, (z - 0.95) / 0.36)
                    )
        glass = shader(me.materials[1])
        glass.inputs["Roughness"].default_value = 0.078
        glass.inputs["Metallic"].default_value = 0.24
        glass.inputs[0].default_value = (0.023, 0.032, 0.048, 1)
        shader(me.materials[8]).inputs["Roughness"].default_value = 0.218
        me.update()


if stage == "winter":
    edit("wutong-west", winter_trees)
    edit("street-life", vehicles)


def screen():
    o = D.objects["R2 · foyer"]
    board = o.copy()
    board.data = o.data.copy()
    board.data.materials[0] = o.active_material.copy()
    board.name = "R2 · 305 307 308 registered screen"
    o.users_collection[0].objects.link(board)
    replace(board.active_material, "screen")
    for v in board.data.vertices:
        v.co.y = 212 + (v.co.y - 212) * 0.57
        v.co.z = -0.92 + (v.co.z + 0.67) * 0.82
    board.location.x += 0.121
    board["depth"] = "Visible returns only. Distance estimated."
    # The centre of the old photograph contains handles. Leave only the two side strips.
    me = o.data
    bm = bmesh.new()
    bm.from_mesh(me)
    for y in (210.86, 213.14):
        bmesh.ops.bisect_plane(
            bm,
            geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
            plane_co=(-162, y, 0),
            plane_no=(0, 1, 0),
            dist=0.0001,
        )
    bmesh.ops.delete(
        bm,
        geom=[f for f in bm.faces if abs(f.calc_center_median().y - 212) < 1],
        context="FACES",
    )
    assert len(bm.faces) == 2
    bm.to_mesh(me)
    bm.free()
    me.update()


def opening():
    # Split only the long plinth. The old stone course crossed the open leaf at knee height.
    me = next(o.data for o in b.context.scene.objects if "west wing end -1" in o.name)
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    vs = [bm.verts[i] for i in range(1464, 1472)]
    assert all(abs(v.co.x + 140.34) < 0.181 for v in vs)
    geom = (
        vs
        + list({e for v in vs for e in v.link_edges})
        + list({f for v in vs for f in v.link_faces})
    )
    copy = bmesh.ops.duplicate(bm, geom=geom)["geom"]
    for v in vs:
        if v.co.y > 319:
            v.co.y = 317.90
    for v in copy:
        if isinstance(v, bmesh.types.BMVert) and v.co.y < 319:
            v.co.y = 319.99
    bm.to_mesh(me)
    bm.free()
    me.update()


def wall_clearance():
    for name in ("乔木.1184", "乔木.1264"):
        o = D.objects[name]
        assert not o.library
        o.hide_viewport = o.hide_render = True


def north_trees():
    # Keep the two foreground tree anchors and use the street's winter branch mesh.
    from mathutils import Vector

    with D.libraries.load(str(dest / "zones/wutong-west.blend"), link=False) as (
        src,
        dst,
    ):
        dst.objects = ["R2 plane", "R2 plane.001"]
    for name, src in zip(["乔木.1965", "乔木.2408"], dst.objects):
        o = D.objects[name]
        h = o.dimensions.z
        base = o.matrix_world @ Vector(
            [(o.bound_box[0][i] + o.bound_box[6][i]) / 2 for i in [0, 1]]
            + [o.bound_box[0][2]]
        )
        o.modifiers.clear()
        o.data = src.data
        o.location = base
        o.rotation_euler.x = o.rotation_euler.y = 0
        o.scale = (h / max(v.co.z for v in o.data.vertices),) * 3
        D.objects.remove(src, do_unlink=True)


def coachwork():
    # Preserve the existing wheel arches, mirrors and lamps. Interpolate the roof and
    # glazing before bending them so the highlights follow the roof and shoulder.
    cars = [o for o in b.context.scene.objects if "C4 estate" in o.name]
    for me in {o.data for o in cars}:
        bm = bmesh.new()
        bm.from_mesh(me)
        edges = [
            e
            for e in bm.edges
            if max(v.co.z for v in e.verts) > 0.87 and e.calc_length() > 0.24
        ]
        bmesh.ops.subdivide_edges(bm, edges=edges, cuts=5, use_grid_fill=True)
        for v in bm.verts:
            x, y, z = v.co
            if z < 0.67:
                continue
            roof = max(0, min(1, (z - 0.92) / 0.54))
            shoulder = max(0, 1 - ((z - 0.95) / 0.22) ** 2)
            v.co.x *= 1 - 0.055 * roof**2 + 0.017 * shoulder
            v.co.z -= roof * (
                0.112 * (abs(y + 0.23) / 1.63) ** 2 + 0.069 * (x / 0.85) ** 4
            )
            v.co.z += 0.031 * max(0, 1 - (x / 0.87) ** 2) * min(1, (z - 0.67) / 0.22)
            if y > 1.28:
                v.co.y -= 0.094 * (x / 0.92) ** 4 * min(1, (y - 1.28) / 0.85)
        for f in bm.faces:
            if f.material_index in (1, 8) and f.calc_center_median().z > 0.92:
                f.smooth = True
        bm.to_mesh(me)
        bm.free()
        me.update()
    for o in cars:
        if "saloon" in o.data.name:
            o.location.y -= 0.83
            o.location.z += 0.83 * 0.0125


if stage == "parallax":
    for z, fn in [
        ("strength-east", screen),
        ("centre-three", opening),
        ("campus-core", wall_clearance),
        ("perimeter-vegetation", north_trees),
        ("street-life", coachwork),
    ]:
        edit(z, fn)
