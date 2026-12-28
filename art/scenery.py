"""The bay and the steel bridge. Motion repeats after sixteen wheel revolutions."""

from math import exp, sin, tau
from random import Random

from geometry import (
    box,
    cylinder,
    group,
    ink,
    lathe,
    material,
    mesh,
    motion,
    slab,
    srgb,
    tube,
)

TRAVEL = tau * 16 * 0.432
SEA = -3.06


def viaduct():
    metal = material("Steel", "344b57")
    rail = material("Polished steel", "818884", 0.38)
    wood = material("Sleepers", "76564b")
    bed = material("Roadbed", "516178")
    lit = material("Deck edging", "8faaa3")
    top = material("Main girders", "227c7d")
    brace = material("Ribs", "398f88")
    dark = material("Posts", "284359")
    bolt = material("Iron bolts", "457070")
    stone = material("Stonework", "b9a584")
    sand = material("Caution stripes", "fcc340")
    bridge = group("Steel viaduct")
    track = group("Passing track", bridge)
    motion(track, "location", 0, f"-{TRAVEL}*@")
    for y in [-0.73, 0.73]:
        box("Foot", bridge, metal, (-4, y, -0.124), (168, 0.168, 0.029))
        box("Web", bridge, metal, (-4, y, -0.069), (168, 0.061, 0.116))
        box("Rail", bridge, rail, (-4, y, -0.021), (168, 0.086, 0.042), 0.007)
    box("Ballast", bridge, bed, (-4, 0, -0.408), (168, 3.19, 0.232))
    box("Bridge deck", bridge, metal, (-4, 0, -0.557), (168, 3.62, 0.205))
    for side in [-1, 1]:
        for z in [-0.313, -1.38]:
            box("Flange", bridge, top, (-4, side * 1.634, z), (168, 0.29, 0.118))
        box("Girder web", bridge, top, (-4, side * 1.553, -0.855), (168, 0.092, 1.047))
        box("Cap", bridge, lit, (-4, side * 1.65, -0.231), (168, 0.275, 0.062))
    for i in range(-45, 95):
        x = i * TRAVEL / 64
        box("Sleeper", track, wood, (x, 0, -0.22), (0.222, 2.83, 0.17))
        for s in [-1, 1]:
            box("Fastener", track, metal, (x, s * 0.73, -0.137), (0.151, 0.362, 0.062))
    for i in range(-13, 26):
        x = i * TRAVEL / 16
        box("Stiffener", track, brace, (x, -1.699, -0.852), (0.09, 0.187, 0.944))
        for z in [-0.498, -0.843, -1.204]:
            cylinder("Rivet", track, bolt, (x, -1.788, z), (x, -1.822, z), 0.031, count=10)
        for dx in [-0.208, 0.208]:
            box("Side strap", track, brace, (x + dx, -1.608, -0.858), (0.059, 0.087, 1.007))
        if i % 4 == 0:
            box("Pier cap", track, stone, (x, 0, -1.56), (1.061, 3.52, 0.248), 0.035)
            box("Concrete pier", track, bed, (x, 0, -3.006), (0.882, 3.099, 2.739), 0.055)
            for side in [-1, 1]:
                box(
                    "Bearing",
                    track,
                    metal,
                    (x - 0.49 * side, -1.59, -1.26),
                    (0.061, 0.26, 1.145),
                    rot=(0, -side * 0.71, 0),
                )

    # Real supports pass behind the car, tying the visual motion to the rails.
    for index in range(-4, 6):
        x = index * TRAVEL / 2 + 11.34
        p = group("Catenary", track, (x, 2.23, 0))
        cylinder("Mast", p, dark, (0, 0, -1.04), (0, 0, 6.989), 0.082, count=12)
        cylinder("Mast cap", p, lit, (0, 0, 6.808), (0, 0, 6.996), 0.105, count=12)
        box("Cross-arm", p, dark, (0, -1.098, 6.136), (0.103, 3.048, 0.09))
        tube("Outrigger", p, dark, [(0, 0, 6.817), (0, -2.575, 6.148)], 0.027, False, False)
        tube("Cantilever", p, dark, [(0, 0, 5.341), (0, -1.273, 6.136)], 0.039, False, False)
        for y in [-2.24, -0.49, 0.19]:
            for j in range(3):
                cylinder(
                    "Insulators", p, stone, (0, y, 6.124 - 0.097 * j), (0, y, 6.067 - 0.097 * j), 0.096, count=12
                )
        cylinder("Supply", p, dark, (0, -2.24, 6.16), (0, -2.24, 5.737), 0.032, count=10)
        for j in range(3):
            cylinder("Stripe", p, sand, (0, 0, 0.421 + j * 0.33), (0, 0, 0.57 + j * 0.33), 0.091, count=12)
        # One repeating span of feeder and messenger wire.
        for y, z in [(0, 6.61), (2.4, 5.96)]:
            tube(
                "Feeder span",
                track,
                dark,
                [(x + j * TRAVEL / 48, y, z - 0.466 + 0.466 * ((j - 12) / 12) ** 2) for j in range(25)],
                0.014,
                False,
                False,
            )
        for f in [4 / 48, 12 / 48, 20 / 48]:
            tube(
                "Dropper",
                track,
                dark,
                [(x + f * TRAVEL, 0, 5.77), (x + f * TRAVEL, 0, 6.144 + 7.456 * (f - 0.25) ** 2)],
                0.008,
                False,
                False,
            )
    box("Contact wire", bridge, dark, (0, 0, 5.77), (190, 0.024, 0.026))
    return bridge


