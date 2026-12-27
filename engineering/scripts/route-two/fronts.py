"""Local frame: u increases to viewer's right, d points out, h above entrance."""

from pathlib import Path

from fabric import D, V, b, cos, mat, pi, r, sin

samples = Path(__file__).resolve().parents[3] / ".cache/r2"


def grade(y):
    return max(-0.03 - 0.0125 * y, min(3.77, -2.135 - 0.04545 * y))


def surface(key, tint, tile=None, weather=False):
    m = mat(key, tint, 0.81, tile)
    n = m.node_tree.nodes
    L = m.node_tree.links.new
    p = next(q for q in n if q.type == "BSDF_PRINCIPLED")
    p.inputs["Specular IOR Level"].default_value = 0.23

    def node(kind, x, y):
        q = n.new("ShaderNode" + kind)
        q.location = (x, y)
        return q

    def blend(base, other, f, mode, y):
        q = node("MixRGB", -340, y)
        q.blend_type = mode
        for i, a in enumerate([f, base, other]):
            if isinstance(a, b.types.NodeSocket):
                L(a, q.inputs[i])
            else:
                q.inputs[i].default_value = a
        return q.outputs[0]

    im = node("TexImage", -1320, 1120)
    im.image = D.images.load(str(samples / (key + ".png")), check_existing=True)
    if not im.image.packed_file:
        im.image.pack()
    if not weather:
        L(im.outputs[0], p.inputs[0])
        bump = next(q for q in n if q.type == "BUMP")
        L(im.outputs[0], bump.inputs["Height"])
        bump.inputs["Distance"].default_value = (
            0.013 if key.startswith("panel") else 0.002
        )
        return m
    geo = node("NewGeometry", -2140, 1250).outputs["Position"]
    im.projection = "BOX"
    sc = node("VectorMath", -1710, 1170)
    sc.operation = "SCALE"
    L(geo, sc.inputs[0])
    sc.inputs["Scale"].default_value = 0.54 if key == "masonry" else 1.32
    L(sc.outputs[0], im.inputs[0])
    base = blend(p.inputs[0].links[0].from_socket, im.outputs[0], 0.31, "MIX", 1090)
    # Per-face distances to exposed courses and ground are interpolated on the mesh.
    a = node("VertexColor", -1390, 1590)
    a.layer_name = "runoff"
    stretched = node("VectorMath", -1820, 1700)
    stretched.operation = "MULTIPLY"
    stretched.inputs[1].default_value = (9, 9, 0.56)
    L(geo, stretched.inputs[0])
    rain = node("TexNoise", -1530, 1900)
    L(stretched.outputs[0], rain.inputs[0])
    rain.inputs["Scale"].default_value = 1.4
    ramp = node("ValToRGB", -1090, 1860)
    ramp.color_ramp.elements[0].position = 0.39
    ramp.color_ramp.elements[1].position = 0.68
    L(rain.outputs[0], ramp.inputs[0])
    f = blend(a.outputs[0], ramp.outputs[0], 0.85, "MULTIPLY", 1680)
    L(blend(base, (0.47, 0.42, 0.37, 1), f, "MULTIPLY", 1360), p.inputs[0])
    return m


