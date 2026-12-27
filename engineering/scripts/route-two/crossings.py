"""0127 at 98-135 and 163-213. Yifu Engineering to Teaching Two, west frontage."""

from math import cos, pi, sin

from fabric import mat, r
from fronts import Front, grade


def build(k):
    f = Front(k, -137.55, -29, -1)
    B = f.box
    tile = mat(
        "salmon headers",
        "c38873",
        tile=(0.095, 0.047, 0.002, 0.5, (1, 2)),
        tex="concrete_pavement_02",
    )
    course = mat("belt", "94594d", tile=(0.095, 0.047, 0.002, 0.5, (1, 2)))
    aqua = mat("laminated glass", "588e83", 0.32, metal=0.09)
    frame = mat("oxidised aluminium", "425d58", 0.51)
    for j in range(-4, 5):
        u = j * 3.84
        B(u, -0.18, 9.78, 3.84, 0.98, 21.02, tile)
        for i in range(5):
            z = 4.17 + i * 3.37
            B(u, 0.354, z, 3.84, 0.127, 0.37, course)
            B(u, 0.319, z - 0.44, 3.84, 0.016, 0.55, f.wall, 0.68)
            if i > 0:
                f.window(u, 0.38, z + 0.99, 2.05 if j < 4 else 1.02, 1.33, 2, k.ivory)
                if j % 3 != i % 3:
                    f.ac(u + 0.85, 0.42, z + 0.37)
        if j in (-4, 0, 4):
            f.pipe(u - 1.54, 0.52, 0.2, 19.47)
    B(0, 0.58, 20.13, 34.72, 0.66, 0.26, course)
    # Selection excludes bystanders; wall ends left unprojected where not legible.
    for j in range(14):
        B((j - 6.5) * 1.92, 1.7, 1.8, 1.91, 0.53, 3.64, k.ink, -0.66)
        B((j - 6.5) * 1.92, 1.68, 0.28, 1.92, 0.75, 0.52, k.gr)
    f.plaque("east-a", -6.72, 1.97, 2.39, 8.87, 2.41)
    f.plaque("east-b", 4.11, 1.97, 2.15, 10.16, 2.91)
    f.end("Engineering west tiled courses and long relief fragments")
    # Tangent returns at the north-west stair, not a complete cylindrical tower.
    cx, cy = -136.84, -11.8
    for i in range(6):
        z = 1.05 + 3.38 * i
        for j in range(24):
            a = (j + 0.5) * pi / 48

            def arc(radius, h, w, d, height, m):
                k.box(
                    cx - radius * cos(a), cy + radius * sin(a), h, w, d, height, m, -a
                )

            arc(3.12, z + 0.78, 0.49, 0.214, 1.61, tile)
            arc(3.23, z + 1.59, 0.16, 0.217, 0.083, course)
            arc(3.14, z + 2.45, 0.156, 0.209, 1.72, r.choice(f.gl[1:4]))
            if j % 3 == 0:
                arc(3.26, z + 2.46, 0.14, 0.038, 1.77, frame)
            arc(3.254, z + 2.96, 0.049, 0.231, 0.044, frame)
        # Quarter sector at each sill. A full disk would protrude through the return.
        verts = [(cx, cy, z)] + [
            (cx - 3.16 * cos(a * pi / 48), cy + 3.16 * sin(a * pi / 48), z)
            for a in range(25)
        ]
        k.emit(verts, [(0, i + 1, i) for i in range(1, 25)], course)
        k.box(cx - 1.55, cy - 0.16, z + 1.69, 3.1, 0.32, 3.38, tile)
        k.box(cx + 0.11, cy + 1.52, z + 1.69, 0.23, 3.04, 3.38, tile)
    k.box(-138.9, -13.68, 3.98, 3.98, 6.03, 0.39, tile)
    for j in range(6):
        k.box(
            -140.08 - 0.31 * j,
            -13.71,
            0.77 - j * 0.073,
            0.35,
            6.02,
            1.26 - 0.146 * j,
            k.gr,
        )
    for j in range(5):
        k.box(-138.27, -15.94 + j * 1.08, 2.45, 0.23, 1.018, 2.94, f.gl[j])
    k.flush("Engineering arc spandrels casements and landing")
    # Clear span between OSM returns, the exact setback is still an estimate.
    x = -128.54
    for d in [-1, 1]:
        for y in [-7.42, 7.14]:
            k.rod((x + 1.34 * d, y, grade(y)), (x + 1.34 * d, y, 5.56), 0.341, tile, 20)
            k.box(x + 1.34 * d, y, 5.45, 0.99, 1.03, 0.46, tile)
    for y in [-8.45, 8.46]:
        k.box(x, y, 5.6, 4.2, 1.17, 0.62, tile)
    k.box(x, -0.28, 5.84, 4.12, 17.75, 0.5, tile)
    k.box(x, -0.28, 8.86, 4.1, 17.75, 0.165, frame)
    for side in [-1, 1]:
        xx = x + 1.95 * side
        for i in range(16):
            y = -8.55 + (i + 0.5) * 1.043
            k.box(xx, y, 7.43, 0.071, 1.035, 2.68, aqua)
            k.box(xx + 0.06 * side, y - 0.52, 7.43, 0.095, 0.048, 2.78, frame)
            if i in (3, 10, 14):
                k.box(xx + 0.135 * side, y, 8.12, 0.19, 0.93, 0.74, frame)
        for z in [6.13, 6.78, 7.75, 8.72]:
            k.box(xx + side * 0.063, -0.21, z, 0.104, 16.81, 0.056, frame)
    # Green panes are different from the masonry behind them.
    for j in range(8):
        y = -7.53 + j * 2.08
        k.box(x - 2.05, y, 7.82, 0.08, 2.06, 0.036, frame)
        k.box(x - 2.05, y, 6.87, 0.08, 0.027, 1.59, frame)
    for y in [-7.56, 6.94]:
        k.box(-125.42, y, 5.76, 5.78, 2.56, 0.38, tile)
        k.rod((-122.83, y, grade(y)), (-122.83, y, 5.62), 0.26, tile, 18)
    k.flush("Crossing mullions operable lights and support pairs")
    # Approach and inner wall visible to northbound pedestrians.
    asphalt = mat("forecourt", "878782", tex="asphalt_02")
    for j in range(15):
        y = -7 + j
        k.box(-134.1, y, grade(y) - 0.053, 22.39, 1, 0.32, asphalt)
        for v in k.v[-8:]:
            v.z += grade(v.y) - grade(y)
    k.flush("Passage across the forecourt", 0)
    g = Front(k, -137.16, 29, -1)
    for j in range(4):
        u = -2.19 + j * 1.07
        g.box(u, 1.05, 9.12, 0.147, 0.16, 18.31, k.ink)
        for i in range(4):
            h = 5.91 + 3.63 * i
            g.rod((u, 0.18, h + 0.42), (u, 1.22, h - 0.57), 0.045, k.ink)
            g.box(u, 1.18, h, 0.087, 0.096, 2.61, k.ink)
    for i in range(1, 5):
        h = 2.36 + i * 3.63
        for j in range(5):
            u = 1.96 + j * 4.16
            for z in [h - 1, h + 0.05, h + 1]:
                g.box(u, 1.04, z, 4.15, 0.12, 0.078, k.ink)
            for u1 in [-2, -1, 0, 1, 2]:
                g.box(u + u1, 1.046, h, 0.051, 0.087, 2.12, k.ink)
        g.ac(-2.46, 1.14, h)
    g.end("Screen cleats and exposed service riser")
    g = Front(k, -137.17, 80.83, -1)
    g.box(0, 0.45, 9.33, 12.94, 1.39, 21.35, tile)
    for i in range(4):
        h = 5.62 + i * 3.85
        g.window(-1.83, 1.29, h, 7.86, 2.02, 12, k.ivory)
        for j in range(14):
            g.box(-5.79 + j * 0.61, 1.66, h, 0.063, 0.53, 2.39, k.ivory)
        g.box(-1.84, 1.57, h - 1.24, 8.36, 0.99, 0.264, course, 0.94)
    for a in [-1, 1]:
        g.box(a * 4.46, 2.37, 2.45, 0.52, 0.63, 4.99, tile)
    g.box(0, 1.98, 4.84, 13.26, 4.03, 0.26, k.ink)
    g.window(-1.31, 1.32, 2.56, 6.41, 3.12, 5, k.ivory)
    g.window(4.11, 1.32, 2.56, 3.62, 3.31, 3, k.ink)
    g.box(0, 2.55, 0.51, 13.04, 3, 1.19, k.gr)
    g.stair(0, 4.19, 1.1, 13.08, 7)
    g.end("Teaching north terminal fins and portico")
