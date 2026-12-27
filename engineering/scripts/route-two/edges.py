"""Ground contact and circulation details from 0127, at the elevations of the existing model."""

from fabric import D, pi, r


def streetscape(k, zones, grade, lane, road, stone):
    # Short branches at breaks in the verges; keep older transverse roads visible beyond the junction.
    for a, z in [
        (-70, -61),
        (0, 6),
        (90, 102),
        (188, 194),
        (235, 245),
        (275, 282),
        (302, 309),
        (387, 395),
    ]:
        for x in [-160.67, -147.33]:
            lane(x, 4.34, a, z, 0.145, road)
    for a, z in [
        (-143, -101),
        (-51, -5),
        (12, 78),
        (108, 183),
        (200, 232),
        (250, 273),
        (315, 381),
    ]:
        for side in (-1, 1):
            for j in range(a, z, 8):
                y = j + 0.5
                x = -154 + side * 4.21
                k.box(x, y, grade(y) + 0.143, 0.34, 0.62, 0.027, k.ink)
                for q in range(10):
                    k.box(
                        x,
                        y - 0.269 + q * 0.06,
                        grade(y) + 0.163,
                        0.32,
                        0.024,
                        0.016,
                        k.steel,
                    )
    k.flush("cross streets and inlet gratings", 0.002)
    with D.libraries.load(str(zones / "wenzhi-street.blend"), link=False) as (src, dst):
        dst.objects = [
            next(n for n in src.objects if key in n) for key in ["蓝白共享单车", "mint"]
        ]
    for x, y, count in [
        (-165, -129, 6),
        (-165, -110, 4),
        (-143.76, 311, 7),
        (-144.16, 323, 6),
        (-160.8, 291, 4),
    ]:
        for j in range(count):
            ob = D.objects.new("R2 parked cycles", r.choice(dst.objects).data)
            k.c.objects.link(ob)
            yy = y + j * 0.78 + r.uniform(-0.065, 0.065)
            ob.location = (
                x + r.uniform(-0.16, 0.16),
                yy,
                grade(yy) + (0.26 if x < -145 and x > -163 else 0.09),
            )
            ob.rotation_euler.z = r.choice([0, pi]) + r.uniform(-0.23, 0.23)
    lane(-143.78, 3.1, 309, 330, 0.095, stone)
    # Longitudinal abrasion stays within the wheel tracks and running lane.
    for m, offset, bands in [
        (road, -154, [1.03, 3.08]),
        (next(m for m in D.materials if m.name.endswith("track")), -161.12, [0]),
    ]:
        n = m.node_tree.nodes
        L = m.node_tree.links.new
        p = next(q for q in n if q.type == "BSDF_PRINCIPLED")

        def mathnode(op, a, b):
            v = n.new("ShaderNodeMath")
            v.operation = op
            for i, t in enumerate([a, b]):
                if isinstance(t, bpy.types.NodeSocket):
                    L(t, v.inputs[i])
                else:
                    v.inputs[i].default_value = t
            return v.outputs[0]

        import bpy

        coord = n.new("ShaderNodeNewGeometry").outputs[0]
        sep = n.new("ShaderNodeSeparateXYZ")
        L(coord, sep.inputs[0])
        x = mathnode("ABSOLUTE", mathnode("SUBTRACT", sep.outputs[0], offset), 0)
        ds = [mathnode("ABSOLUTE", mathnode("SUBTRACT", x, c), 0) for c in bands]
        noise = n.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 1.25
        L(coord, noise.inputs[0])
        mask = mathnode(
            "MULTIPLY",
            noise.outputs[0],
            mathnode(
                "MAXIMUM",
                0,
                mathnode(
                    "SUBTRACT",
                    1,
                    mathnode("MULTIPLY", mathnode("MINIMUM", ds[0], ds[-1]), 2.36),
                ),
            ),
        )
        L(
            mathnode(
                "SUBTRACT",
                p.inputs["Roughness"].links[0].from_socket,
                mathnode("MULTIPLY", mask, 0.18),
            ),
            p.inputs["Roughness"],
        )
        mix = n.new("ShaderNodeMixRGB")
        mix.blend_type = "MIX"
        L(mathnode("MULTIPLY", mask, 0.16), mix.inputs[0])
        L(p.inputs[0].links[0].from_socket, mix.inputs[1])
        mix.inputs[2].default_value = (0.31, 0.28, 0.21, 1)
        L(mix.outputs[0], p.inputs[0])
    # Road name plate on the west path; sign lettering is taken from the local walking footage.
    from fronts import Front

    f = Front(k, -159.55, -117, -1)
    f.box(0, 0, 1.31, 0.36, 0.28, 2.62, k.ink)
    f.plaque("way", 0, 0.145, 1.38, 0.35, 2.39)
    f.end("Wutong wayfinding")
    from mathutils import Matrix

    for ob in list(k.c.objects)[-2:]:
        ob.data.transform(
            Matrix.Translation((f.x, f.y, 0))
            @ Matrix.Rotation(pi / 2, 4, "Z")
            @ Matrix.Translation((-f.x, -f.y, 0))
        )