def water():
    rig = group("Ripple coordinates", rot=(0, 0, 0.895))
    m = ink("Lapiz to turquoise", "118eaa")
    tree = m.node_tree
    depth = tree.nodes.new("ShaderNodeCameraData")
    distance = tree.nodes.new("ShaderNodeMath")
    distance.operation = "DIVIDE"
    distance.inputs[1].default_value = 191
    tree.links.new(depth.outputs["View Distance"], distance.inputs[0])
    gradient = tree.nodes.new("ShaderNodeValToRGB")
    colors = gradient.color_ramp.elements
    colors[0].color = srgb("5adbb7")
    colors[1].color = srgb("428ebc")
    for d, color in [(0.119, "0eb8b5"), (0.222, "0a9fba"), (0.52, "157eb0")]:
        colors.new(d).color = srgb(color)
    tree.links.new(distance.outputs[0], gradient.inputs[0])
    tree.links.new(gradient.outputs[0], tree.nodes["Emission"].inputs[0])
    ripples(tree, gradient, rig)
    box("Ocean", None, m, (0, 0, SEA - 0.5), (2340, 2340, 1))
    # Shadow under the span and small ripples at each pier.
    shadow = ink("Deck shadow", "097482")
    tint = ink("Reflections", "028797")
    flicker = ink("Foam", "8ae5d7")
    box("Deck shadow", None, shadow, (-5, 0.38, SEA + 0.015), (150, 2.74, 0.013))
    box("Reflected edge", None, tint, (-5, -1, SEA + 0.019), (150, 0.39, 0.015))
    shade = group("Reflections")
    motion(shade, "location", 0, f"-{TRAVEL}*@")
    rng = Random(1132)
    for index in range(-4, 6):
        x = index * TRAVEL / 4
        for i in range(14):
            y = rng.uniform(-2.59, -1.37)
            shift = rng.uniform(-1.01, 0.728)
            k = rng.uniform(0.122, 0.496)
            mat = rng.choice([tint, shadow, tint])
            if i % 4 == 0:
                mat = flicker
            box("Eddy", shade, mat, (x + shift, y, SEA + 0.035), (k, 0.066, 0.011), rot=(0, 0, 0.67))
        for i in range(5):
            x1 = x + rng.uniform(-4, 4)
            box(
                "Dark ripples",
                shade,
                tint,
                (x1, -1.27, SEA + 0.025),
                (rng.uniform(0.296, 1.485), 0.121, 0.011),
                rot=(0, 0, 0.67),
            )


def scenery(cam):
    viaduct()
    water()
    return horizon(cam)


