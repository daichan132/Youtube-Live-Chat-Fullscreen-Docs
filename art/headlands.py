"""The outer breakwater, cottages and lantern, in the train camera's coastal reference frame."""

from itertools import pairwise
from math import cos, sin, tau
from random import Random

import bmesh
import bpy
from geometry import add, box, cylinder, group, ink, lathe, material, slab, tube


def headlands(rig, sea, portrait, night):
    rng = Random(27)
    stone = material("Granite", "658fa2")
    sage = material("Cypress", "53908c")
    pine = material("Sea pine", "387484")
    ivory = material("Limewash", "fff5dc")
    red = material("Signal red", "ed5443")
    tile = material("Fired clay", "cd7054")
    steel = material("Painted steel", "345164")
    glass = ink("Glazing", "ffd991" if night else "6790a0")
    light = ink("Lantern", "fff5ae" if night else "ffed9e", 5 if night else 1)

    def hut(parent, x, y, z, size, turn, roof):
        home = group("Harbour cottage", parent, at=(x, y, z), rot=(0, 0, turn))
        home.scale = (size,) * 3
        slab("Gable", home, ivory, (0, 0, 0), [(-1, 0), (1, 0), (1, 1.35), (0, 1.99), (-1, 1.35)], 2.84, "y")
        for side in [-1, 1]:
            box("Tiles", home, roof, (side * 0.58, 0, 1.68), (1.39, 3.12, 0.14), rot=(0, side * 0.57, 0))
            for hy in [-0.78, 0.45]:
                box("Window", home, glass, (side, hy, 0.76), (0.06, 0.41, 0.58))
        box("Door", home, steel, (-0.3, -1.42, 0.54), (0.52, 0.08, 1.08))
        box("Attic window", home, glass, (0.39, -1.42, 1.03), (0.39, 0.07, 0.42))
        box("Chimney", home, ivory, (-0.52, 0.8, 1.92), (0.34, 0.31, 0.81))

    def lighthouse(parent):
        tower = group("Shiomi light", parent, at=(0, -0.5, 0.76))
        lathe("Plinth", tower, steel, [(0, 1.92), (0.35, 1.92), (0.7, 1.54)], axis="z")
        for i, mat in enumerate([ivory, red, ivory, red, ivory]):
            z = 0.7 + i * 1.5
            lathe("Band", tower, mat, [(z, 1.5 - 0.105 * i), (z + 1.5, 1.395 - 0.105 * i)], axis="z")
            if i % 2 == 0:
                box("Light", tower, steel, (0.24, 0.105 * i - 1.4, z + 0.7), (0.35, 0.25, 0.68))
        lathe("Gallery", tower, steel, [(8.2, 0.98), (8.54, 1.58), (8.74, 1.58)], axis="z")
        lathe("Optic", tower, light, [(8.74, 0.83), (10.3, 0.83)], axis="z")
        lathe("Cap", tower, red, [(10.3, 1.16), (10.48, 1.16), (11.22, 0.1)], axis="z")
        cylinder("Rod", tower, steel, (0, 0, 11.15), (0, 0, 11.98), 0.055)
        rim = [(1.51 * cos(tau * i / 12), 1.51 * sin(tau * i / 12), 9.4) for i in range(12)]
        for x, y, z in rim:
            cylinder("Baluster", tower, steel, (x, y, 8.65), (x, y, z), 0.048, count=8)
            cylinder(
                "Mullion",
                tower,
                steel,
                (x * 0.56, y * 0.56, 8.7),
                (x * 0.56, y * 0.56, 10.34),
                0.045,
                count=8,
            )
        tube("Handrail", tower, steel, rim, 0.062, loop=True)

    # Reuse three low-poly meshes along both sea walls.
    rocks = []
    hull = bmesh.new()
    bmesh.ops.create_icosphere(hull, subdivisions=1, radius=1)
    for mat in (stone, sage, pine):
        rock = bpy.data.meshes.new(mat.name)
        hull.to_mesh(rock)
        rock.materials.append(mat)
        rocks.append(rock)
    hull.free()

    def quay(parent, offset, length):
        box("Sea wall", parent, stone, (offset, 0, 0.15), (length, 5, 1.32))
        for _ in range(66):
            x = rng.uniform(-length / 2, length / 2)
            y = rng.uniform(-4.8, 4.5)
            geometry = rocks[0] if y < -1 else rng.choice(rocks[1:])
            rock = add(bpy.data.objects.new(geometry.name, geometry), parent, (x + offset, y, 0))
            height = rng.uniform(0.6, 1.47 if y < 1 else 4)
            rock.scale = (rng.uniform(0.6, 2.9), 1.9, height)

    if portrait:
        west = group("Breakwater", rig, at=(25.2, 160, sea))
        quay(west, 6.5, 21)
        hut(west, 6.3, 0, 0.82, 1.52, 0.71, red)
        hut(west, 12.4, 0, 0.82, 1.7, 0.31, tile)
        lighthouse(west)
        return

    west = group("Breakwater", rig, at=(-59.5, 132, sea))
    quay(west, -3, 22)
    hut(west, -6.3, 0, 0.82, 1.34, 1.08, red)
    hut(west, -11.1, 0, 0.82, 1.23, 0.38, steel)
    lighthouse(west)
    east = group("Fishing village", rig, at=(0, 151, sea))
    quay(east, 79, 27)
    hut(east, 69, 0, 0.8, 0.91, 0.48, steel)
    hut(east, 72.1, 0, 0.8, 1.24, 1.2, tile)
    hut(east, 76.5, 0, 0.8, 1.54, -0.3, steel)
    hut(east, 80.8, 0, 0.8, 1.32, 0.95, red)
    poles = [(69.1, 5.3), (74.2, 7.4), (79.2, 9), (85, 9.7)]
    for x, h in poles:
        cylinder("Pole", east, steel, (x, -3, 0.4), (x, -3, h), 0.12, count=12)
        box("Crossarm", east, steel, (x, -3, h - 0.6), (1.9, 0.15, 0.17))
    for (a, h), (b, k) in pairwise(poles):
        for drop in [0.5, 1.06]:
            wire = []
            for i in range(13):
                t = i / 12
                wire.append((a + (b - a) * t, -3, h + (k - h) * t - drop - 2.1 * t * (1 - t)))
            tube("Wire", east, steel, wire, 0.041, smooth=False)