class Front:
    def __init__(self, k, x, y, sign):
        self.k = k
        self.x = x
        self.y = y
        self.s = sign
        self.z = grade(y) + 0.26
        self.wall = surface("render", "c4b7a4", weather=True)
        self.brick = surface(
            "masonry", "968878", (0.236, 0.068, 0.003, 0.5, (1, 2)), True
        )
        self.rose = surface("granite", "b39791", (0.81, 0.61, 0.004, 0, (1, 2)), True)
        self.frame = mat("oxblood", "662835", 0.54)
        self.gl = [
            mat("pane", h, 0.385, metal=0.14)
            for h in ("3d494a", "566565", "465758", "687779", "313a3c")
        ]
        for m in self.gl:
            n = m.node_tree.nodes
            L = m.node_tree.links.new
            p = next(q for q in n if q.type == "BSDF_PRINCIPLED")
            im = n.new("ShaderNodeTexImage")
            im.image = D.images.load(str(samples / "glass.png"), check_existing=True)
            if not im.image.packed_file:
                im.image.pack()
            im.projection = "BOX"
            im.extension = "MIRROR"
            scale = n.new("ShaderNodeVectorMath")
            scale.operation = "SCALE"
            scale.inputs["Scale"].default_value = 0.43
            L(n.new("ShaderNodeNewGeometry").outputs[0], scale.inputs[0])
            L(scale.outputs[0], im.inputs[0])
            mix = n.new("ShaderNodeMixRGB")
            mix.inputs[0].default_value = 0.29
            mix.inputs[1].default_value = m.diffuse_color
            L(im.outputs[0], mix.inputs[2])
            L(mix.outputs[0], p.inputs[0])
        self.silt = mat("recess", "393533")
        self.masks = {}

    def pt(self, u, d, h):
        return self.x + d * self.s, self.y + u * self.s, self.z + h

    def box(self, u, d, h, w, t, height, m, wet=0):
        self.k.box(*self.pt(u, d, h), t, w, height, m)
        if wet:
            for i in range(8):
                self.masks[len(self.k.v) - 8 + i] = (
                    abs(wet) if (i >= 4) == (wet > 0) else 0
                )

    def rod(self, a, z, r, m):
        self.k.rod(self.pt(*a), self.pt(*z), r, m)

    def end(self, name):
        ob = self.k.flush(name, 0.006)
        if self.masks:
            col = ob.data.color_attributes.new(
                name="runoff", type="FLOAT_COLOR", domain="POINT"
            )
            for i, v in self.masks.items():
                col.data[i].color = (v, v, v, 1)
            self.masks = {}

    def plaque(self, key, u, d, h, w, height, circle=False):
        m = surface(key, "ccc3af")
        me = D.meshes.new(key)
        pts = (
            [
                (0.5 + 0.5 * cos(i * pi / 32), 0.5 + 0.5 * sin(i * pi / 32))
                for i in range(64)
            ]
            if circle
            else [(0, 0), (1, 0), (1, 1), (0, 1)]
        )
        me.from_pydata(
            [self.pt(u + w * (a - 0.5), d, h + height * (z - 0.5)) for a, z in pts],
            [],
            [tuple(range(len(pts)))],
        )
        uv = me.uv_layers.new()
        for loop in me.loops:
            uv.data[loop.index].uv = pts[loop.vertex_index]
        ob = D.objects.new("R2 · " + key, me)
        self.k.c.objects.link(ob)
        me.materials.append(m)

    def window(self, u, d, h, w, height, n=2, frame=None):
        B = self.box
        f = frame or self.frame
        B(u, d, h, w + 0.09, 0.07, height + 0.11, self.silt)
        for i in range(n):
            a = u + w * ((i + 0.5) / n - 0.5)
            B(a, d + 0.044, h, w / n - 0.038, 0.03, height - 0.04, r.choice(self.gl))
            if r.random() < 0.47:
                for j in range(r.randint(2, 5)):
                    B(
                        a - w / n / 2 + 0.077 + j * 0.052,
                        d + 0.061,
                        h - 0.115 * height,
                        0.049,
                        0.006,
                        height * 0.68,
                        r.choice(self.gl[1:4]),
                    )
        for i in range(n + 1):
            B(u + w * (i / n - 0.5), d + 0.09, h, 0.058, 0.085, height, f)
        for t in [-0.5, 0.24, 0.5]:
            B(u, d + 0.088, h + t * height, w, 0.09, 0.061, f)
        B(u, d + 0.11, h - 0.5 * height - 0.088, w + 0.21, 0.34, 0.125, self.wall, 0.85)

    def ac(self, u, d, h):
        B = self.box
        k = self.k
        for a in [-0.32, 0.32]:
            B(u + a, d + 0.24, h - 0.34, 0.038, 0.5, 0.055, k.ink)
            self.rod((u + a, d, h - 0.64), (u + a, d + 0.42, h - 0.35), 0.021, k.ink)
        B(u, d + 0.235, h, 0.91, 0.41, 0.6, k.ivory)
        self.rod((u - 0.095, d + 0.43, h), (u - 0.095, d + 0.45, h), 0.253, k.ink)
        for j in range(-10, 11):
            B(u - 0.095, d + 0.46, h + j * 0.023, 0.52, 0.025, 0.012, k.steel)
        self.rod(
            (u + 0.45, d + 0.25, h - 0.12),
            (u + 0.65, d + 0.1, h - 0.48),
            0.029,
            k.ivory,
        )
        self.rod(
            (u + 0.65, d + 0.1, h - 0.48), (u + 0.65, d + 0.1, h - 1.1), 0.024, k.ivory
        )

    def stair(self, u, d, z, w, count):
        for i in range(count):
            top = z - 0.15 * i
            self.box(u, d + i * 0.32, top - 0.45, w, 0.324, 0.9, self.k.gr)
            self.box(u, d + i * 0.32 + 0.14, top, w - 0.04, 0.041, 0.013, self.k.steel)

    def pipe(self, u, d, z, height):
        self.rod((u, d, z), (u, d, z + height), 0.063, self.k.ivory)
        for i in range(1, int(height), 3):
            self.box(u, d, z + i, 0.181, 0.169, 0.042, self.k.steel)


