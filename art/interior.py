"""The near-side windows are open frames, with a glazed cab and a lit saloon."""

from math import pi

from geometry import box, cylinder, group, ink, lathe, mesh, motion, outline, slab, srgb, tube


def surround(name, body, mat, at, size, aperture, axis, depth, radius=0.055):
    """Join the outer and inner loops of a window pressing including its reveals."""
    width, height, corner = size
    w, h, dz = aperture
    rim = outline(width, height, max(corner, 0.001))
    opening = [(x, z + dz) for x, z in outline(w, h, radius)]
    rings = []
    for loop, d in [(rim, 0), (opening, 0), (opening, -depth), (rim, -depth)]:
        rings.extend([(d, x, z) if axis == "x" else (x, -d, z) for x, z in loop])
    n = len(rim)
    faces = []
    for i in range(4):
        a, b = i * n, (i + 1) % 4 * n
        for j in range(n):
            k = (j + 1) % n
            faces.append((a + j, a + k, b + k, b + j))
    mesh(name, body, mat, rings, faces, at, smooth=False)


def glazing(night, cab=False):
    """Tint transmitted light and add a restrained grazing reflection."""
    m = ink("Cab safety glass" if cab else "Saloon glazing", "254459")
    tree = m.node_tree
    link = tree.links.new
    clear = tree.nodes.new("ShaderNodeBsdfTransparent")
    tint = ("8395b7" if cab else "fff1db") if night else ("bbd6e3" if cab else "9dcbd6")
    clear.inputs[0].default_value = srgb(tint)
    coord = tree.nodes.new("ShaderNodeTexCoord")
    split = tree.nodes.new("ShaderNodeSeparateXYZ")
    link(coord.outputs["Generated"], split.inputs[0])
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    link(split.outputs["Z"], ramp.inputs[0])
    colors = ramp.color_ramp.elements
    colors[0].color = srgb("091824" if night else "102532")
    colors[1].color = srgb("243348" if night else "537b94")
    colors.new(0.47).color = srgb("0a1826" if night else "102d42")
    colors.new(0.53).color = srgb("1f314d" if night else "284860")
    link(ramp.outputs[0], tree.nodes["Emission"].inputs[0])
    reflection = tree.nodes.new("ShaderNodeBsdfAnisotropic")
    reflection.inputs["Roughness"].default_value = 0.045
    reflection.inputs["Color"].default_value = srgb("434966" if night else "4e626f")
    result = clear
    for layer in [tree.nodes["Emission"], reflection]:
        mix = tree.nodes.new("ShaderNodeAddShader")
        link(result.outputs[0], mix.inputs[0])
        link(layer.outputs[0], mix.inputs[1])
        result = mix
    # The pane has two faces. Only the entering ray sees the coating.
    surface = tree.nodes.new("ShaderNodeMixShader")
    link(tree.nodes.new("ShaderNodeNewGeometry").outputs["Backfacing"], surface.inputs[0])
    link(result.outputs[0], surface.inputs[1])
    link(tree.nodes.new("ShaderNodeBsdfTransparent").outputs[0], surface.inputs[2])
    link(surface.outputs[0], tree.nodes["Material Output"].inputs[0])
    return m


