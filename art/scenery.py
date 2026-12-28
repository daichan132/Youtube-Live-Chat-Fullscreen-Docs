"""The bay and the steel bridge. Motion repeats after sixteen wheel revolutions."""

from math import exp, sin, tau
from random import Random

import bpy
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
from surfaces import bridge_finish

TRAVEL = tau * 16 * 0.432
SPAN = TRAVEL / 4
SEA = -3.06


def trackwork():
    metal = material("Steel", "344b57")
    rail = material("Polished steel", "969c98", 0.44)
    wood = material("Sleepers", "76564b")
    lit = material("Deck edging", "8faaa3")
    dark = material("Posts", "284359")
    bolt = material("Iron bolts", "457070")
    stone = material("Stonework", "b9a584")
    sand = material("Caution stripes", "fcc340")
    bridge_finish()
    bridge = group("Steel viaduct")
    track = group("Passing track", bridge)
    motion(track, "location", 0, f"-{TRAVEL}*@")
    # A full pier span repeats with the sleepers, so the surface grain follows the structure.
    length = SPAN
    for index in range(-5, 8):
        span = group("Running rails", track, (length * (index + 0.5), 0, 0))
        for y in [-0.73, 0.73]:
            box("Foot", span, metal, (0, y, -0.124), (length, 0.168, 0.029))
            box("Web", span, metal, (0, y, -0.069), (length, 0.061, 0.116))
            box("Rail", span, rail, (0, y, -0.021), (length, 0.086, 0.042), 0.007)
    for i in range(-45, 95):
        x = i * TRAVEL / 64
        box("Sleeper", track, wood, (x, 0, -0.22), (0.222, 2.83, 0.17), 0.016).pass_index = i % 64
        for s in [-1, 1]:
            box("Fastener", track, metal, (x, s * 0.73, -0.137), (0.151, 0.362, 0.062))
            for dy in [-0.112, 0.112]:
                cylinder(
                    "Dog spike",
                    track,
                    bolt,
                    (x, s * 0.73 + dy, -0.115),
                    (x, s * 0.73 + dy, -0.074),
                    0.039,
                    count=6,
                )
    # Real supports pass behind the car, tying the visual motion to the rails.
    for index in range(-4, 6):
        x = index * TRAVEL / 2 + 11.34
        p = group("Catenary", track, (x, 2.23, 0))
        box("Mast footing", p, metal, (0, -0.41, -0.52), (0.44, 1.24, 0.28), 0.025)
        box("Mast sole plate", p, lit, (0, 0, -0.34), (0.38, 0.38, 0.11), 0.01)
        cylinder("Mast", p, dark, (0, 0, -0.34), (0, 0, 6.989), 0.082, count=12)
        cylinder("Mast cap", p, lit, (0, 0, 6.808), (0, 0, 6.996), 0.105, count=12)
        box("Cross-arm", p, dark, (0, -1.098, 6.136), (0.103, 3.048, 0.09))
        tube("Outrigger", p, dark, [(0, 0, 6.817), (0, -2.575, 6.148)], 0.027, False, False)
        tube("Cantilever", p, dark, [(0, 0, 5.341), (0, -1.273, 6.136)], 0.039, False, False)
        for y in [-2.24, -0.49, 0.19]:
            for j in range(3):
                cylinder(
                    "Insulators",
                    p,
                    stone,
                    (0, y, 6.124 - 0.097 * j),
                    (0, y, 6.067 - 0.097 * j),
                    0.096,
                    count=12,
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
    return track


def water():
    """Distant sunset water for the side-on guide cover."""
    rig = group("Ripple coordinates", None, (12.6, -10.1, 0), rot=(0, 0, 0.895))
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


def ripples(tree, gradient, rig):
    """Crossing wave trains, a band of sun glitter and foam at the concrete piers."""
    link = tree.links.new

    def node(kind, label):
        n = tree.nodes.new("ShaderNode" + kind)
        n.name = n.label = label
        return n

    def wire(socket, v):
        if isinstance(v, (int, float, tuple)):
            socket.default_value = v
        else:
            link(v, socket)

    def calc(op, a, b=0):
        n = node("Math", op)
        n.operation = op
        wire(n.inputs[0], a)
        wire(n.inputs[1], b)
        return n.outputs[0]

    def remap(f, lo, hi, a=0, b=1):
        n = node("MapRange", "Falloff")
        for socket, value in zip(n.inputs, (f, lo, hi, a, b)):
            wire(socket, value)
        return n.outputs[0]

    def mix(f, a, b, op="MIX", name="Sea colour"):
        n = node("MixRGB", name)
        n.blend_type = op
        for socket, val in zip(n.inputs, (f, a, b)):
            wire(socket, val)
        return n.outputs[0]

    def coords(obj):
        n = node("TexCoord", obj.name)
        n.object = obj
        return n.outputs["Object"]

    def field(name, angle, scale, detail, rate):
        # The height and W coordinates trace a circle through 4D noise.
        obj = group(name, rot=(0, 0, angle))
        motion(obj, "location", 2, f"{SEA}+{rate}*cos(2*pi*@)")
        uv = node("VectorMath", name + " wavelengths")
        uv.operation = "MULTIPLY"
        link(coords(obj), uv.inputs[0])
        uv.inputs[1].default_value = scale
        n = node("TexNoise", name)
        n.noise_dimensions = "4D"
        link(uv.outputs[0], n.inputs["Vector"])
        n.inputs["Scale"].default_value = 1
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = 0.49
        n.inputs["Distortion"].default_value = 0.28
        n.inputs["W"].driver_add("default_value").driver.expression = f"{rate}*sin((frame-1)*2*pi/192)"
        return n.outputs["Fac"]

    swell = field("Ground swell", 0.65, (0.33, 0.96, 1), 1.8, 0.44)
    wind = field("Sea breeze", 1.09, (1.15, 3.75, 1), 1.5, 0.72)
    chop = field("Capillary waves", 0.82, (3.1, 8.5, 1), 1, 0.95)
    height = calc("ADD", swell, calc("ADD", calc("MULTIPLY", wind, 0.31), calc("MULTIPLY", chop, 0.085)))
    bump = node("Bump", "Wave slopes")
    bump.inputs["Strength"].default_value = 0.68
    bump.inputs["Distance"].default_value = 0.105
    link(height, bump.inputs["Height"])

    dist = tree.nodes["Camera Data"].outputs["View Distance"]
    near = remap(dist, 13, 62, 1, 0)
    body = mix(remap(swell, 0.34, 0.67), srgb("22829e"), srgb("dafff3"))
    sea = mix(remap(near, 0, 1, 0.24, 0.56), gradient.outputs[0], body, "MULTIPLY")
    facets = calc("ADD", calc("MULTIPLY", wind, 0.73), calc("MULTIPLY", chop, 0.27))
    sea = mix(remap(facets, 0.39, 0.68, 0, 0.24), sea, gradient.outputs[0], "ADD")

    # Refracted light is only visible on the shallow shelf near the camera.
    refract = node("VectorMath", "Refracted rays")
    refract.operation = "SCALE"
    link(bump.outputs["Normal"], refract.inputs[0])
    refract.inputs["Scale"].default_value = 2.25
    uv = node("VectorMath", "Sandbank")
    uv.operation = "ADD"
    link(coords(rig), uv.inputs[0])
    link(refract.outputs[0], uv.inputs[1])
    caustic = node("TexVoronoi", "Caustic network")
    caustic.feature = "DISTANCE_TO_EDGE"
    link(uv.outputs[0], caustic.inputs["Vector"])
    caustic.inputs["Scale"].default_value = 0.73
    focus = remap(caustic.outputs["Distance"], 0.115, 0.012, 0, 0.172)
    sea = mix(calc("MULTIPLY", focus, remap(dist, 12, 24, 1, 0)), sea, srgb("60fdda"), "ADD", "Shallows")
    # The brightest glints cluster in a short path towards the sun.
    split = node("SeparateXYZ", "Across the bay")
    link(coords(rig), split.inputs[0])
    ratio = calc("DIVIDE", split.outputs[0], calc("MAXIMUM", split.outputs[1], 1))
    path = remap(calc("ABSOLUTE", calc("SUBTRACT", ratio, 0.268)), 0.014, 0.19, 1, 0)
    sparkle = remap(facets, 0.623, 0.728, 0, 1.85)
    glint = calc("MULTIPLY", sparkle, remap(path, 0, 1, 0.062, 1))
    sea = mix(glint, sea, (1.91, 1.88, 1.61, 1), "ADD", "Sun glitter")

    # A signed distance to the repeated pier footprint anchors the wash to the track.
    local = node("SeparateXYZ", "Pier coordinates")
    link(coords(bpy.data.objects["Passing track"]), local.inputs[0])
    x = calc("PINGPONG", local.outputs[0], SPAN / 2)
    dx = calc("MAXIMUM", 0, calc("SUBTRACT", x, 0.38))
    dy = calc("MAXIMUM", 0, calc("SUBTRACT", calc("ABSOLUTE", local.outputs[1]), 1.49))
    radius = calc("SQRT", calc("ADD", calc("MULTIPLY", dx, dx), calc("MULTIPLY", dy, dy)))
    edge = calc("ADD", radius, remap(wind, 0.28, 0.72, -0.173, 0.173))
    sea = mix(remap(radius, 0.05, 0.78, 0.58, 0), sea, srgb("063449"), "MULTIPLY")
    ring = calc("ABSOLUTE", calc("SUBTRACT", edge, 0.41))
    crest = calc("ADD", remap(edge, 0.22, 0.085), remap(ring, 0.085, 0.016, 0, 0.68))
    froth = calc(
        "MULTIPLY", remap(facets, 0.399, 0.606), calc("MULTIPLY", crest, remap(radius, 0.43, 0.7, 1, 0))
    )
    sea = mix(froth, sea, srgb("affff6"), name="Foam")
    link(sea, tree.nodes["Emission"].inputs[0])


def horizon(*, clouds=False):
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
                sin(i * 0.19 + idx)
                + 0.68 * sin(i * 0.479 - idx)
                + 0.33 * sin(i * 1.21)
                + rng.uniform(-0.38, 0.38)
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
        # Build nested sunlit puffs on the cloud silhouettes.
        puffs = [(u, r, 0.12 * v, 0.78 * v) for u, r, v in centres]
        for u, r, v in centres:
            for k in range(9):
                t = rng.uniform(-0.96, 0.96)
                a = r * rng.uniform(0.18, 0.5)
                puffs.append((u + t * r, a, v * (0.10 + 0.67 * (1 - t * t) ** 0.5), a * w * d * 0.72 / h))
        for layer, mat in enumerate([cotton, mid, haze]):
            points = []
            for j in range(351):
                u = j / 350 - 0.5
                levels = [
                    base * (1 - layer * 0.22)
                    + r * (1 - layer * 0.26) * max(0, 1 - ((u - c) / width) ** 2) ** 0.5
                    for c, width, base, r in puffs
                    if abs(u - c) < width
                ]
                y = max(levels, default=0)
                y *= min(1, (0.5 - abs(u)) * 16)
                y += rng.uniform(0, 0.014)
                points.append((x + u * w + 0.009 * layer * w, z + y * h))
            skyline("Cloud bank", mat, d - layer * 0.28, points, z - 0.14)
        for i in range(12):
            a = x + rng.uniform(-0.5, 0.5) * w
            b = a + rng.uniform(0.03, 0.37) * w
            y = z + rng.uniform(-0.09, 0.16) * h
            skyline(
                "Wind shear",
                rng.choice([cotton, haze, mid]),
                d - 0.83,
                [(a, y), (a + 0.47 * (b - a), y + rng.uniform(0.004, 0.032) * h), (b, y)],
                y - 0.001 * h,
            )

    if clouds:
        cloud(0.013, 19, 0.32, 29)
        cloud(0.317, 30, 0.203, 12)
        cloud(0.71, 17, 0.412, 42)
        cloud(1.023, 28, 0.296, 29)
        for i in range(13):
            y = rng.uniform(18, 71)
            a = rng.uniform(-0.145, 1.04)
            b = a + rng.uniform(0.012, 0.119)
            skyline(
                "Cirrus",
                mid,
                334,
                [(a, y), (a + (b - a) * 0.64, y + rng.uniform(0.1, 0.46)), (b, y + 0.035)],
                y - 0.048,
            )

    # A small lateen sail and its wake give the water a sense of scale.
    for i, (x, d, k) in enumerate([(0.747, 103, 0.86), (0.969, 114, 0.61)]):
        boat = group("Sailing boat", rig, (offset(x, d), d, SEA))
        boat.scale = (k, k, k)
        motion(boat, "rotation_euler", 1, f".082*sin((3*@+{i}*.271)*2*pi)")
        slab(
            "Hull",
            boat,
            pastel,
            (0, 0, 0),
            [(-1.34, 0.42), (1.43, 0.42), (1.02, 0.02), (-1.11, 0.02)],
            0.82,
            "y",
        )
        box("Stripe", boat, roof, (0, -0.421, 0.253), (2.35, 0.053, 0.088))
        cylinder("Mast", boat, roof, (-0.16, 0, 0.39), (-0.16, 0, 4.11), 0.024, count=8)
        slab(
            "Mainsail", boat, pastel, (0, 0, 0), [(-0.29, 0.744), (-0.29, 3.961), (-1.458, 0.746)], 0.075, "y"
        )
        slab("Jib", boat, cotton, (0, 0, 0), [(-0.038, 0.743), (1.193, 0.85), (-0.037, 3.33)], 0.052, "y")
        slab("Burgee", boat, roof, (0, 0, 0), [(-0.16, 3.832), (0.704, 4.004), (-0.16, 4.112)], 0.068, "y")
        for side in (-1, 1):
            tube(
                "Wake",
                boat,
                mid,
                [
                    (1, 0, 0.035, 0.1),
                    (-0.3, side * 0.34, 0.038, 1),
                    (-1.7, side * 0.61, 0.034, 0.59),
                    (-3.9, side * 0.92, 0.032, 0.02),
                ],
                0.045,
            )
    # Lateral marks on the approach to the harbour.
    for j, u in enumerate([0.723, 0.872, 0.93]):
        d = 38 + j * 7
        buoy = group("Buoy", rig, (offset(u, d), d, SEA))
        motion(buoy, "rotation_euler", 1, f".195*sin(12*pi*@+{j * 2})")
        lathe("Float", buoy, roof, [(0, 0.174), (0.139, 0.147), (0.235, 0.071)], count=12, axis="z")
        cylinder("Signal", buoy, pastel, (0, 0, 0.13), (0, 0, 0.339), 0.042, count=8)
    return rig