def west(k):
    f = Front(k, -162.6, 287.1, 1)
    B = f.box
    for j in range(-9, 10):
        u = j * 3.72
        if abs(j) < 2:
            continue
        B(u, -0.26, 7.05, 3.72, 0.89, 15.7, f.brick, 0.56)
        B(u, 0.233, 0.26, 3.72, 0.146, 1.86, f.wall, -1)
        for i in range(4):
            z = 2.24 + i * 3.63
            for a in [-0.67, 0.67]:
                f.window(u + a, 0.23, z, 1.12, 2.22, 1)
            B(u, 0.27, z - 1.23, 2.94, 0.49, 0.144, f.wall, 0.91)
            if i and r.random() < 0.28:
                for h in range(7):
                    B(u + 1.43, 0.44, z - 1.19 + h * 0.098, 0.88, 0.58, 0.069, k.ink)
        if j % 3 == 0:
            f.pipe(u - 1.64, 0.34, 0, 14.65)
    B(0, -0.2, 7.06, 11.18, 0.84, 15.7, f.wall, 0.4)
    for j in range(-4, 5):
        for z in [10.02, 13.36]:
            f.window(j * 1.19, 0.26, z, 0.96, 2.06, 1)
    B(0, 0.41, 15, 71.1, 1.38, 0.32, f.wall)
    f.end("West two paired lights and stone sills")
    cl = mat(
        "porcelain",
        "c6c5bf",
        tile=(0.88, 1.22, 0.004, 0, (1, 2)),
        tex="granite_tile_03",
    )
    for a in [-1, 1]:
        B(a * 3.49, 1.45, 4.31, 1.66, 2.44, 8.8, cl)
        B(a * 3.47, 2.76, 4.31, 0.065, 0.18, 8.74, cl)
        f.window(a * 1.85, 0.295, 6.1, 1.12, 2.26, 1)
        f.window(a * 1.82, 0.295, 1.88, 1.16, 3.1, 1)
    f.window(0, 0.3, 6.1, 1.91, 2.26)
    f.window(0, 0.3, 1.88, 2.2, 3.1)
    B(0, 1.58, 8.59, 8.68, 2.93, 1.07, cl)
    B(0, 1.77, 9.2, 9.38, 3.49, 0.21, f.wall, 0.86)
    B(0, 1.57, 0.07, 8.6, 2.98, 0.32, k.gr)
    f.stair(0, 3.22, 0.22, 8.64, 2)
    for key, u, z, w, h in [
        ("white", 3.84, 4.25, 0.54, 4.14),
        ("brass", 3.05, 4.12, 0.39, 3.02),
    ]:
        B(u, 2.72, z, w, 0.08, h, k.ivory)
        f.plaque(key, u, 2.763, z, w, h)
    f.plaque("west", -4.94, 0.24, 5.2, 0.84, 0.43)
    f.end("West two instrument science double height portico")