def saloon(body, night, frame):
    inside = group("Evening local" if night else "Coastal local", body)
    panel = ink("Birch panelling", "eea851" if night else "415863")
    paint = ink("Window lining", "9c542d" if night else "162f42")
    far = ink("Far windows", "99593b" if night else "568a99")
    lamp = ink("Saloon lights", "fff8bd" if night else "b6d4db", 2.25 if night else 0.48)
    rail = ink("Warm rails", "ad5d35" if night else "7797a0")
    band = ink("Leather", "73402d" if night else "1b3741")
    handle = ink("Ivory grips", "fff5c4" if night else "acc9c3")
    bench = ink("Moquette", "a04b32" if night else "174b55")
    trim = ink("Bench piping", "f1975c" if night else "387984")
    box("Ceiling", inside, panel, (-7.3, 0, 3.59), (14.25, 2.68, 0.08))
    box("Offside wall", inside, panel, (-7.3, 1.34, 2.82), (14.16, 0.1, 1.55))
    box("Rear cab", inside, frame, (-14.46, 0, 2.84), (0.25, 2.6, 1.52))
    for x in [-12.23, -10.55, -8.92, -7.29, -5.66, -4.03, -2.37]:
        for dx in (-0.36, 0.36):
            for y, mat, w, h in [(1.275, paint, 0.73, 1.15), (1.25, far, 0.65, 1.06)]:
                slab("Opposite window", inside, mat, (x + dx, y, 2.81), outline(w, h, 0.055), 0.025, "y")
        box("Ceiling strip", inside, lamp, (x, -0.21, 3.495), (1.51, 0.14, 0.08), 0.023)
        cylinder("Stanchion", inside, rail, (x + 0.79, 0.58, 2.09), (x + 0.79, 0.58, 3.55), 0.022)
    cab_back = ink("Cab bulkhead", "4d4251" if night else "476679")
    for x in [-13.16, -1.43]:
        box("Partition", inside, cab_back, (x, 0, 2.81), (0.07, 2.68, 1.52))
        for y in [-0.815, 0, 0.815]:
            box("Partition glass", inside, paint, (x + 0.05, y, 2.8), (0.025, 0.59, 1.12), 0.01)
    cylinder("Suspension rail", inside, rail, (-12.98, -0.72, 3.38), (-1.48, -0.72, 3.38), 0.027)
    for i in range(25):
        x = -12.72 + i * 0.456
        strap = group("Swaying strap", inside, (x, -0.72, 3.38))
        motion(strap, "rotation_euler", 1, f".055*sin(10*pi*@+{i * 0.16})+.023*sin(16*pi*@)")
        cylinder("Strap", strap, band, (0, 0, 0), (0, 0, -0.245), 0.012, count=8)
        tube(
            "Handle",
            strap,
            handle,
            [(0, 0, -0.24), (0.06, 0, -0.31), (0, 0, -0.37), (-0.06, 0, -0.31)],
            0.014,
            True,
        )
    for y in [-1.18, 1.11]:
        box("Bench", inside, bench, (-7.3, y, 2.16), (7.96, 0.2, 0.32), 0.055)
        box("Piping", inside, trim, (-7.3, y, 2.317), (7.81, 0.12, 0.036), 0.016)
    # Seated passengers, in silhouette against the opposite side of the car.
    hair = ink("Hair", "522f29" if night else "0d1b29")
    skin = ink("Faces in shadow", "b0734b" if night else "887060")
    navy = ink("Conductor navy", "192536" if night else "132333")
    coats = [
        ink("Cardigan", col)
        for col in (["87342e", "434052", "653435"] if night else ["273349", "583434", "212e38"])
    ]

    def figure(x, y, coat, turn, driver=False):
        person = group("Motorman" if driver else "Traveller", inside, (x, y, 2.07), (0, 0, turn))
        lathe(
            "Shoulders",
            person,
            coat,
            [(0, 0.155, 0.222), (0.332, 0.13, 0.215), (0.412, 0.086, 0.135), (0.441, 0.069, 0.074)],
            axis="z",
            count=16,
        )
        lathe(
            "Profile",
            person,
            skin,
            [(0.415, 0.057), (0.488, 0.084), (0.568, 0.112), (0.648, 0.093), (0.68, 0.048)],
            (0.039, 0, 0),
            axis="z",
            count=16,
        )
        lathe(
            "Hair",
            person,
            hair,
            [(0.492, 0.07), (0.548, 0.111), (0.639, 0.122), (0.691, 0.087), (0.71, 0.032)],
            (-0.005, 0, 0),
            axis="z",
            count=16,
        )
        for s in [-1, 1]:
            cylinder("Eye", person, hair, (0.134, 0.043 * s, 0.566), (0.149, 0.043 * s, 0.566), 0.012, count=10)
        if driver:
            slab(
                "Collar",
                person,
                handle,
                (0.125, 0, 0.35),
                [(-0.075, 0.067), (0, -0.024), (0.075, 0.067)],
                0.032,
                "x",
            )
            lathe(
                "Service cap", person, navy, [(0.626, 0.129), (0.685, 0.16), (0.72, 0.149)], axis="z", count=20
            )
            box("Visor", person, navy, (0.115, 0, 0.626), (0.225, 0.236, 0.032), 0.013)
            cylinder("Cap badge", person, lamp, (0.15, 0, 0.68), (0.161, 0, 0.68), 0.014)
            for s in [-1, 1]:
                tube(
                    "Sleeve",
                    person,
                    coat,
                    [(0, s * 0.173, 0.34), (0.08, s * 0.232, 0.15), (0.346, s * 0.192, 0.185)],
                    0.061,
                )

    for i, (x, y) in enumerate(
        [(-10.82, -0.97), (-10.34, -0.97), (-8.21, 0.84), (-6.91, -0.95), (-4.09, 0.88)]
    ):
        figure(x, y, coats[i % 3], (1 if y < 0 else -1) * pi / 2 + 0.25 * (-1) ** i)
    figure(-0.65, -0.33, navy, -0.08, True)
    box("Console", inside, frame, (-0.193, -0.62, 2.211), (0.345, 1.04, 0.291), 0.038)
    box("Timetable", inside, handle, (-0.115, 0.665, 2.32), (0.039, 0.275, 0.198), 0.014, rot=(0, 0.18, 0))