def ripples(tree, gradient, rig):
    """Wind ruffles the water. A loop through a 4D noise field avoids a cut."""
    nodes = tree.nodes
    link = tree.links.new
    coord = nodes.new("ShaderNodeTexCoord")
    coord.object = rig
    stretch = nodes.new("ShaderNodeVectorMath")
    stretch.operation = "MULTIPLY"
    link(coord.outputs["Object"], stretch.inputs[0])
    stretch.inputs[1].default_value = (1, 5.8, 1)
    wave = nodes.new("ShaderNodeTexNoise")
    wave.noise_dimensions = "4D"
    link(stretch.outputs[0], wave.inputs["Vector"])
    wave.inputs["Scale"].default_value = 0.39
    wave.inputs["Detail"].default_value = 2.6
    wave.inputs["Roughness"].default_value = 0.53
    wave.inputs["Distortion"].default_value = 0.23
    wave.inputs["W"].driver_add("default_value").driver.expression = "0.40*sin((frame-1)*2*pi/192)"
    rig.driver_add("location", 2).driver.expression = f"{SEA}+.87*cos((frame-1)*2*pi/192)"
    ramp = nodes.new("ShaderNodeValToRGB")
    link(wave.outputs["Fac"], ramp.inputs[0])
    elements = ramp.color_ramp.elements
    elements[0].color = srgb("428aa6")
    elements[1].color = srgb("fffae6")
    for t, col in [(0.384, "2479aa"), (0.407, "79c5ce"), (0.568, "a4d6e0"), (0.604, "d3fffd"), (0.675, "e4ffff")]:
        elements.new(t).color = srgb(col)
    mix = nodes.new("ShaderNodeMixRGB")
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 0.38
    link(gradient.outputs[0], mix.inputs[1])
    link(ramp.outputs[0], mix.inputs[2])
    shimmer = nodes.new("ShaderNodeMapRange")
    link(wave.outputs["Fac"], shimmer.inputs[0])
    shimmer.inputs["From Min"].default_value = 0.644
    shimmer.inputs["From Max"].default_value = 0.744
    light = nodes.new("ShaderNodeMixRGB")
    link(shimmer.outputs[0], light.inputs[0])
    link(mix.outputs[0], light.inputs[1])
    light.inputs[2].default_value = srgb("e4fff7")
    link(light.outputs[0], tree.nodes["Emission"].inputs[0])