def centre(k):
    f = Front(k, -140.06, 318.94, -1)
    B = f.box
    wine = mat("wine stone", "91494a", tex="granite_tile_03")
    blue = mat("deep reveal", "53706c", tile=(0.63, 0.53, 0.003, 0, (1, 2)))
    for side in [-1, 1]:
        f.y = 318.94 if side == -1 else 380.7
        f.z = grade(f.y) + 0.26
        B(0, -0.21, 7.04, 17.42, 0.86, 15.7, f.wall, 0.32)
        for j in range(-2, 3):
            u = j * 3.32
            B(u - 1.6, 0.32, 7.51, 0.34, 0.45, 14.7, f.wall, 0.42)
            for i in range(3):
                if side == -1 and i == 0 and abs(j) < 2:
                    continue
                f.window(u, 0.25, 2.34 + i * 4.5, 1.92, 2.83)
            if j in (-2, 2):
                f.pipe(u + 1.39, 0.33, 0.05, 14.62)
        B(0, 0.28, 0.38, 17.45, 0.36, 1.27, f.wall, -0.93)
        B(0, 0.45, 14.65, 17.94, 1.23, 0.37, f.wall)
        if side == 1:
            B(0, 1.11, 3.48, 4.18, 2.12, 0.23, f.wall)
            f.window(0, 0.63, 1.57, 2.1, 3.06, 2, k.ink)
        f.end("Centre three west wing end " + str(side))
    f.y = 318.94
    f.z = grade(f.y) + 0.26
    for a in [-1, 1]:
        B(a * 3.83, 0.61, 2.21, 1.87, 0.13, 2.8, k.ink)
        for j in range(32):
            B(a * 3.83, 0.716, 0.89 + j * 0.085, 1.86, 0.125, 0.039, k.steel)
        B(a * 2.29, 1.04, 2.42, 0.86, 1.63, 5.1, wine)
        B(a * 1.46, 0.88, 1.95, 0.77, 1.15, 3.92, blue)
        B(a * 1.48, 1.51, 2.51, 0.18, 0.19, 0.52, k.ivory)
        B(a * 1.48, 1.56, 2.79, 0.23, 0.21, 0.06, k.ink)
    B(0, 0.8, 1.87, 2.37, 0.21, 3.69, f.silt)
    wood = mat("lacquered timber", "552a21", 0.51)
    f.plaque("passage", -0.51, 0.913, 1.48, 0.992, 2.76)
    for a in [0.51]:
        B(a, 0.96, 1.55, 0.992, 0.12, 2.96, wood)
        for z in [0.55, 1.23, 1.91, 2.59]:
            for u in [-0.209, 0.209]:
                B(a + u, 1.046, z, 0.365, 0.061, 0.576, f.silt)
        f.rod((a * 0.27, 1.128, 1.3), (a * 0.27, 1.128, 1.72), 0.025, k.steel)
    B(0, 1.12, 3.39, 3.66, 1.21, 0.68, blue)
    B(0, 1.49, 4.45, 4.25, 1.69, 1.5, wine)
    f.plaque("mba", 0, 2.34, 4.45, 4.24, 1.5)
    k.rod(f.pt(0, 2.27, 5.18), f.pt(0, 2.48, 5.18), 0.561, wine, 64)
    f.plaque("round", 0, 2.483, 5.18, 1.12, 1.12, True)
    f.plaque("centre", 5.03, 0.37, 7.01, 0.86, 0.44)
    f.plaque("directory", 1.73, 1.52, 1.86, 0.49, 1.43)
    f.ac(1.21, 0.45, 5.6)
    for j in range(5):
        for side in [-1, 1]:
            f.rod(
                (2.71 * side, 0.69, 4.47 + j * 0.057),
                (8.68 * side, 0.58, 4.08 + j * 0.093),
                0.016,
                k.ink,
            )
    B(0, 1.48, 0.022, 5.45, 2.77, 0.22, k.gr)
    f.stair(0, 3, 0.13, 5.45, 1)
    f.end("Centre three SMBA layered reveal and service grilles")
    # Return along south wall, local +X viewed from the south.
    g = Front(k, 0, 0, 1)
    g.z = f.z

    for j in range(19):
        u = 1.96 + 3.59 * j
        g.box(u, -0.17, 7, 3.6, 0.94, 15.6, g.wall, 0.43)
        g.box(u + 1.62, 0.43, 7, 0.37, 0.56, 15.65, g.wall, 0.4)
        for i in range(3):
            g.window(u, 0.34, 2.24 + 4.49 * i, 1.95, 2.74)
            if r.random() < 0.24:
                g.ac(u - 1.13, 0.41, 1.23 + 4.49 * i)
    g.end("Centre three south lawn elevation")
    from mathutils import Matrix

    k.c.objects[-1].data.transform(
        Matrix.Translation((-140, 310.05, 0)) @ Matrix.Rotation(-pi / 2, 4, "Z")
    )


