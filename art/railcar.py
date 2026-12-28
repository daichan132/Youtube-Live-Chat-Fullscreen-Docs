"""Car 27 — an original coastal electric railway, drawn from sheet metal and glazing."""

from math import cos, pi, sin

from geometry import (
    box,
    cylinder,
    group,
    ink,
    lathe,
    lettering,
    material,
    mesh,
    motion,
    outline,
    slab,
    tube,
)
from interior import glazing, saloon, surround
from surfaces import coach_finish


def motorcar(scene, night=False):
    body = group("27 • Local service", scene)
    red = material("Vermilion enamel", "ff3023", 0.18)
    bright = material("Fresh paint", "ff4630", 0.18)
    shadow = material("Panel seams", "99201a", 0)
    cream = material("Cream enamel", "fff2cf")
    white = material("Lettering", "fffae9")
    steel = material("Aluminium", "97a7aa", 0.28)
    zinc = material("Roof zinc", "b8bcb3")
    frame = material("Rubber gasket", "0c2433", 0.045)
    black = material("Cast iron", "142636", 0.08)
    blue = material("Suspension", "345063", 0.08)
    gasket = material("Dark rail", "435968", 0.12)
    lamp = ink("Warm lamp glass", "ffdf7b", 1.55)
    light = ink("Headlamp filament", "fffad8", 1.1)
    glass = glazing(night, cab=True)
    cabin = glazing(night)
    sill = ink("Roller blind", "102737")
    coach_finish()

    def layer(name, mat, z0, z1, width=2.78, length=14.6, radius=0.245, bevel=0.01):
        slab(name, body, mat, (-7.3, 0, (z0 + z1) / 2), outline(length, width, radius, 10), z1 - z0, "z", bevel)

    def side(name, mat, x, z, w, h, d=0.015, r=0):
        slab(name, body, mat, (x, -1.39 - d, z), outline(w, h, r), 0.018, "y")

    def front(name, mat, y, z, w, h, d=0.015, r=0):
        slab(name, body, mat, (d, y, z), outline(w, h, r), 0.02, "x")

    def disk(name, mat, y, z, r, depth, base=0.025):
        cylinder(name, body, mat, (base, y, z), (base + depth, y, z), r, 0.004, 32)

    layer("Underside", black, 0.89, 1.08, 2.66, 14.53)
    layer("Skirt", shadow, 1.00, 1.09, 2.82, 14.63)
    layer("Saloon", red, 1.07, 2.095, bevel=0.034)
    layer("Cream pinstripe", cream, 1.27, 1.32, 2.789, 14.608, bevel=0.002)
    layer("Polished belt", steel, 2.018, 2.043, 2.81, 14.63, bevel=0.005)
    layer("Rain lip", steel, 3.759, 3.782, 2.864, 14.68, bevel=0.004)
    layer("Waist rail", bright, 2.04, 2.105, 2.81, 14.63, bevel=0.007)
    # Keep the waist and roof solid, but give the windows an actual view into the car.
    saloon(body, night, frame)
    for s in [-1, 1]:
        corner = [
            (-0.245 + 0.245 * cos(i * pi / 24), s * (1.145 + 0.245 * sin(i * pi / 24))) for i in range(13)
        ]
        slab("Cab corner", body, cream, (0, 0, 2.845), corner + [(-0.245, s * 1.145)], 1.5)
    box("Rear", body, cream, (-14.46, 0, 2.845), (0.28, 2.76, 1.5))
    box("Offside", body, cream, (-7.31, 1.354, 2.845), (14.14, 0.072, 1.5))
    # Each bay has a left edge, door centre, right edge and clear opening.
    for a, x, b, w in [
        (-14.34, -13.7, -13.19, 0.812),
        (-13.19, -12.23, -11.366, 1.51),
        (-3.216, -2.37, -1.44, 1.51),
        (-1.44, -0.9, -0.244, 0.812),
    ]:
        for lo, hi in [(a, x - w / 2), (x + w / 2, b)]:
            box("Door jamb", body, cream, ((lo + hi) / 2, -1.36, 2.845), (hi - lo, 0.06, 1.5))
    for i in range(5):
        surround(
            "Pillar",
            body,
            cream,
            (-10.551 + i * 1.63, -1.39, 2.845),
            (1.63, 1.5, 0),
            (1.457, 1.158, 0.005),
            "y",
            0.075,
        )
    for y in [-0.779, 0, 0.779]:
        surround(
            "Cab front",
            body,
            cream,
            (0, y, 2.845),
            (0.732 if y else 0.826, 1.5, 0),
            (0.679 if y else 0.585, 1.171, -0.066),
            "x",
            0.052,
        )

    layer("Cantrail", red, 3.588, 3.76, bevel=0.021)
    layer("Gutter", shadow, 3.75, 3.8, 2.83, 14.65)
    # A pressed roof skin rolls from the eaves to the ridge and over both cab ends.
    profile = [
        (1.414, 3.774),
        (1.421, 3.822),
        (1.407, 3.864),
        (1.357, 3.924),
        (1.252, 3.997),
        (1.088, 4.056),
        (0.891, 4.102),
        (0.62, 4.144),
        (0.32, 4.167),
        (0.105, 4.171),
    ]
    vertices, faces = [], []
    for i, (radius, z) in enumerate(profile):
        ring = outline(11.8 + 2 * radius, 2 * radius, min(radius * 0.88, 0.32), 12)
        n = len(ring)
        vertices.extend((x - 7.3, y, z) for x, y in ring)
        if i:
            for j in range(n):
                k = (i - 1) * n + j
                m = (i - 1) * n + (j + 1) % n
                faces.append((k, m, m + n, k + n))
    faces.append(tuple(range(len(vertices) - n, len(vertices))))
    mesh("Barrel roof", body, zinc, vertices, faces)
    for i in range(11):
        x = -13.62 + 1.26 * i
        arch = [(x, -r, z) for r, z in profile] + [(x, r, z) for r, z in reversed(profile)]
        tube("Standing seam", body, zinc, arch, 0.009, smooth=False)
    for i in range(5):
        x = -10.551 + i * 1.63
        side("Gusset seam", shadow, x - 0.801, 1.69, 0.008, 0.655, 0.008)
        for z in [1.43, 1.936]:
            for dx in [-0.736, 0.736]:
                cylinder("Coach rivet", body, red, (x + dx, -1.389, z), (x + dx, -1.404, z), 0.016, 0.003, 10)

    def window(x, w, z=2.85, h=1.22, door=False, cab=False):
        d = 0.084 if door else 0.037
        for mat, margin, inset in [(frame, 0, 0), (steel, 0.046, 0.009)]:
            surround(
                "Window seal",
                body,
                mat,
                (x, -1.39 - d - inset, z),
                (w - margin, h - margin, 0.075 - margin / 2),
                (w - margin - 0.05, h - margin - 0.05, 0),
                "y",
                0.038,
                0.05 - margin / 2,
            )
        # A single sheet for the tinted pane avoids doubling the reflections.
        side("Glass", glass if cab else cabin, x, z, w - 0.072, h - 0.072, d - 0.014, 0.042)
        if not door:
            side("Ventilator", steel, x, z + 0.22 * h, w - 0.06, 0.022, d + 0.009)
            side("Central mullion", steel, x, z, 0.036, h - 0.02, d + 0.009)
            side("Latch", frame, x + 0.079, z + 0.22 * h, 0.075, 0.048, d + 0.021, 0.012)

    def door_panel(name, mat, x, z, w, h, d, r=0, *, cab=False):
        if w > 1:
            aperture = (1.396, 1.196, 2.758 - z)
        elif cab:
            aperture = (0.646, 1.174, 2.81 - z)
        else:
            aperture = (0.49, 1.197, 2.758 - z)
        surround(name, body, mat, (x, -1.399 - d, z), (w, h, r), aperture, "y", 0.02)

    for x in [-12.23, -2.37]:
        door_panel("Vestibule join", shadow, x, 2.367, 1.65, 2.67, 0.014, 0.062)
        door_panel("Door frame", steel, x, 2.39, 1.573, 2.577, 0.026, 0.041)
        side("Top track", red, x, 3.591, 1.88, 0.116, 0.044, 0.02)
        for dx in [-0.378, 0.378]:
            door_panel("Sliding door", red, x + dx, 2.365, 0.735, 2.48, 0.043, 0.021)
            door_panel("Door cream", cream, x + dx, 2.83, 0.736, 1.455, 0.055)
            side("Door stripe", cream, x + dx, 1.295, 0.738, 0.048, 0.056)
            window(x + dx, 0.537, 2.758, 1.245, True)
            side("Hand guard", steel, x + dx, 1.7, 0.32, 0.063, 0.058, 0.02)
        side("Threshold", steel, x, 1.102, 1.69, 0.051, 0.067)
        side("Door lamp", lamp, x, 3.693, 0.18, 0.06, 0.08, 0.02)
    for i in range(5):
        window(-10.551 + i * 1.63, 1.523)
    for x in [-13.7, -0.9]:
        door_panel("Cab door outline", shadow, x, 2.334, 0.935, 2.54, 0.016, 0.04, cab=True)
        door_panel("Cab door", red, x, 2.33, 0.872, 2.45, 0.03, 0.014, cab=True)
        door_panel("Cab trim", cream, x, 2.84, 0.884, 1.483, 0.042, cab=True)
        side("Cab belt", cream, x, 1.295, 0.884, 0.05, 0.045)
        window(x, 0.7, 2.81, 1.23, True, True)
        side("Handle", steel, x + 0.275, 1.995, 0.171, 0.046, 0.065, 0.015)

    lettering(body, cream, "27", (-4.257, -1.414, 1.671), 0.315, "y")
    side("Plate", cream, -7.3, 1.687, 1.77, 0.373, 0.033, 0.02)
    lettering(body, frame, "SHIOMI", (-7.3, -1.441, 1.69), 0.226, "y")
    for dx in [-0.816, 0.816]:
        for h in [1.55, 1.82]:
            cylinder("Sign screw", body, gasket, (-7.3 + dx, -1.428, h), (-7.3 + dx, -1.447, h), 0.017, count=8)
    for side_x in [-10.54, -6.54, -3.75]:
        for z in [1.53, 1.584, 1.638, 1.692, 1.746]:
            side("Vent slot", shadow, side_x, z, 0.33, 0.028, 0.015)
            side("Vent lip", red, side_x, z + 0.019, 0.34, 0.015, 0.028, 0.006)

    # Destination board. Its two characters are made from individual strokes,
    # so opening the model requires no system fonts. 汐見 (Shiomi).
    front("Sign bezel", steel, 0, 3.624, 1.295, 0.389, 0.037, 0.089)
    front("Destination housing", frame, 0, 3.624, 1.24, 0.348, 0.051, 0.074)
    front("Destination blind", sill, 0, 3.624, 1.14, 0.294, 0.069, 0.052)
    for offset, strokes in [
        (
            -0.169,
            [
                [(0, 1), (0.18, 0.88)],
                [(0, 0.67), (0.17, 0.55)],
                [(0.03, 0.02), (0.205, 0.38)],
                [(0.55, 1), (0.443, 0.76), (0.29, 0.54)],
                [(0.465, 0.827), (0.962, 0.827), (0.847, 0.45), (0.628, 0.166), (0.322, 0)],
                [(0.427, 0.585), (0.728, 0.382)],
            ],
        ),
        (
            0.169,
            [
                [(0.18, 0.414), (0.18, 0.965), (0.816, 0.965), (0.816, 0.38), (0.18, 0.38)],
                [(0.21, 0.77), (0.81, 0.77)],
                [(0.22, 0.58), (0.81, 0.58)],
                [(0.394, 0.372), (0.316, 0.146), (0.052, 0.01)],
                [(0.631, 0.39), (0.631, 0.047), (0.91, 0.035), (0.967, 0.192)],
            ],
        ),
    ]:
        for line in strokes:
            tube(
                "Roll sign",
                body,
                light,
                [(0.09, offset + (x - 0.5) * 0.215, 3.624 + (y - 0.5) * 0.21) for x, y in line],
                0.012,
                False,
                False,
            )
    for name, mat, d, z, w, h, r in [
        ("Cab passage", shadow, 0.021, 2.297, 0.839, 2.44, 0.051),
        ("Front door", red, 0.032, 2.288, 0.768, 2.389, 0.03),
        ("Centre fascia", cream, 0.047, 2.772, 0.769, 1.343, 0),
    ]:
        surround(name, body, mat, (d, 0, z), (w, h, r), (0.58, 1.186, 2.779 - z), "x", 0.018)
    ruby = material("Ruby glass", "871521", 0.21)
    for y in [-0.811, 0, 0.811]:
        w = 0.696 if y else 0.59
        surround(
            "Windscreen rubbers",
            body,
            frame,
            (0.067, y, 2.779),
            (w + 0.061, 1.263, 0.093),
            (w - 0.014, 1.196, 0),
            "x",
            0.079,
            0.068,
        )
        surround(
            "Windscreen rim",
            body,
            steel,
            (0.076, y, 2.779),
            (w + 0.014, 1.211, 0.077),
            (w - 0.031, 1.157, 0),
            "x",
            0.031,
            0.059,
        )
        front("Windscreen", glass, y, 2.779, w - 0.012, 1.176, 0.035, 0.058)
        if y:
            tube(
                "Wiper",
                body,
                frame,
                [(0.124, y - 0.138, 2.13), (0.124, y + 0.095, 2.501), (0.124, y + 0.2, 2.955)],
                0.012,
                False,
                False,
            )
            tube(
                "Blade",
                body,
                black,
                [(0.129, y + 0.043, 2.323), (0.129, y + 0.216, 3.097)],
                0.019,
                False,
                False,
            )
            disk("Wiper base", steel, y - 0.138, 2.13, 0.044, 0.075, 0.059)
            # Sealed beams high in the eyebrow. The tail lamps below are unlit.
            mount = y * 1.075
            lathe(
                "Headlight hood", body, red, [(-0.21, 0.202), (0.005, 0.201), (0.094, 0.169)], (0, mount, 3.689)
            )
            disk("Lamp recess", frame, mount, 3.689, 0.154, 0.04, 0.081)
            disk("Chromed ring", steel, mount, 3.689, 0.142, 0.029, 0.119)
            disk("Lamp seal", black, mount, 3.689, 0.126, 0.009, 0.148)
            disk("Lens", lamp, mount, 3.689, 0.109, 0.019, 0.157)
            disk("Filament", light, mount, 3.689, 0.082, 0.008, 0.178)
            bottom = y * 1.213
            front("Tail lamp casting", shadow, bottom, 1.586, 0.347, 0.273, 0.036, 0.09)
            disk("Tail lamp rim", steel, bottom, 1.586, 0.113, 0.045, 0.05)
            disk("Tail lamp gasket", frame, bottom, 1.586, 0.094, 0.016, 0.096)
            disk("Ruby glass", ruby, bottom, 1.586, 0.072, 0.022, 0.113)
            front("Sun visor", frame, y, 3.306, 0.68, 0.131, 0.026, 0.02)
            front("Window ledge", steel, y, 2.112, 0.743, 0.029, 0.097, 0.009)
            for h in [2.04, 3.435]:
                box("Window drip rail", body, cream, (0.067, y, h), (0.138, 0.74, 0.047), 0.013)
        for s in [-1, 1]:
            front("Fascia screw", steel, y + s * 0.259, 2.13, 0.019, 0.021, 0.103)
    for sign in (-1, 1):
        slab(
            "Pilot wing",
            body,
            blue,
            (-0.073, 0, 0),
            [
                (sign * y, z)
                for y, z in [(0.38, 0.986), (1.303, 0.986), (1.183, 0.49), (0.654, 0.438), (0.421, 0.534)]
            ],
            0.164,
            "x",
            0.028,
        )
        box("Pilot return", body, gasket, (-0.31, sign * 1.153, 0.752), (0.526, 0.083, 0.452), 0.027)
        cylinder("Hose cock", body, steel, (0.014, sign * 0.721, 0.91), (0.22, sign * 0.721, 0.91), 0.049)
        box("Cock lever", body, cream, (0.199, sign * 0.72, 0.954), (0.048, 0.159, 0.031), 0.01)
    for sign in [-1, 1]:
        # Access hatch and bolted plates either side of the drawbar.
        front("Bumper", frame, 0.861 * sign, 0.704, 0.568, 0.264, 0.014, 0.031)
        for z in [0.653, 0.747]:
            front("Vent", blue, 0.861 * sign, z, 0.48, 0.051, 0.031, 0.018)
        for y in [0.44, 1.201]:
            disk("Hex", steel, sign * y, 0.78, 0.029, 0.018, -0.059)
        for z in [1.21, 1.91]:
            disk("Handrail bolt", steel, sign * 0.52, z, 0.038, 0.044)
        for z in [2.275, 3.194]:
            front("Hinge plate", steel, sign * 0.411, z, 0.096, 0.07, 0.052, 0.016)
            cylinder(
                "Hinge pin",
                body,
                gasket,
                (0.073, sign * 0.411, z - 0.062),
                (0.073, sign * 0.411, z + 0.062),
                0.021,
            )
    front("Landing", steel, 0, 1.123, 1.02, 0.065, 0.162)
    box("Gangway step", body, black, (0.141, 0, 1.064), (0.32, 1.03, 0.078), 0.018)
    for sign in [-1, 1]:
        front("Door seal", frame, 0.403 * sign, 1.709, 0.023, 1.071, 0.057)
        front("Passage trim", steel, 0.372 * sign, 1.716, 0.021, 1.11, 0.068)
        tube(
            "Jump handle",
            body,
            steel,
            [
                (0.026, sign * 1.16, 1.27),
                (0.096, sign * 1.16, 1.27),
                (0.096, sign * 1.16, 1.92),
                (0.026, sign * 1.16, 1.92),
            ],
            0.017,
        )
        for z in [1.27, 1.92]:
            disk("Stanchion", gasket, sign * 1.16, z, 0.036, 0.035, 0.001)
    front("Door kick plate", steel, 0, 1.192, 0.703, 0.07, 0.067, 0.012)
    disk("Latch", steel, -0.287, 1.922, 0.053, 0.058, 0.045)
    front("Door lever", steel, -0.219, 1.926, 0.171, 0.031, 0.111, 0.012)
    disk("Headboard backing", frame, 0, 1.63, 0.258, 0.058, 0.052)
    disk("Headboard rim", cream, 0, 1.63, 0.245, 0.032, 0.116)
    disk("Headboard", red, 0, 1.63, 0.224, 0.018, 0.15)
    front("White chat bubble", white, 0, 1.654, 0.269, 0.185, 0.174, 0.033)
    slab(
        "Bubble tail",
        body,
        white,
        (0.177, 0, 1.654),
        [(-0.077, -0.158), (-0.077, -0.083), (-0.004, -0.083)],
        0.012,
        "x",
    )
    lettering(body, cream, "27", (0.059, -0.743, 1.766), 0.211)
    for y in [-1, 1]:
        cylinder("Pipe", body, steel, (0.128, y * 0.518, 1.072), (0.128, y * 0.518, 1.667), 0.016)
        tube(
            "Grab rail",
            body,
            steel,
            [
                (0.015, y * 0.57, 1.694),
                (0.13, y * 0.57, 1.694),
                (0.13, y * 0.57, 1.971),
                (0.015, y * 0.57, 1.971),
            ],
            0.016,
        )
        tube(
            "Brake pipe",
            body,
            black,
            [
                (0.051, y * 0.822, 1.037),
                (0.23, y * 0.808, 0.61),
                (0.291, y * 0.56, 0.479),
                (0.35, y * 0.43, 0.698),
            ],
            0.04,
        )
    box("Coupler socket", body, black, (0.089, 0, 0.745), (0.52, 0.611, 0.352), 0.042)
    cylinder("Drawbar", body, gasket, (0.17, 0, 0.768), (0.503, 0, 0.768), 0.131)
    slab(
        "Knuckle",
        body,
        blue,
        (0, 0, 0.767),
        [
            (0.31, -0.131),
            (0.451, -0.262),
            (0.624, -0.242),
            (0.662, -0.114),
            (0.51, -0.061),
            (0.519, 0.114),
            (0.677, 0.162),
            (0.675, 0.255),
            (0.455, 0.253),
            (0.331, 0.139),
        ],
        0.237,
        "z",
        0.024,
    )
    cylinder("Lock pin", body, steel, (0.491, -0.159, 0.61), (0.491, -0.159, 0.914), 0.043, count=12)
    box("Draft plate", body, blue, (0.157, 0, 0.582), (0.478, 0.64, 0.065), 0.021)
    for s in [-1, 1]:
        for y in [0.134, 0.242]:
            disk("Connector", steel, s * y, 0.774, 0.044, 0.036, 0.349)

    for x in [-11.68, -2.92]:
        bogie = group("Bogie", body, (x, 0, 0))
        box("Hanger", bogie, black, (0, 0, 0.726), (3.44, 1.921, 0.363), 0.065)
        for xx in [-0.994, 0.994]:
            cylinder("Axle", bogie, blue, (xx, -1.107, 0.432), (xx, 1.107, 0.432), 0.153, count=16)
            for y in [-0.737, 0.737]:
                wheel = group("Rotating wheelset", bogie, (xx, y, 0.432))
                motion(wheel, "rotation_euler", 1, "2*3.141592654*16*@")
                cylinder("Tire", wheel, gasket, (0, -0.083, 0), (0, 0.083, 0), 0.432, 0.015, 32)
                cylinder("Rim", wheel, black, (0, -0.101, 0), (0, 0.1, 0), 0.365, 0.018, 32)
                for i in range(6):
                    box("Spoke", wheel, blue, (0, -0.112, 0), (0.057, 0.04, 0.67), rot=(0, i * pi / 6, 0))
            box("Journal", bogie, blue, (xx, -1.02, 0.403), (0.49, 0.3, 0.391), 0.047)
            cylinder("Axle end", bogie, gasket, (xx, -1.177, 0.401), (xx, -1.265, 0.401), 0.144, 0.021, 20)
            for k in range(4):
                x0 = xx + 0.091 * cos(k * pi / 2)
                z0 = 0.401 + 0.091 * sin(k * pi / 2)
                cylinder("Stud", bogie, steel, (x0, -1.267, z0), (x0, -1.29, z0), 0.019, count=6)
        box("Frame", bogie, blue, (0, -1.063, 0.536), (3.12, 0.153, 0.143), 0.021)
        for k in [-1, 1]:
            for z in [0.661, 0.725, 0.789, 0.853]:
                cylinder(
                    "Spring",
                    bogie,
                    gasket,
                    (k * 0.544, -1.07, z),
                    (k * 0.544, -1.07, z + 0.049),
                    0.164,
                    0.01,
                    12,
                )
        for k in [-1, 1]:
            tube(
                "Equaliser",
                bogie,
                gasket,
                [
                    (k * 0.96, -1.197, 0.39),
                    (k * 0.70, -1.197, 0.305),
                    (k * 0.51, -1.197, 0.24),
                    (0, -1.197, 0.24),
                ],
                0.048,
                smooth=False,
            )
            cylinder("Damper", bogie, blue, (k * 0.44, -1.22, 0.31), (k * 0.237, -1.22, 0.724), 0.049)
            cylinder("Damper piston", bogie, steel, (k * 0.237, -1.22, 0.724), (k * 0.16, -1.22, 0.881), 0.024)
        for z in [0.32, 0.392, 0.464, 0.536, 0.608]:
            cylinder(
                "Secondary suspension", bogie, gasket, (0, -1.09, z), (0, -1.09, z + 0.051), 0.243, 0.009, 20
            )
    for x, w in [(-9.09, 1.22), (-7.35, 2.063), (-5.44, 1.409)]:
        box("Equipment box", body, blue, (x, -0.683, 0.64), (w, 0.893, 0.626), 0.05)
        box("Access panel", body, gasket, (x, -1.143, 0.64), (w - 0.137, 0.031, 0.48), 0.014)
        for i in range(6):
            box("Grille", body, black, (x, -1.164, 0.507 + 0.047 * i), (w * 0.68, 0.03, 0.022))
    for y in [-0.715, 0.715]:
        box("Horn foot", body, gasket, (-0.966, y, 4.112), (0.405, 0.189, 0.049), 0.012)
        cylinder("Horn stem", body, steel, (-1.026, y, 4.106), (-1.026, y, 4.241), 0.041)
        lathe(
            "Air horn",
            body,
            steel,
            [(-0.356, 0.058), (-0.26, 0.062), (-0.13, 0.037), (0.048, 0.061), (0.126, 0.112), (0.146, 0.115)],
            (-0.854, y, 4.247),
        )
        cylinder("Throat", body, frame, (-0.706, y, 4.247), (-0.698, y, 4.247), 0.093)
    for x in [-8.74, -5.8, -2.87]:
        box("Roof unit", body, steel, (x, 0, 4.213), (1.68, 1.537, 0.237), 0.08)
        for i in range(6):
            box("Louvres", body, gasket, (x - 0.543 + 0.215 * i, -0.763, 4.217), (0.13, 0.02, 0.117))
    for y in [-0.886, -0.73]:
        tube(
            "Conduit",
            body,
            gasket,
            [(-13.86, y, 4.09), (-13.73, y, 4.173), (-1.836, y, 4.173), (-1.79, y, 4.08)],
            0.035,
            False,
            False,
        )
    for x in [-12.72, -10.74]:
        for y in [-0.669, 0.669]:
            cylinder("Insulator", body, cream, (x, y, 4.09), (x, y, 4.394), 0.062, count=12)
    for s in [-1, 1]:
        for t in [-1, 1]:
            tube(
                "Pantograph linkage",
                body,
                black,
                [
                    (-11.71 + s * 0.923, t * 0.58, 4.386),
                    (-11.71 + s * 1.748, t * 0.632, 4.988),
                    (-11.71 + s * 0.36, t * 0.518, 5.681),
                ],
                0.034,
                False,
                False,
            )
        box("Base", body, gasket, (-11.71, s * 0.58, 4.39), (2.341, 0.096, 0.068))
        tube(
            "Collector",
            body,
            black,
            [
                (-11.71 + s * 0.36, -1.25, 5.489),
                (-11.71 + s * 0.36, -0.948, 5.732),
                (-11.71 + s * 0.36, 0.948, 5.732),
                (-11.71 + s * 0.36, 1.25, 5.489),
            ],
            0.035,
            False,
            False,
        )
    # Suspension travel is independent of the rolling wheelsets.
    cabin = group("Sprung body", body)
    for part in list(body.children):
        if part != cabin and not part.name.startswith(("Bogie", "Pantograph", "Collector")):
            part.parent = cabin
    motion(cabin, "location", 2, ".006*sin(26*pi*@)+.003*sin(48*pi*@)")
    motion(cabin, "rotation_euler", 0, ".003*sin(8*pi*@)-.0014*sin(20*pi*@)")
    return body