def horizon(cam):
    """Layer cut-paper coastline silhouettes in a camera-aligned reference frame."""
    rig = group("Atmosphere", None, (12.6, -10.1, 0), (0, 0, 0.895))
    rng = Random(461)

    def offset(f, d):
        return (f - 0.454) * d * (36 / 39.8)

    def skyline(name, mat, d, points, base=SEA - 2):
        verts = [(offset(x, d), d, z) for x, z in points]
        verts += [(verts[-1][0], d, base), (verts[0][0], d, base)]
        return mesh(name, rig, mat, verts, [list(reversed(range(len(verts))))], smooth=False)

    for idx, (d, tone, amp, peaks) in enumerate(
        [
            (
                591,
                "8cc3d1",
                0.79,
                [
                    (0.187, 0.044, 0.156),
                    (0.359, 0.022, 0.066),
                    (0.505, 0.012, 0.078),
                    (0.823, 0.033, 0.114),
                    (0.981, 0.077, 0.089),
                ],
            ),
            (
                454,
                "569fbf",
                0.6,
                [
                    (0.034, 0.063, 0.18),
                    (0.302, 0.023, 0.051),
                    (0.443, 0.014, 0.042),
                    (0.831, 0.021, 0.062),
                    (0.98, 0.05, 0.073),
                ],
            ),
            (
                288,
                "327ca0",
                0.46,
                [
                    (-0.027, 0.061, 0.139),
                    (0.218, 0.019, 0.079),
                    (0.388, 0.008, 0.034),
                    (0.816, 0.012, 0.032),
                    (0.904, 0.048, 0.063),
                    (1.05, 0.03, 0.122),
                ],
            ),
            (
                202,
                "256881",
                0.2,
                [
                    (-0.047, 0.064, 0.121),
                    (0.12, 0.036, 0.065),
                    (0.321, 0.014, 0.078),
                    (0.907, 0.014, 0.043),
                    (1.1, 0.081, 0.126),
                ],
            ),
        ]
    ):
        line = []
        for i in range(-45, 294):
            x = i / 240
            level = sum(height * exp(-(((x - centre) / span) ** 2)) for centre, height, span in peaks)
            detail = (
                sin(i * 0.19 + idx) + 0.68 * sin(i * 0.479 - idx) + 0.33 * sin(i * 1.21) + rng.uniform(-0.38, 0.38)
            )
            line.append((x, SEA - 0.57 + level * d + amp * detail))
        skyline("Headland " + str(idx + 1), ink(tone, tone), d, line)

    pastel = ink("Salt white", "fff7e4")
    roof = ink("Tiles", "bd623c")
    coastal = ink("Mist blue", "c2dcd7")
    for i in range(100):
        x = rng.uniform(-0.1, 0.46)
        d = rng.uniform(160, 190)
        w = rng.uniform(0.21, 1.84)
        h = rng.uniform(0.37, 1.67) if x < 0.36 else rng.uniform(0.18, 0.76)
        box("Harbour", rig, rng.choice([coastal, coastal, pastel]), (offset(x, d), d, SEA + h / 2), (w, 1, h))
        if rng.random() < 0.32:
            box("Tiles", rig, roof, (offset(x, d), d, SEA + h), (w + 0.14, 1.1, 0.24))

    cotton = ink("High cloud", "fffbea")
    haze = ink("Cloud base", "c2e6f0")
    mid = ink("Thin cloud", "ecfafa")

    def cloud(x, z, w, h, d=307):
        centres = [
            (rng.uniform(-0.39, 0.39), rng.uniform(0.061, 0.134), rng.uniform(0.11, 0.22)) for _ in range(23)
        ]
        centres.extend(
            [
                (-0.29, 0.14, 0.32),
                (-0.17, 0.146, 0.47),
                (0.08, 0.105, 0.91),
                (0.17, 0.078, 0.62),
                (-0.033, 0.128, 0.714),
                (0.302, 0.093, 0.403),
            ]
        )
        points = [(x - w / 2, z)]
        for j in range(280):
            u = j / 280 - 0.5
            y = max(v * max(0, 1 - ((u - c) / r) ** 2) ** 0.5 for c, r, v in centres)
            y += rng.uniform(0, 0.018)
            points.append((x + u * w, z + y * h))
        points.append((x + w / 2, z))
        skyline("Summer cloud", cotton, d, points, z - 0.22)
        band = [(cx, max(z + (cy - z) * 0.55, z + 0.16)) for cx, cy in points]
        skyline("Lower shadow", haze, d - 0.16, band, z - 0.32)
        for i in range(12):
            a = x + rng.uniform(-0.5, 0.5) * w
            b = a + rng.uniform(0.03, 0.37) * w
            y = z + rng.uniform(-0.09, 0.16) * h
            skyline(
                "Wind shear",
                rng.choice([cotton, haze, mid]),
                d - 0.34,
                [(a, y), (b, y + 0.004 * h)],
                y - rng.uniform(0.004, 0.032) * h,
            )

    cloud(0.013, 19, 0.306, 22)
    cloud(0.317, 30, 0.203, 12)
    cloud(0.736, 14, 0.386, 32)
    cloud(1.023, 28, 0.296, 29)
    for i in range(13):
        y = rng.uniform(18, 71)
        a = rng.uniform(-0.145, 1.04)
        b = a + rng.uniform(0.012, 0.119)
        skyline("Cirrus", mid, 334, [(a, y), (b, y + 0.19)], y - rng.uniform(0.067, 0.49))

    # A small lateen sail and its wake give the water a sense of scale.
    for i, (x, d, k) in enumerate([(0.593, 82, 0.94), (0.78, 149, 0.63), (0.939, 125, 0.96)]):
        boat = group("Sailing boat", rig, (offset(x, d), d, SEA))
        boat.scale = (k, k, k)
        motion(boat, "rotation_euler", 1, f".082*sin((3*@+{i}*.271)*2*pi)")
        slab(
            "Hull", boat, pastel, (0, 0, 0), [(-1.34, 0.42), (1.43, 0.42), (1.02, 0.02), (-1.11, 0.02)], 0.82, "y"
        )
        box("Stripe", boat, roof, (0, -0.421, 0.253), (2.35, 0.053, 0.088))
        cylinder("Mast", boat, roof, (-0.16, 0, 0.39), (-0.16, 0, 4.11), 0.024, count=8)
        slab("Mainsail", boat, pastel, (0, 0, 0), [(-0.29, 0.744), (-0.29, 3.961), (-1.458, 0.746)], 0.075, "y")
        slab("Jib", boat, cotton, (0, 0, 0), [(-0.038, 0.743), (1.193, 0.85), (-0.037, 3.33)], 0.052, "y")
        slab("Burgee", boat, roof, (0, 0, 0), [(-0.16, 3.832), (0.704, 4.004), (-0.16, 4.112)], 0.068, "y")
        box("Wake", boat, mid, (-1.3, 0, 0.028), (5.8, 0.516, 0.043))
    # Lateral marks on the approach to the harbour.
    for j, u in enumerate([0.723, 0.872, 0.93]):
        d = 38 + j * 7
        buoy = group("Buoy", rig, (offset(u, d), d, SEA))
        motion(buoy, "rotation_euler", 1, f".195*sin(12*pi*@+{j * 2})")
        lathe("Float", buoy, roof, [(0, 0.174), (0.139, 0.147), (0.235, 0.071)], count=12, axis="z")
        cylinder("Signal", buoy, pastel, (0, 0, 0.13), (0, 0, 0.339), 0.042, count=8)
    return rig