def hall(k):
    f = Front(k, -135.5, 351.16, -1)
    B = f.box
    leaf = mat("roof planting", "657241", tex="grass_ground")
    tile = mat(
        "buff tessera",
        "bda384",
        tile=(0.081, 0.16, 0.004, 0, (1, 2)),
        tex="concrete_pavement_02",
    )
    # Slab, hall and green roof. Both flights face the avenue.
    B(0, -19.06, 1.16, 22.55, 38.2, 3.9, f.wall, -0.7)
    B(0, -20.13, 5.28, 22.5, 36.03, 4.44, f.wall)
    B(0, -18.94, 7.57, 22.85, 39.17, 0.49, k.gr)
    B(0, -19, 7.84, 22.28, 38.6, 0.11, leaf)
    B(0, 0.64, 7.01, 22.84, 0.21, 1.86, tile)
    B(0, 0.67, 6.05, 22.85, 0.21, 0.12, f.frame)
    B(0, -0.97, 3, 22.55, 2.46, 0.26, k.gr)
    for i in range(-8, 9):
        f.window(i * 1.282, -1.94, 4.69, 1.23, 3.15, 2, f.frame)
        if abs(i) in [5, 6, 7]:
            f.window(i * 1.282, -1.75, 4.48, 1.19, 2.65, 2, k.steel)
    tread = surface("step", "76706c", weather=True)
    for a in [-1, 1]:
        for u in [5.68, 9.67]:
            B(u * a, -1.44, 4.59, 0.35, 0.93, 3.07, f.frame)
        for j in range(20):
            z = 3.11 - 0.15 * j
            for i in range(5):
                B(
                    a * 7.62 + (i - 2) * 1.114,
                    0.365 + 0.32 * j,
                    z - 0.37,
                    1.11,
                    0.32,
                    0.74,
                    tread,
                    -0.74,
                )
            B(a * 7.62, 0.51 + 0.32 * j, z - 0.015, 5.56, 0.042, 0.035, k.gr)
        for u in [4.71, 10.54]:
            B(u * a, 3.4, 1.6, 0.255, 6.41, 3.63, f.wall, 0.42)
            for v in k.v[-4:]:
                v.z += (v.x - f.x + 0.195) * 0.467
        for j in range(10):
            B(
                a * 2.28,
                0.51 + j * 0.64,
                1.5 - j * 0.15,
                4.56,
                0.64,
                3.2 - 0.3 * j,
                leaf,
            )
            for v in k.v[-4:]:
                v.z += (v.x - f.x + 0.51 + j * 0.64) * 0.46875
            for i in range(105):
                u = r.uniform(0.1, 4.46) * a
                d = 0.51 + j * 0.64 + r.uniform(-0.32, 0.32)
                h = 3.1 - (d - 0.51) * 0.46875
                q = V(f.pt(u, d, h))
                for jleaf in range(6):
                    v = V((r.uniform(-0.14, 0.14), r.uniform(-0.13, 0.13), 0.15))
                    w = V((v.y, -v.x, r.uniform(-0.08, 0.08)))
                    k.emit([q - v, q + w, q + v, q - w], [(0, 1, 2, 3)], leaf)
    B(0, 8.19, -0.11, 22.55, 4.03, 0.295, k.gr)
    f.end("1300 twin flights transoms and planted roof")


