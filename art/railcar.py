"""Car 27 — an original coastal electric railway, drawn from sheet metal and glazing."""

from math import pi

from geometry import (
    box,
    cylinder,
    group,
    ink,
    lettering,
    material,
    motion,
    outline,
    slab,
    tube,
)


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
    glass = ink("Smoked glass", "153348")
    sky = ink("Window reflection", "325970")
    gleam = ink("Sky glint", "4b7789")
    sill = ink("Reflected interior", "102737")
    cabin = ink("Saloon lamps", "ffca72") if night else glass
    ceiling = ink("Lit ceiling", "fff2b4") if night else sky
    seats = ink("Bench", "ad6845") if night else sill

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
    layer("Saloon", red, 1.07, 2.095)
    layer("Cream pinstripe", cream, 1.27, 1.32, 2.789, 14.608, bevel=0.002)
    layer("Waist rail", bright, 2.04, 2.105, 2.81, 14.63, bevel=0.007)
    layer("Window band", cream, 2.098, 3.59)
    layer("Cantrail", red, 3.588, 3.76)
    layer("Gutter", shadow, 3.75, 3.8, 2.83, 14.65)
    layer("Rounded roof", zinc, 3.79, 4.025, 2.85, 14.60, 0.31, 0.111)
    layer("Crown", zinc, 3.938, 4.12, 2.45, 14.36, 0.32, 0.09)

    # Paired windows separated by fine brass mullions. Each window is several
    # millimetres proud of its surround, with a dark lower reflection.
    def window(x, w, z=2.85, h=1.22, door=False):
        d = 0.047 if door else 0.018
        side("Window seal", frame, x, z, w, h, d, 0.073)
        side("Silver frame", steel, x, z, w - 0.043, h - 0.045, d + 0.014, 0.061)
        side("Glass", cabin, x, z, w - 0.094, h - 0.094, d + 0.025, 0.05)
        side("Reflected light", ceiling, x, z + 0.265 * h, w - 0.118, 0.276 * h, d + 0.036, 0.028)
        side("Sill reflection", seats, x, z - 0.344 * h, w - 0.106, 0.16 * h, d + 0.038)
        if not door:
            side("Ventilator", steel, x, z + 0.22 * h, w - 0.06, 0.022, d + 0.052)
            side("Central mullion", steel, x, z, 0.036, h - 0.02, d + 0.052)
            for dx in [-0.331, -0.201, 0.159, 0.289]:
                at = x + w * dx
                tube(
                    "Strap",
                    body,
                    gleam,
                    [(at, -1.39 - d - 0.046, z + h * 0.392), (at, -1.39 - d - 0.046, z + h * 0.167)],
                    0.008,
                    False,
                    False,
                )
                tube(
                    "Strap ring",
                    body,
                    steel,
                    [
                        (at - 0.041, -1.39 - d - 0.047, z + h * 0.123),
                        (at, -1.39 - d - 0.047, z + h * 0.173),
                        (at + 0.041, -1.39 - d - 0.047, z + h * 0.123),
                        (at, -1.39 - d - 0.047, z + h * 0.067),
                    ],
                    0.009,
                    True,
                    True,
                )
            for dx in [-0.43, 0.07]:
                side("Seat", sill, x + w * dx, z - 0.18, 0.087, 0.341, d + 0.045, 0.04)
                side("Headrest", sky, x + w * dx, z - 0.052, 0.06, 0.075, d + 0.057, 0.027)
            slab(
                "Angled glint",
                body,
                gleam,
                (x, -1.39 - d - 0.061, z),
                [(-w * 0.394, h * 0.41), (-w * 0.295, h * 0.41), (-w * 0.453, h * 0.06), (-w * 0.453, h * 0.273)],
                0.002,
                "y",
            )

    for x in [-12.23, -2.37]:
        side("Vestibule join", shadow, x, 2.367, 1.65, 2.67, 0.014, 0.062)
        side("Door frame", steel, x, 2.39, 1.573, 2.577, 0.026, 0.041)
        side("Top track", red, x, 3.591, 1.88, 0.116, 0.044, 0.02)
        for dx in [-0.378, 0.378]:
            side("Sliding door", red, x + dx, 2.365, 0.735, 2.48, 0.043, 0.021)
            side("Door cream", cream, x + dx, 2.83, 0.736, 1.455, 0.055)
            side("Door stripe", cream, x + dx, 1.295, 0.738, 0.048, 0.056)
            window(x + dx, 0.537, 2.758, 1.245, True)
            side("Hand guard", steel, x + dx, 1.7, 0.32, 0.063, 0.058, 0.02)
        side("Threshold", steel, x, 1.102, 1.69, 0.051, 0.067)
        side("Door lamp", lamp, x, 3.693, 0.18, 0.06, 0.08, 0.02)
    for i in range(5):
        window(-10.551 + i * 1.63, 1.523)
    for x in [-13.7, -0.9]:
        side("Cab door outline", shadow, x, 2.334, 0.935, 2.54, 0.016, 0.04)
        side("Cab door", red, x, 2.33, 0.872, 2.45, 0.03, 0.014)
        side("Cab trim", cream, x, 2.84, 0.884, 1.483, 0.042)
        side("Cab belt", cream, x, 1.295, 0.884, 0.05, 0.045)
        window(x, 0.7, 2.81, 1.23, True)
        side("Handle", steel, x + 0.275, 1.995, 0.171, 0.046, 0.065, 0.015)

    lettering(body, cream, "27", (-4.257, -1.414, 1.671), 0.315, "y")
    side("Plate", cream, -7.3, 1.687, 1.77, 0.373, 0.033, 0.02)
    lettering(body, frame, "SEASIDE", (-7.3, -1.441, 1.69), 0.226, "y")
    for side_x in [-10.54, -6.54, -3.75]:
        for z in [1.53, 1.584, 1.638, 1.692, 1.746]:
            side("Vent slot", shadow, side_x, z, 0.33, 0.017, 0.029)

    # Destination board. Its two characters are made from individual strokes,
    # so opening the model requires no system fonts. 汐見 (Shiomi).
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
    front("Cab passage", shadow, 0, 2.297, 0.839, 2.44, 0.011, 0.051)
    front("Front door", red, 0, 2.288, 0.768, 2.389, 0.022, 0.03)
    front("Centre fascia", cream, 0, 2.772, 0.769, 1.343, 0.037)
    for y in [-0.811, 0, 0.811]:
        w = 0.696 if y else 0.59
        front("Windscreen rubbers", frame, y, 2.779, w + 0.061, 1.263, 0.052, 0.093)
        front("Windscreen rim", steel, y, 2.779, w + 0.014, 1.211, 0.066, 0.077)
        front("Windscreen", glass, y, 2.779, w - 0.031, 1.157, 0.08, 0.063)
        front("Front reflection", sky, y, 3.083, w - 0.063, 0.484, 0.092, 0.053)
        front("Canopy reflection", sill, y, 2.382, w - 0.06, 0.268, 0.094, 0.03)
        slab(
            "Angled glint",
            body,
            gleam,
            (0.111, y, 2.779),
            [(-w * 0.382, 0.498), (-w * 0.232, 0.498), (-w * 0.4, 0.199), (-w * 0.4, 0.429)],
            0.001,
            "x",
        )
        if y:
            front("Seat headrest", sill, y + 0.075, 2.542, 0.197, 0.378, 0.108, 0.06)
            front("Linen", sky, y + 0.075, 2.682, 0.151, 0.068, 0.117, 0.025)
            tube(
                "Wiper",
                body,
                frame,
                [(0.124, y - 0.138, 2.13), (0.124, y + 0.095, 2.501), (0.124, y + 0.2, 2.955)],
                0.012,
                False,
                False,
            )
            tube("Blade", body, black, [(0.129, y + 0.043, 2.323), (0.129, y + 0.216, 3.097)], 0.019, False, False)
            disk("Wiper base", steel, y - 0.138, 2.13, 0.044, 0.075, 0.059)
            disk("Lamp surround", frame, y, 1.752, 0.203, 0.069)
            disk("Lamp bezel", steel, y, 1.752, 0.18, 0.059, 0.09)
            disk("Lamp", lamp, y, 1.752, 0.141, 0.018, 0.149)
            disk("Lamp core", light, y, 1.752, 0.111, 0.009, 0.168)
            disk("Marker surround", shadow, y * 1.234, 1.426, 0.084, 0.054)
            disk("Marker glass", bright, y * 1.234, 1.426, 0.054, 0.017, 0.078)
        for s in [-1, 1]:
            front("Fascia screw", steel, y + s * 0.259, 2.13, 0.019, 0.021, 0.103)
    front("Cowcatcher", blue, 0, 0.785, 2.52, 0.481, -0.083, 0.092)
    front("Landing", steel, 0, 1.123, 1.02, 0.065, 0.162)
    disk("Headboard rim", cream, 0, 1.682, 0.371, 0.087, 0.064)
    disk("Headboard", red, 0, 1.682, 0.339, 0.021, 0.151)
    front("White chat bubble", white, 0, 1.719, 0.424, 0.292, 0.185, 0.05)
    slab(
        "Bubble tail",
        body,
        white,
        (0.19, 0, 1.719),
        [(-0.119, -0.245), (-0.119, -0.137), (-0.008, -0.137)],
        0.016,
        "x",
    )
    lettering(body, cream, "27", (0.041, -0.595, 1.454), 0.193)
    for y in [-1, 1]:
        cylinder("Pipe", body, steel, (0.128, y * 0.518, 1.072), (0.128, y * 0.518, 1.667), 0.016)
        tube(
            "Grab rail",
            body,
            steel,
            [(0.015, y * 0.57, 1.694), (0.13, y * 0.57, 1.694), (0.13, y * 0.57, 1.971), (0.015, y * 0.57, 1.971)],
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
    box("Knuckle", body, gasket, (0.38, 0, 0.768), (0.223, 0.421, 0.193), 0.023)
    box("Coupling slot", body, black, (0.492, 0, 0.761), (0.03, 0.186, 0.077))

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
        box("Frame", bogie, blue, (0, -1.063, 0.536), (3.12, 0.153, 0.143), 0.021)
        for k in [-1, 1]:
            for z in [0.661, 0.725, 0.789, 0.853]:
                cylinder(
                    "Spring", bogie, gasket, (k * 0.544, -1.07, z), (k * 0.544, -1.07, z + 0.049), 0.164, 0.01, 12
                )
        box("Air spring", bogie, black, (0, -1.173, 0.619), (0.73, 0.15, 0.342), 0.025)
    for x, w in [(-9.09, 1.22), (-7.35, 2.063), (-5.44, 1.409)]:
        box("Equipment box", body, blue, (x, -0.683, 0.64), (w, 0.893, 0.626), 0.05)
        box("Access panel", body, gasket, (x, -1.143, 0.64), (w - 0.137, 0.031, 0.48), 0.014)
        for i in range(6):
            box("Grille", body, black, (x, -1.164, 0.507 + 0.047 * i), (w * 0.68, 0.03, 0.022))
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
