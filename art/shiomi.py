"""The hill above the ferry landing and a little fishing launch, built in harbour space."""

from math import cos, sin, tau
from random import Random

from geometry import box, cylinder, group, ink, motion, slab, tube


def port(rig, sea, portrait, night):
    rng = Random(814)

    def colour(name, day, dusk, power=1):
        return ink(name, dusk if night else day, power if night else 1)

    mist = colour("Distant trees", "629a83", "383c5e")
    pine = colour("Pine shade", "397979", "233654")
    moss = colour("Pine needles", "518b72", "303c59")
    leaf = colour("Sunlit crowns", "91ac72", "534864")
    clay = colour("Tile roofs", "b36142", "683c49")
    slate = colour("Slate", "446377", "283150")
    sand = colour("Sea wall", "b8b495", "53485b")
    paper = colour("Plaster", "ffedc2", "917073")
    shade = colour("Cool plaster", "98b3af", "504a62")
    red = colour("Votive gate", "d64923", "a23d2a")
    lamp = colour("Town lights", "517589", "ffba58", 2.1)
    town = group("Shiomi ferry landing", rig, (39.4 if portrait else 54, 184, sea))
    if portrait:
        town.scale = (0.84, 0.84, 0.84)

    def silhouette(name, parent, mat, y, points):
        slab(name, parent, mat, (0, y, 0), points, 0.12, "y")

    def rise(x):
        return max(0, 1 - ((x - 4) / 34) ** 2) ** 1.5

    # Three irregular ridges, with a cut for the ferry road.
    for j, mat in enumerate((mist, pine, moss)):
        points = [(-34, -0.5), (38, -0.5)]
        for i in range(73):
            x = 38 - i
            h = rise(x) * (15 - j * 3 + sin(x * 0.43 + j) * 0.95) + rng.uniform(0.1, 1.3)
            points.append((x, h))
        silhouette("Wooded slope", town, mat, 6 - j * 3, points)

    def tree(x, y, z, h):
        box("Trunk", town, pine, (x, y, z + h * 0.32), (0.2, 0.25, h * 0.72))
        for j in range(3):
            w = h * (0.3 - 0.065 * j)
            a = z + h * (0.2 + j * 0.19)
            silhouette(
                "Pine",
                town,
                leaf if j == 2 and x % 3 < 1 else moss if j == 1 else pine,
                y - 0.1 * j,
                [
                    (x - w, a),
                    (x + w, a + 0.07),
                    (x + w * 0.5, a + w * 0.43),
                    (x + w * 0.6, a + w * 0.45),
                    (x, a + h * 0.46),
                    (x - w * 0.72, a + w * 0.53),
                    (x - w * 0.54, a + w * 0.48),
                ],
            )

    for _ in range(47):
        x = rng.uniform(-29, 34)
        tree(x, 1, 11 * rise(x), rng.uniform(2, 6.6))
    for row in range(3):
        for i in range(14):
            x = -29 + i * 4.7 + rng.uniform(-0.68, 0.68)
            z = 0.85 + row * 4.1 * rise(x)
            if row and rise(x) < 0.28:
                continue
            y = -7 + row * 2.8
            w = rng.uniform(2.7, 4.6)
            h = rng.uniform(1.4, 3.4)
            box("House", town, rng.choice([paper, shade, sand]), (x, y, z + h * 0.5), (w, 2.5, h))
            silhouette(
                "Hipped roof",
                town,
                rng.choice([slate, slate, clay]),
                y - 1.32,
                [
                    (x - w * 0.61, z + h - 0.21),
                    (x + w * 0.61, z + h - 0.21),
                    (x + w * 0.37, z + h + 0.79),
                    (x - w * 0.37, z + h + 0.79),
                ],
            )
            for col in [-0.28, 0.02, 0.22]:
                box(
                    "Window",
                    town,
                    lamp if rng.random() > 0.41 else slate,
                    (x + w * col, y - 1.26, z + h - 0.81),
                    (0.45, 0.11, 0.66),
                )
            if i % 3 == 0:
                tree(x - w * 0.48, y - 1.6, z, 4)
    for i in range(50):
        x = rng.uniform(-27, 30)
        z = rise(x) * rng.uniform(4, 13)
        r = rng.uniform(0.6, 1.8)
        silhouette(
            "Windbreak",
            town,
            rng.choice([moss, pine, mist]),
            -7.2,
            [(x - r, z - 0.35), (x + r, z - 0.35)]
            + [
                (x + r * cos(j * tau / 16), z + sin(j * tau / 16) * r * rng.uniform(0.59, 0.89))
                for j in range(9)
            ],
        )
    box("Jetty", town, shade, (2, -9, 0.25), (68, 2, 1.32))
    box("Parapet", town, paper, (2, -9, 0.96), (68, 2, 0.22))
    for i in range(9):
        x = -30 + 8 * i
        cylinder("Streetlight", town, slate, (x, -10, 1), (x, -10, 4.8), 0.076, count=6)
        box("Streetlight lens", town, lamp, (x, -10, 4.8), (0.42, 0.36, 0.34))
        if i:
            tube("Telephone wire", town, slate, [(x - 8, -10, 4.24), (x - 4, -10, 3.48), (x, -10, 4.24)], 0.047)
    # The shrine at the top of the hill is the landmark seen from car 27.
    gate = group("Hill shrine", town, (-3, -0.9, 14.4))
    gate.scale = (0.83,) * 3
    for side in (-1, 1):
        cylinder("Pillar", gate, red, (2.14 * side, 0, -1), (1.83 * side, 0, 5.36), 0.3, count=12)
    box("Tie", gate, red, (0, 0, 3.91), (6.1, 0.54, 0.47))
    box("Tablet", gate, slate, (0, -0.31, 4.5), (0.74, 0.2, 1.25))
    for z, mat in [(5.05, red), (5.53, slate)]:
        silhouette(
            "Eave",
            gate,
            mat,
            -0.15,
            [
                (-3.51, z + 0.37),
                (-2.42, z),
                (2.42, z),
                (3.51, z + 0.37),
                (3.86, z + 0.91),
                (2.19, z + 0.57),
                (-2.19, z + 0.57),
                (-3.86, z + 0.91),
            ],
        )

    hall = group("Shrine hall", town, (3.2, 0.35, 14.61))
    box("Hall", hall, red, (0, 0, 1.07), (3.8, 2.9, 2.28))
    box("Lattice", hall, slate, (0, -1.5, 1.13), (2.8, 0.09, 1.86))
    for x in [-1.14, 1.14]:
        box("Lantern", hall, lamp, (x, -1.58, 1.47), (0.39, 0.17, 0.64))
    silhouette(
        "Swept roof",
        hall,
        slate,
        -1.7,
        [
            (-3.1, 2),
            (3.1, 2),
            (3.6, 2.64),
            (2.42, 2.54),
            (1.11, 3.62),
            (-1.11, 3.62),
            (-2.42, 2.54),
            (-3.6, 2.64),
        ],
    )
    boat = group("Returning fishing boat", rig, (9.75 if not portrait else 10.3, 68, sea))
    boat.scale = (0.53,) * 3 if portrait else (0.69,) * 3
    motion(boat, "rotation_euler", 1, ".039*sin(6*pi*@+.5)+.012*cos(10*pi*@)")
    motion(boat, "location", 2, f"{sea}+.07*sin(6*pi*@)")
    paint = colour("Launch ivory", "ffedc4", "bd7c57")
    keel = colour("Keel", "245468", "151e40")
    flag = colour("Signal flag", "f65e27", "ce4131")
    silhouette("Bow", boat, keel, 0, [(-3.28, -0.14), (2.98, -0.14), (3.92, 1.22), (1.37, 0.92), (-3.71, 0.88)])
    silhouette(
        "Gunwale", boat, paint, -0.09, [(-3.53, 0.39), (3.47, 0.53), (3.97, 1.37), (1.37, 1.04), (-3.77, 0.98)]
    )
    box("Sheer stripe", boat, flag, (0, -0.19, 0.59), (6.86, 0.04, 0.12))
    for x in [-2.85, -1.77, -0.57, 2.66]:
        box("Rail stanchion", boat, keel, (x, 0, 1.26), (0.05, 0.06, 0.68))
    box("Gunwale rail", boat, keel, (-0.15, 0, 1.58), (5.62, 0.08, 0.062))
    for i in range(3):
        box("Fish box", boat, clay, (-2.35 + i * 0.53, -0.19, 1.17), (0.49, 0.33, 0.41))
    cylinder("Antenna", boat, keel, (0.32, 0, 2.69), (0.22, 0, 4.31), 0.026)
    box("Exhaust", boat, slate, (-0.35, 0, 3.04), (0.28, 0.32, 0.76))
    cylinder("Boom", boat, keel, (-1.21, 0, 2.88), (-3.34, 0, 3.68), 0.079)
    cylinder("Davit", boat, keel, (-1.21, 0, 4.48), (-3.34, 0, 3.68), 0.033)
    box("Cabin", boat, paint, (0.67, 0, 1.78), (2.28, 1.18, 1.72))
    for x in (0, 0.68, 1.36):
        box("Window", boat, lamp if night else keel, (x, -0.61, 2.11), (0.55, 0.1, 0.57))
    box("Canopy", boat, keel, (0.53, 0, 2.65), (2.98, 1.45, 0.18))
    for x in (-2.65, -1.66, 2.23):
        cylinder("Fender", boat, keel, (x, -0.16, 0.74), (x, -0.31, 0.74), 0.22, count=12)
    for x, h in [(-1.22, 4.95), (1.1, 3.92)]:
        cylinder("Spar", boat, keel, (x, 0, 1), (x, 0, h), 0.06, count=8)
        cylinder("Stay", boat, keel, (x, 0, h - 0.4), (x - 1.99, 0, 1), 0.022, count=6)
    silhouette("Fish market pennant", boat, flag, -0.05, [(-1.22, 4.21), (-1.22, 4.94), (-2.9, 4.46)])
    box("Navigation light", boat, lamp, (1.1, 0, 3.93), (0.26, 0.26, 0.23))
    foam = colour("Bow wash", "e4ffec", "a297aa")
    for i in range(6):
        x = rng.uniform(-6, 0)
        tube(
            "Ripples",
            boat,
            foam,
            [(x - 3, -1, 0.11 + i * 0.015, 0.01), (x, -0.7 - i * 0.44, 0.12, 1), (3.5, -0.5, 0.11, 0.03)],
            0.041,
        )
    return town, boat