def strength(k):
    f = Front(k, -163.72, 212, 1)
    B = f.box
    green = mat("glass curtain", "476f68", 0.39, metal=0.16)
    for j in range(-5, 6):
        u = j * 3
        B(u, -0.2, 6.98, 3, 0.82, 15.34, f.wall, 0.63)
        if abs(j) < 2:
            continue
        f.window(u, 0.27, 1.86, 1.57, 1.87, 2, k.ivory)
        f.ac(u - 0.83, 0.39, 3.01 if j % 2 else 1.16)
        f.pipe(u + 1.22, 0.37, 0.09, 12.68)
        for i in range(4):
            B(u + i * 0.75 - 1.12, 0.63, 9.54, 0.174, 0.9, 10.04, k.ivory, 0.72)
        for jz in [5, 8.6, 12.2]:
            f.window(u, 0.264, jz, 2.14, 2.15, 2, k.ivory)
    B(0, 0.82, 0.026, 10.9, 3.74, 0.29, k.gr)
    for j in range(-4, 5):
        for i in range(4):
            B(j * 1.06, 1.22, 1.57 + i * 3.1, 1.05, 0.155, 3.079, green)
            B(j * 1.06 - 0.52, 1.318, 1.57 + i * 3.1, 0.031, 0.078, 3.1, k.ink)
    for a in [-1, 1]:
        B(a * 2.46, 1.53, 2.31, 0.69, 0.92, 4.72, f.rose)
        B(a * 3.77, 1.36, 0.62, 1.9, 0.27, 1.26, f.rose, -0.83)
        f.rod((a * 0.16, 1.62, 1.11), (a * 0.16, 1.62, 2.21), 0.036, k.steel)
    B(0, 1.56, 3.68, 4.27, 0.59, 0.87, k.steel)
    for i in [-1, 0, 1]:
        B(i * 1.08, 1.42, 1.71, 0.044, 0.11, 3.05, k.steel)
    f.plaque("foyer", 0, 1.305, 1.75, 4.22, 3.04)
    for a in [-1, 1]:
        f.plaque("canopy", a * 3.77, 1.312, 3.05, 1.9, 3.64)
        for v in [1.13, 2.21]:
            f.rod((a * 0.16, 1.31, v), (a * 0.16, 1.62, v), 0.023, k.steel)
    f.plaque("centre-signs", 0, 1.86, 3.68, 4.25, 0.84)
    f.plaque("materials", 2.46, 1.995, 2.35, 0.389, 3.22)
    f.end("Materials glass lobby cantilevered fins and condensers")
    # Southern approach. Fountain garden side kept open.
    from mathutils import Matrix

    g = Front(k, 0, 0, 1)
    g.z = grade(195) + 0.2
    for i in range(7):
        u = -2.58 - i * 4.83
        g.box(u, -0.42, 6.88, 4.835, 1.24, 15.46, g.wall, 0.46)
        g.box(u + 2.19, 0.51, 7.87, 0.28, 0.83, 13.8, g.wall, 0.78)
        g.window(u, 0.21, 1.85, 1.47, 1.85, 2, k.ivory)
        g.ac(u + 1.51, 0.26, 2.15)
        for j in range(3):
            g.window(u, 0.27, 5.28 + j * 3.36, 1.34, 1.9)
    g.box(-17, 0.28, 14.85, 34, 1.17, 0.47, g.wall, 0.72)
    g.end("Strength southern return")
    k.c.objects[-1].data.transform(
        Matrix.Translation((-163.72, 194.76, 0)) @ Matrix.Rotation(-pi / 2, 4, "Z")
    )
    # Recessed street-side planting between the walk and lawn.
    leaves = [mat("hedge", h) for h in ("485633", "68754a", "384c25", "657236")]
    for j in range(45):
        y = 141 + j
        k.box(-163.09, y, grade(y) + 0.094, 1.22, 0.996, 0.26, k.gr)
        for i in range(96):
            q = V(
                (
                    -163.09 + r.uniform(-0.51, 0.51),
                    y + r.uniform(-0.51, 0.51),
                    grade(y) + r.uniform(0.36, 0.77),
                )
            )
            for leaf in range(3):
                v = V(
                    (
                        r.uniform(-0.11, 0.11),
                        r.uniform(-0.11, 0.11),
                        r.uniform(0.035, 0.15),
                    )
                )
                w = V((v.y, -v.x, r.uniform(-0.048, 0.048)))
                k.emit([q - v, q + w, q + v, q - w], [(0, 1, 2, 3)], r.choice(leaves))
    k.flush("West garden edge", 0)


