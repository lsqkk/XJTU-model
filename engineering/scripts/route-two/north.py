"""Street returns. Dimensions estimated from the 0127 walk and OSM."""

from math import pi

from fabric import mat, r
from fronts import Front, grade
from mathutils import Matrix


def build(k):
    # Software west. Keep the back of the original L footprint.
    f = Front(k, -163.31, 374.94, 1)
    B = f.box
    for j in range(-4, 5):
        u = j * 4.19
        B(u, -0.31, 5.42, 4.2, 1.27, 12.65, f.wall, 0.54)
        for i in range(3):
            h = 2.1 + 3.79 * i
            if j == -3 and i == 0:
                continue
            f.window(u - 0.31, 0.35, h, 2.01, 2.07, 3, k.ivory)
            B(u + 1.75, 0.51, h, 0.18, 0.74, 3.72, f.wall, 0.39)
            B(u, 0.56, h + 1.41, 4.2, 0.73, 0.217, f.wall, 0.76)
            if i and (i + j) % 3 != 1:
                f.ac(u + 1.02, 0.58, h - 0.37)
        B(u - 1.63, 0.58, 7.46, 0.156, 0.94, 8.2, f.wall, 0.4)
        if j in (-4, 0, 4):
            f.pipe(u - 1.94, 0.67, 0, 11.43)
    B(0, 0.13, 11.83, 38.23, 2.64, 0.55, f.wall, 0.94)
    B(-12.62, 0.98, 3.88, 6.56, 2.98, 0.32, f.wall, 0.73)
    B(-12.62, 0.68, 3.29, 4.78, 0.52, 0.82, f.wall)
    f.plaque("software", -12.62, 0.948, 3.29, 4.64, 0.8)
    f.window(-12.62, 0.47, 1.56, 3.38, 2.81, 4, k.steel)
    B(-12.62, 1.52, 0.06, 5.1, 2.52, 0.38, k.gr)
    f.stair(-12.62, 2.96, 0.21, 5.11, 2)
    for j in range(4):
        for i in range(9):
            a = -18 + i * 4.3
            z = 4.51 + j * 0.06
            f.rod((a, 0.98, z), (a + 2.15, 0.99, z - 0.09), 0.023, k.ink)
            f.rod((a + 2.15, 0.99, z - 0.09), (a + 4.3, 0.98, z), 0.023, k.ink)
    f.end("Software entrance paired ribs and services")
    # 428-444. A sign identifies West One on the corner. Upper storey limit estimated.
    g = Front(k, -160.96, 405.26, 1)
    tile = mat(
        "grey ceramic",
        "aea29a",
        tile=(0.055, 0.104, 0.002, 0, (1, 2)),
        tex="concrete_tiles_02",
    )
    B = g.box
    B(0, -0.25, 10.45, 5.79, 1.46, 22.45, tile, 0.61)
    B(-1.53, 0.76, 10.06, 2.61, 1.63, 21.62, tile, -0.65)
    for i in range(5):
        z = 4.43 + i * 3.22
        for dep, rad, m in [(1.59, 0.86, k.gr), (1.64, 0.756, g.gl[i])]:
            k.rod(g.pt(-1.53, dep - 0.05, z), g.pt(-1.53, dep + 0.032, z), rad, m, 56)
        B(-1.53, 1.71, z, 0.065, 0.074, 1.52, k.ivory)
        B(-1.53, 1.71, z, 1.52, 0.074, 0.065, k.ivory)
        B(-1.53, 1.82, z - 0.16, 1.86, 0.46, 0.098, k.gr)
    for j in range(17):
        g.window(0.34, 0.56, 1 + j * 1.2, 0.84, 1.16, 1, k.ivory)
    B(-1.56, 1.68, 3.12, 2.72, 1.32, 0.241, k.gr)
    g.window(-1.55, 1.68, 1.62, 1.72, 2.94, 2, k.ink)
    g.stair(-1.54, 2.08, 0.42, 2.67, 3)
    g.plaque("west-one", 1.97, 0.529, 5.61, 0.94, 0.51)
    g.end("West one circular stair lights")
    # South return and sun hoods, normal -Y.
    g = Front(k, 0, 0, 1)
    g.z = grade(402.4) + 0.28
    for j in range(11):
        u = -1.88 - j * 3.72
        g.box(u, -0.23, 10.01, 3.73, 1.06, 21.75, tile, 0.45)
        for i in range(6):
            h = 2 + i * 3.18
            g.window(u, 0.36, h, 2.34, 1.82, 3, k.ivory)
            if i > 0:
                g.box(u, 0.83, h + 1.1, 2.8, 1.16, 0.17, k.gr, 0.78)
            if j % 3 and i % 2 == 0:
                g.ac(u - 1.13, 0.71, h - 0.41)
    g.end("West one south hoods")
    k.c.objects[-1].data.transform(
        Matrix.Translation((-161, 402.27, 0)) @ Matrix.Rotation(-pi / 2, 4, "Z")
    )
    # Turn east. 465-487: two-storey frontage and the north courtyard approach.
    g = Front(k, 0, 0, 1)
    g.z = grade(425.5) + 0.21
    for i in range(9):
        u = i * 4.23
        g.box(u, -0.23, 4.66, 4.24, 1.11, 10.65, g.wall, 0.58)
        g.box(u - 2.03, 0.93, 4.68, 0.54, 2, 10, g.rose, 0.57)
        for h in [2.48, 7.2]:
            g.window(u, 0.36, h, 3.42, 3.74, 5, k.ink)
            if i % 3 == 1:
                g.ac(u + 0.41, 0.68, h + 0.41)
        g.box(u, 1.01, 4.96, 4.26, 2.11, 0.47, g.wall, 0.77)
        g.box(u, 1.26, 9.81, 4.26, 2.89, 0.76, g.wall, 0.72)
    g.end("East turn two-storey glazing")
    k.c.objects[-1].data.transform(
        Matrix.Translation((-104.33, 425.48, 0)) @ Matrix.Rotation(-pi / 2, 4, "Z")
    )
    g = Front(k, 0, 0, 1)
    g.z = grade(389.5) + 0.24
    for j in range(-9, 10):
        u = j * 3.61
        g.box(u, -0.24, 7, 3.62, 1.1, 15.69, g.wall, 0.64)
        g.box(u - 1.58, 0.4, 7.2, 0.38, 0.71, 14.99, g.wall, -0.62)
        for i in range(3):
            if i == 0 and j == 0:
                continue
            g.window(u, 0.38, 2.43 + i * 4.44, 1.98, 2.86)
            if r.random() < 0.22:
                g.ac(u + 1.11, 0.51, 1.24 + i * 4.44)
        if j % 4 == 2:
            g.pipe(u - 1.25, 0.78, 0, 14.61)
    g.box(0, 0.41, 14.76, 69.45, 1.56, 0.51, g.wall, 0.67)
    g.window(0, 0.43, 2.21, 2.72, 3.56, 3, k.ink)
    g.box(0, 1.02, 4.11, 4.15, 2.46, 0.26, g.wall, 0.74)
    g.stair(0, 1.03, 0.64, 4.27, 4)
    g.box(0, 0.58, 0.31, 4.25, 1.26, 0.66, k.gr)
    g.end("Centre three north garden entry")
    k.c.objects[-1].data.transform(
        Matrix.Translation((-105.21, 389.56, 0)) @ Matrix.Rotation(pi / 2, 4, "Z")
    )
    for j in range(19):
        y = 391.7 + j
        k.box(-105.21, y, grade(y) + 0.012, 3.86, 1, 0.17, k.gr)
    for j in range(52):
        x = -149 + j
        k.box(x, 411.83, grade(411.83) - 0.019, 1, 8.26, 0.284, mat_road(k))
        for v in k.v[-8:]:
            v.z += grade(v.y) - grade(411.83)
    k.flush("North approach and walk", 0.003)


def mat_road(k):
    if not hasattr(k, "north_road"):
        k.north_road = mat("road return", "817d76", tex="asphalt_01")
    return k.north_road
