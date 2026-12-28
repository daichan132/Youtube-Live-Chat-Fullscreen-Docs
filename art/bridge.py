"""Riveted steel trusses and granite piers for the Seaside Line."""

from math import atan2, hypot

import bpy
from geometry import box, cylinder, group, material, slab, srgb
from scenery import SEA, SPAN, TRAVEL, trackwork
from surfaces import Shader


def finish(name, lo, hi, roughness=0.68, metalness=0.06, grain=3, wear=0.012, wet=False):
    mat = material(name, lo, 0.41, 0.006)
    s = Shader(mat.node_tree)
    uv = s.n("TexCoord").outputs["Object"]
    base = s.noise(uv, grain, 4, (1, 1, 0.54))
    fine = s.noise(uv, 31, 3)
    pits = s.ramp(fine, [(0.23, "53575a"), (0.56, "ececec"), (0.76, "ffffff")])
    patina = s.ramp(base, [(0.265, lo), (0.72, hi)])
    col = s.mix(0.44, patina, pits, "MULTIPLY")
    bs = s.nodes["Principled BSDF"]
    rough = s.map(fine, 0.31, 0.69, roughness - 0.135, min(0.96, roughness + 0.12))
    # Exposure, rain streaks and a separate roughness scale.
    track = s.n("TexCoord")
    track.object = bpy.data.objects["Passing track"]
    world = track.outputs["Object"]
    grit = s.noise(world, 85, 2.3, (1, 1, 1.3))
    streak = s.noise(world, 5.6, 4, (1.46, 1.46, 0.105), 0.19)
    dirt = s.math("MULTIPLY", s.map(streak, 0.31, 0.645, 0.15, 1), s.map(base, 0.68, 0.36, 0.1, 0.89))
    col = s.mix(s.math("MULTIPLY", dirt, 0.78), col, srgb("78684f"), "MULTIPLY")
    # Fine quartz grains and pinholes remain independent of the larger texture.
    col = s.mix(
        0.51,
        col,
        s.ramp(grit, [(0.24, "061b13"), (0.384, "c8c5c2"), (0.57, "fffefe"), (0.62, "fff8da")]),
        "MULTIPLY",
    )
    ao = s.n("AmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.193
    ao.samples = 3
    col = s.mix(0.51, col, ao.outputs["Color"], "MULTIPLY")
    rough = s.math("ADD", rough, s.map(grit, 0.31, 0.68, -0.085, 0.106))
    micro = s.bump(fine, wear, 0.54, s.bump(base, wear * 2, 0.53))
    micro = s.bump(grit, 0.0024, 0.62, micro)
    if metalness > 0.24:
        # Oxide blooms and flaking paint are rough dielectrics, exposed metal is smoother.
        stain = s.noise(world, 7, 4, (0.73, 1.2, 0.42))
        eaten = s.math("ADD", stain, s.map(grit, 0.29, 0.7, -0.117, 0.117))
        rust = s.map(eaten, 0.629, 0.739)
        colour = s.ramp(streak, [(0.25, "482821"), (0.46, "793d25"), (0.72, "a85d37")])
        col = s.mix(rust, col, colour)
        s.plug(s.math("MULTIPLY", s.math("SUBTRACT", 1, rust), metalness), bs.inputs["Metallic"])
        rough = s.math("ADD", rough, s.math("MULTIPLY", rust, 0.32))
        micro = s.bump(s.math("SUBTRACT", 1, rust), 0.0019, 0.72, micro)
    if wet:
        coord = s.n("NewGeometry")
        split = s.n("SeparateXYZ")
        s.plug(coord.outputs["Position"], split.inputs[0])
        level = s.math("ADD", split.outputs[2], s.math("MULTIPLY", s.math("SUBTRACT", base, 0.5), 0.32))
        band = s.map(level, SEA + 0.26, SEA + 0.045)
        # Damp porous stone spreads beyond the layer of reflective surface water.
        damp = s.map(level, SEA + 0.62, SEA + 0.094)
        seep = s.math("MULTIPLY", damp, s.map(streak, 0.256, 0.64, 0.37, 1.0))
        col = s.mix(seep, col, srgb("76513c"), "MULTIPLY")
        tide = s.math("ADD", level, s.map(fine, 0.3, 0.7, -0.088, 0.096))
        lichen = s.math(
            "MULTIPLY", s.map(tide, SEA + 0.36, SEA + 0.105), s.map(grit, 0.315, 0.72, 0.27, 0.825)
        )
        col = s.mix(lichen, col, s.ramp(fine, [(0.31, "283024"), (0.48, "46532a"), (0.62, "70804b")]))
        col = s.mix(band, col, srgb("405044"), "MULTIPLY")
        coat = s.map(tide, SEA + 0.2, SEA + 0.022, 0, 0.96)
        s.plug(coat, bs.inputs["Coat Weight"])
        bs.inputs["Coat IOR"].default_value = 1.333
        s.plug(s.map(grit, 0.32, 0.63, 0.073, 0.2), bs.inputs["Coat Roughness"])
        s.plug(s.bump(fine, 0.003, 0.38), bs.inputs["Coat Normal"])
        micro = s.bump(lichen, 0.014, 0.68, micro)
        rough = s.math("MULTIPLY", rough, s.map(level, SEA + 0.27, SEA + 0.04, 1, 0.28))
    s.plug(col, bs.inputs["Base Color"])
    s.plug(rough, bs.inputs["Roughness"])
    bs.inputs["Metallic"].default_value = metalness
    s.plug(micro, bs.inputs["Normal"])
    return mat


def railings(parent, x, length, mat, y, z, height=0.63, steps=8):
    for j in range(steps):
        dx = x + length * j / steps
        box("Railing upright", parent, mat, (dx, y, z + height / 2), (0.042, 0.039, height))
        box("Base plate", parent, mat, (dx, y, z + 0.018), (0.118, 0.12, 0.035))
    for h, r in [(height, 0.023), (height * 0.5, 0.013)]:
        cylinder("Handrail", parent, mat, (x, y, z + h), (x + length, y, z + h), r, count=9)


def beam(parent, mat, x, z, x1, z1, y, w, h):
    d = hypot(x - x1, z - z1)
    return box(
        "Brace",
        parent,
        mat,
        ((x + x1) / 2, y, (z + z1) / 2),
        (d, w, h),
        0.007,
        rot=(0, atan2(z - z1, x1 - x), 0),
    )


def viaduct():
    track = trackwork()
    # Weathered ties and check rails continue across every joint.
    dark = finish("Track steel", "302927", "76604b", 0.51, 0.55, 4, 0.003)
    for j in range(-1, 4):
        # Project the far edge out to carry the catenary post shoe.
        x = j * TRAVEL / 2 + 11.34
        box("Cantilevered mast base", track, dark, (x, 1.78, -0.564), (0.754, 1.28, 0.252), 0.019)
    for i in range(-4, 7):
        x = (i + 0.5) * SPAN
        for y in [-0.465, 0.465]:
            box("Guard", track, dark, (x, y, -0.095), (SPAN, 0.086, 0.093), 0.008)
            box(
                "Guard head",
                track,
                bpy.data.materials["Polished steel"],
                (x, y, -0.056),
                (SPAN, 0.093, 0.033),
                0.009,
            )

    iron = finish("Blue steel", "17232b", "425668", 0.42, 0.57, 5, 0.004)
    worn = finish("Lead grey", "333e41", "708084", 0.47, 0.48, 4, 0.006)
    nut = finish("Hot rivets", "795544", "c59872", 0.53, 0.61, 5, 0.003)
    g = finish("Granite footing", "525256", "b4afa5", 0.79, 0.1, 5, 0.01, True)
    for i in range(-3, 7):
        tr = group("Riveted span", track, (i * SPAN, 0, 0))
        for side in [-1, 1]:
            y = side * 1.238
            for z in [-0.407, -1.67]:
                box("Chord", tr, iron, (SPAN / 2, y, z), (SPAN, 0.24, 0.167), 0.014)
                for off in [-0.089, 0.089]:
                    box("Chord angle", tr, worn, (SPAN / 2, y, z + off), (SPAN, 0.294, 0.027))
            for j in range(8):
                a = j * SPAN / 8
                b = (j + 1) * SPAN / 8
                z, z1 = (-0.41, -1.667) if j % 2 else (-1.667, -0.41)
                beam(tr, iron, a, z, b, z1, y, 0.168, 0.174)
                beam(tr, worn, a, z, b, z1, y - 0.096, 0.042, 0.211)
                box("Vertical", tr, iron, (a, y, -1.04), (0.084, 0.131, 1.179))
                if side < 0:
                    pts = [
                        (a - 0.235, z),
                        (a + 0.235, z),
                        (a + 0.178, z + (0.22 if j % 2 == 0 else -0.22)),
                        (a - 0.178, z + (0.22 if j % 2 == 0 else -0.22)),
                    ]
                    slab("Gusset", tr, worn, (0, y - 0.127, 0), pts, 0.024, "y")
                    for off in [-0.116, 0, 0.116]:
                        cylinder(
                            "Rivet head",
                            tr,
                            nut,
                            (a + off, y - 0.128, z + (0.14 if j % 2 == 0 else -0.14)),
                            (a + off, y - 0.165, z + (0.14 if j % 2 == 0 else -0.14)),
                            0.024,
                            count=8,
                        )
            box("Bearing", tr, iron, (0, y, -1.845), (0.442, 0.31, 0.222), 0.015)
        for j in range(8):
            x = j * SPAN / 8
            box("Floor beam", tr, iron, (x, 0, -0.512), (0.105, 2.647, 0.319))
            if j == 0:
                beam(tr, iron, x, -0.55, x, -1.57, -1.232, 0.265, 0.102)
            box("Maintenance bracket", tr, worn, (x, -1.506, -0.362), (0.091, 0.883, 0.081))
            beam(tr, worn, x, -0.407, x + 0.17, -0.663, -1.575, 0.09, 0.051)
        for y in [-1.5, -1.66, -1.82]:
            box("Walkway", tr, worn, (SPAN / 2, y, -0.265), (SPAN, 0.153, 0.07))
        railings(tr, 0, SPAN, worn, -1.89, -0.283, 0.762, 8)
        for x in [0.16, SPAN - 0.16]:
            for z in [-0.383, -1.669]:
                box("Splice", tr, worn, (x, -1.389, z), (0.375, 0.047, 0.265), 0.012)
                for dx in [-0.13, 0, 0.13]:
                    for dz in [-0.061, 0.061]:
                        cylinder(
                            "Bolt", tr, nut, (x + dx, -1.413, z + dz), (x + dx, -1.46, z + dz), 0.025, count=6
                        )
        cylinder("Conduit", tr, worn, (0, -1.667, -0.455), (SPAN, -1.667, -0.455), 0.053, count=16)
        box("Pier cap", tr, g, (0, 0, -2.023), (1.28, 3.36, 0.212), 0.036)
        slab(
            "Ashlar pier",
            tr,
            g,
            (0, 0, 0),
            [(-0.54, -2.11), (0.54, -2.11), (0.786, -4.38), (-0.786, -4.38)],
            2.96,
            "y",
            0.049,
        )
        for k in range(4):
            box("Course", tr, g, (0, 0, -2.248 - 0.305 * k), (1.137 + 0.065 * k, 3.02, 0.285), 0.011)