def shops(k):
    f = Front(k, -171.24, -119, 1)
    B = f.box
    grey = mat(
        "grey tile",
        "867f79",
        tile=(0.108, 0.051, 0.002, 0.5, (1, 2)),
        tex="concrete_pavement_02",
    )
    for j in range(-3, 4):
        u = j * 3.61
        B(u, -0.24, 7.45, 3.61, 0.94, 17.78, grey, -0.67)
        for i in range(4):
            z = 5.9 + i * 3
            f.window(u, 0.28, z, 3.25, 2.46, 3, k.ink)
            B(u, 0.56, z - 1.41, 3.64, 0.99, 0.39, f.wall, 0.97)
            if i == 2 and j not in [1, -2]:
                f.ac(u - 0.54, 0.61, z - 1)
        B(u - 1.72, 0.59, 10.05, 0.37, 1.1, 12.36, f.wall, 0.8)
        B(u - 1.73, 0.68, 2.06, 0.35, 1.25, 4.03, k.ivory)
        f.window(u, 0.295, 2.56, 3.12, 2.93, 3, k.steel)
    B(0, 2.62, -0.37, 25.48, 5.1, 1.16, k.gr)
    B(0, 1.07, 1, 25.48, 2.32, 0.3, k.gr)
    f.stair(0, 2.34, 1.15, 25.5, 7)
    B(0, 1.31, 4.07, 25.47, 0.51, 1.51, grey)
    f.plaque("shop", -4.6, 1.569, 4.07, 12.22, 1.5)
    f.plaque("store-end", 5.88, 1.569, 4.07, 8.69, 1.5)
    for i in range(27):
        B(i - 13, 6.65, grade(f.y + i - 13) - f.z - 0.19, 1, 4.51, 0.43, k.gr)
        for v in k.v[-4:]:
            v.z += grade(v.y) - grade(f.y + i - 13)
    for j in range(25):
        y = -131 + j
        z = grade(y)
        k.box(-163.21, y, z + 0.24, 1.56, 1, 0.63, grey)
        k.box(-163.21, y, z + 0.56, 1.59, 1, 0.045, k.gr)
        k.box(-163.21, y, z + 0.59, 1.36, 0.998, 0.052, mat_leaf)
        for i in range(95):
            q = V(
                (
                    -163.21 + r.uniform(-0.61, 0.61),
                    y + r.uniform(-0.5, 0.5),
                    z + r.uniform(0.63, 0.88),
                )
            )
            u = V((0.087, 0.04, r.uniform(-0.14, 0.14)))
            v = V((-0.048, 0.091, r.uniform(-0.08, 0.08)))
            k.emit([q - u, q - v, q + u, q + v], [(0, 1, 2, 3)], mat_leaf)
    f.end("Mall open arcade grille bands and planter")


