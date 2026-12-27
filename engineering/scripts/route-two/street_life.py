"""0127 local street details. Vehicles are layout estimates, not historical identifiers."""

from fabric import D, V, cos, mat, pi, r, sin
from fronts import grade


def build(k, zones):
    with D.libraries.load(str(zones / "wenzhi-street.blend"), link=False) as (src, dst):
        dst.objects = ["R1 · B4 · 蓝白共享单车", "R1 · S4 · mint", "R1 · C4 estate"]
    bike, scooter, car = [o.data for o in dst.objects]
    variants = []
    for color in ["e7e7e1", "2d343b", "6b787e", "c47335"]:
        me = car.copy()
        me.materials[8] = mat("enamel " + color, color, 0.365, metal=0.23)
        variants.append(me)
    yellow = bike.copy()
    yellow.materials[1] = mat("yellow frame", "ddaa2e", 0.52)

    def place(me, x, y, a, h, scale=1):
        ob = D.objects.new("R2 · " + me.name, me)
        k.c.objects.link(ob)
        ob.scale = (scale,) * 3
        ob.rotation_euler.z = a
        ob.location = (x, y, h - min(v.co.z for v in me.vertices) * scale)
        return ob

    # Keep the center lane and the foot of each staircase clear.
    for x, records in [
        (
            -157.05,
            [
                (-54, 1),
                (-38, 0),
                (64, 0),
                (123, 1),
                (166, 1),
                (258, 2),
                (293, 0),
                (326, 1),
                (354, 3),
                (362, 1),
                (378, 2),
                (387, 1),
            ],
        ),
        (
            -150.95,
            [
                (-34, 2),
                (47, 0),
                (62, 1),
                (138, 1),
                (174, 0),
                (261, 0),
                (275, 2),
                (335, 1),
                (383, 0),
            ],
        ),
    ]:
        for y, i in records:
            ob = place(
                variants[i],
                x + r.uniform(-0.13, 0.13),
                y,
                (pi if x < -154 else 0) + r.uniform(-0.035, 0.035),
                grade(y) + 0.151,
                r.uniform(0.91, 1.01),
            )
            ob.rotation_euler.x = 0.0125 if x < -154 else -0.0125
    place(variants[2], -136.5, -3.7, pi * 0.49, grade(-3.7) + 0.11, 0.94)
    for x, y, n, h in [
        (-146.5, -38, 10, 0.26),
        (-146.62, 14, 6, 0.26),
        (-146.4, 68, 7, 0.26),
        (-146.4, 141, 5, 0.26),
        (-146.42, 310, 9, 0.26),
        (-146.5, 324, 6, 0.26),
        (-146.7, 376, 9, 0.26),
        (-146.4, 396, 7, 0.26),
        (-161.14, 333, 4, 0.26),
    ]:
        for j in range(n):
            yy = y + j * 0.843
            place(
                r.choice([bike, bike, scooter, yellow]),
                x + r.uniform(-0.12, 0.12),
                yy,
                pi / 2 + r.uniform(-0.19, 0.19) + r.choice([0, pi]),
                grade(yy) + h,
                r.uniform(0.93, 1.03),
            )
    for x in [-107.71, -102.82]:
        for j in range(7):
            y = 395 + j * 1.16
            place(
                r.choice([bike, bike, yellow, scooter]),
                x,
                y,
                r.uniform(-0.3, 0.3),
                grade(y) + 0.02,
            )
    # Red hydrant and two slatted benches on the east side, 98–101 s.
    red = mat("hydrant", "ab2921", 0.54, metal=0.22)
    wood = mat("slats", "734936", tex="concrete_pavement_02")
    x = -148.18
    y = -29.74
    z = grade(y) + 0.259
    for low, hi, rad in [
        (0, 0.12, 0.18),
        (0.1, 0.52, 0.116),
        (0.49, 0.56, 0.157),
        (0.55, 0.67, 0.113),
        (0.67, 0.72, 0.081),
    ]:
        k.rod((x, y, z + low), (x, y, z + hi), rad, red, 24)
    k.rod((x, y - 0.21, z + 0.4), (x, y + 0.21, z + 0.4), 0.071, red, 18)
    for yy in [-34.2, -23.7]:
        z = grade(yy) + 0.256
        for a in [-0.74, 0.74]:
            for d in [-0.18, 0.18]:
                k.rod(
                    (-146.71 + d, yy + a, z - 0.04),
                    (-146.71 + d, yy + a, z + 0.46),
                    0.032,
                    k.ink,
                )
            k.rod(
                (-146.53, yy + a, z + 0.38), (-146.44, yy + a, z + 0.92), 0.026, k.ink
            )
        for j in range(5):
            k.box(-146.91 + j * 0.1, yy, z + 0.46, 0.085, 2.21, 0.052, wood)
        for j in range(3):
            k.box(
                -146.56 + j * 0.033, yy, z + 0.63 + 0.116 * j, 0.054, 2.21, 0.101, wood
            )
    k.flush("Benches and fire hydrant")
    bronze = mat("brown polymer coated steel", "65453c", 0.55, metal=0.27)
    for yy in [54.7, -49.4]:
        x = -159.53
        z = grade(yy) + 0.27
        for sign in (-1, 1):
            y = yy + sign * 0.332
            k.box(x, y, z + 0.344, 0.465, 0.612, 0.69, bronze)
            k.box(x, y, z + 0.814, 0.33, 0.57, 0.25, k.ink)
            for side in [-1, 1]:
                k.box(x, y + 0.295 * side, z + 0.795, 0.468, 0.046, 0.306, bronze)
            k.box(x, y, z + 0.967, 0.481, 0.632, 0.067, bronze)
            k.box(x - 0.228, y, z + 0.691, 0.037, 0.56, 0.028, k.steel)
        k.box(x, yy, z + 0.511, 0.506, 0.092, 1.034, k.steel)
        k.box(x, yy, z + 0.029, 0.512, 1.291, 0.061, k.ink)
    k.flush("Separated bins and brushed rims", 0.015)
    # 36-39 s. Preserve open circulation to the north of the three parasols.
    fabric = mat("awning canvas", "b83b4f", 0.88)
    for i in range(3):
        x = -165.99
        y = -127.3 + i * 3.45
        z = grade(y) + 0.16
        k.rod((x, y, z - 0.22), (x, y, z + 2.72), 0.029, k.steel)
        k.rod((x, y, z - 0.1), (x, y, z + 0.04), 0.32, k.ink, 20)
        for j in range(10):
            a = j * pi / 5

            def p(a, d, h):
                return (x + cos(a) * d, y + sin(a) * d, z + h)

            k.rod(p(a, 0, 2.62), p(a, 1.52, 2.08), 0.012, k.ivory)
            for d, e, h, g in [
                (0.02, 0.66, 2.72, 2.58),
                (0.66, 1.53, 2.58, 2.085),
                (1.53, 1.53, 2.085, 1.91),
            ]:
                k.emit(
                    [p(a, d, h), p(a, e, g), p(a + pi / 5, e, g), p(a + pi / 5, d, h)],
                    [(0, 1, 2, 3)],
                    fabric,
                )
        k.rod((x, y, z + 0.71), (x, y, z + 0.768), 0.694, red, 36)
    k.flush("Shop parasols and courtyard tables", 0)
    # 19 s paved return around the rounded garden end.
    pave = mat(
        "approach",
        "9c948a",
        tile=(0.24, 0.125, 0.004, 0.5, (0, 1)),
        tex="concrete_pavement_02",
    )
    for j in range(9):
        y = -140 + j
        k.box(-166.81, y, grade(y) - 0.032, 8.48, 1, 0.335, pave)
        for v in k.v[-8:]:
            v.z += grade(v.y) - grade(y)
    for j in range(20):
        a = pi + (j + 0.5) * pi / 20
        x = -163.21 + 0.71 * cos(a)
        y = -131.5 + 0.71 * sin(a)
        k.box(x, y, grade(y) + 0.27, 0.131, 0.113, 0.623, k.gr, a)
    k.rod(
        (-163.21, -131.5, grade(-131.5)),
        (-163.21, -131.5, grade(-131.5) + 0.56),
        0.69,
        pave,
        36,
    )
    k.box(-171.31, -131.87, grade(-131.87) + 0.09, 2.42, 0.75, 1.46, k.gr)
    k.flush("Paved return at the south end")
    # Soil, lawn and edge understory. Place plants only in observed beds.
    blades = [mat("understory", c) for c in ("495d33", "636e37", "7c853b", "34472b")]
    for x1, x2, y1, y2, count in [
        (-171.8, -163.06, -28, 7, 16500),
        (-143.5, -119, 293, 302, 7500),
        (-139, -110, 391, 406, 7200),
        (-184, -163.7, 141, 181, 10300),
    ]:
        for j in range(count):
            x = r.uniform(x1, x2)
            y = r.uniform(y1, y2)
            p = V((x, y, grade(y) - 0.024))
            if (
                -170 < x < -166
                and min(abs(y - a) for a in [-25.2, -19.16, -6.42, 0.54]) < 0.91
            ):
                continue
            h = r.uniform(0.083, 0.199)
            for length in range(3):
                a = r.random() * pi
                d = V((sin(a), cos(a), 0))
                u = V((cos(a), -sin(a), 0))
                q = p + u * r.uniform(-0.064, 0.064)
                k.emit(
                    [
                        q - d * 0.014,
                        q + d * 0.014,
                        q + u * r.uniform(-0.076, 0.076) + V((0, 0, h)),
                    ],
                    [(0, 1, 2)],
                    r.choice(blades),
                )
        k.flush("Lawn margins", 0)