def art(k):
    f = Front(k, -172.71, -10.6, 1)
    B = f.box
    for j in range(-4, 5):
        u = j * 4.03
        B(u, -0.24, 4.46, 4.031, 1, 10.56, f.brick, 0.68)
        B(u, 0.34, 0.46, 4.04, 0.39, 1.39, f.brick, -1)
        f.window(u, 0.31, 3.58, 2.03, 4.69)
        f.window(u, 0.31, 8.32, 2.04, 1.28)
        B(u, 0.51, 9.69, 4.03, 0.85, 0.22, f.wall, 0.85)
    # Only the unobscured pieces are projected.
    for u, key in [
        (-10.04, None),
        (-2.02, "panel-mid"),
        (6.05, "panel-left"),
        (14.1, "panel"),
    ]:
        B(u, 0.51, 4.92, 1.92, 0.33, 6.84, k.gr)
        if key:
            f.plaque(key, u, 0.68, 4.92, 1.89, 6.81)
    f.end("Art court high sashes and relief beds")


def teaching(k):
    f = Front(k, -136.43, 48, -1)
    B = f.box
    warm = mat(
        "fired tile",
        "b4816d",
        tile=(0.1, 0.05, 0.003, 0.5, (1, 2)),
        tex="concrete_pavement_02",
    )
    louver = mat("sun shields", "91705d", tex="concrete_pavement_02")
    for j in range(-9, 10):
        u = j * 4.16
        B(u, -0.27, 9.43, 4.16, 1.8, 21.09, warm, -0.65)
        for i in range(5):
            h = 2.36 + 3.63 * i
            f.window(u, 0.69, h, 4.02, 1.84, 5, k.ink)
            if 4 <= j <= 8 and i > 0:
                for slat in range(9):
                    B(u - 1.84 + slat * 0.458, 1.23, h, 0.44, 0.273, 2.16, louver, 0.63)
        if j % 4 == 0:
            f.pipe(u - 1.98, 1.12, 0.32, 18.7)
    B(0, 1, 19.68, 79.1, 1.17, 0.37, f.wall, 0.8)
    f.end("Ribbon windows and projecting sun screens")


def entrance(k):
    global mat_leaf
    mat_leaf = mat("bed", "6c7843", tex="leafy_grass")
    shops(k)
    f = Front(k, -152.18, -174.62, -1)
    for j in range(-2, 3):
        u = j * 2.97
        f.box(u, -0.18, 5.5, 2.97, 0.78, 11.8, f.brick, 0.59)
        for z in (3.96, 8.62):
            f.window(u, 0.23, z, 1.59, 3.07, 3)
        f.box(u, 0.26, 6.28, 1.62, 0.15, 1.47, f.wall, 0.79)
    gas = mat("ochre service", "ac794a", 0.65)
    f.rod((-6.66, 0.53, 0), (-6.66, 0.53, 5.18), 0.066, gas)
    f.rod((-6.66, 0.53, 5.18), (-7.5, 0.53, 5.18), 0.066, gas)
    f.rod((-7.5, 0.53, 5.18), (-7.5, -0.76, 5.18), 0.066, gas)
    f.end("Pengkang west corner and gas return")


parts = {
    "wutong-shops": entrance,
    "art-court": art,
    "teaching-west": teaching,
    "strength-east": strength,
    "west-two": west,
    "centre-three": centre,
    "centre-hall": hall,
}
