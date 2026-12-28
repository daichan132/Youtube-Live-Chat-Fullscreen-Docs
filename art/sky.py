"""The high clouds above the camera frame, leaving clear sky for the headline."""

import argparse
import sys
from math import pi
from pathlib import Path
from random import Random

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import add, cylinder, group, ink, mesh, tube

parser = argparse.ArgumentParser()
parser.add_argument("--out", required=True)
parser.add_argument("--save")
parser.add_argument("--night", action="store_true")
parser.add_argument("--samples", type=int, default=12)
parser.add_argument("--width", type=int, default=2400)
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = args.samples
scene.cycles.max_bounces = 0
scene.cycles.use_denoising = False
scene.render.resolution_x = args.width
scene.render.resolution_y = args.width // 6
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "WEBP"
scene.render.image_settings.quality = 90
scene.render.image_settings.color_mode = "RGBA"
scene.render.film_transparent = True
scene.render.filepath = args.out
scene.view_settings.view_transform = "Standard"

camera = bpy.data.cameras.new("Across the bay")
camera.type = "ORTHO"
camera.ortho_scale = 160
camera.clip_end = 400
scene.camera = add(bpy.data.objects.new("Camera", camera), None, (0, -90, 12), (pi / 2, 0, 0))

rng = Random(27)


def silhouette(name, mat, y, points):
    mesh(name, None, mat, [(x, y, z) for x, z in points], [list(range(len(points)))], smooth=False)


def atmosphere():
    # Flattened cloud banks with long wind-streaks. Leave the middle of the sky clear for text.
    edge = ink("Cloud tops", "253956" if args.night else "ffffff")
    base = ink("Cloud shadow", "20324c" if args.night else "d7eef8")
    for x, z, w, h in [(-81, 8.3, 36, 7.2), (-56, 4.4, 16, 1.9), (79, 9.4, 33, 5.6), (63, 6.7, 20, 2.3)]:
        lobes = [
            (rng.uniform(-0.44, 0.44), rng.uniform(0.04, 0.11), rng.uniform(0.09, 0.32)) for _ in range(24)
        ]
        lobes.extend(
            [
                (-0.23, 0.09, 0.37),
                (-0.14, 0.094, 0.63),
                (-0.041, 0.127, 1),
                (0.08, 0.113, 0.67),
                (0.19, 0.064, 0.46),
                (0.24, 0.118, 0.31),
            ]
        )
        profile = []
        for i in range(240):
            u = i / 239 - 0.5
            rise = max(v * max(0, 1 - ((u - c) / r) ** 2) ** 0.5 for c, r, v in lobes)
            profile.append((x + u * w, z + h * (rise + rng.random() * 0.022)))
        for distance, tone, factor in [(94, edge, 1), (93.8, base, 0.39)]:
            bank = [(px, z + factor * (pz - z)) for px, pz in profile]
            silhouette("Cloud", tone, distance, bank + [(x + w / 2, z - 0.03), (x - w / 2, z - 0.04)])
        for _ in range(11):
            a = x + rng.uniform(-0.55, 0.48) * w
            b = a + rng.uniform(0.07, 0.34) * w
            v = z + rng.uniform(-0.22, 0.42) * h
            silhouette("Wisp", edge, 93, [(a, v), (b, v + 0.06), (b, v - rng.uniform(0.02, 0.13))])

    if args.night:
        star = ink("Starlight", "ffeebb")
        stars = Random(12)
        for _ in range(86):
            x = stars.choice([-1, 1]) * stars.uniform(29, 82)
            z = stars.uniform(2, 24)
            r = stars.uniform(0.032, 0.097)
            cylinder("Star", None, star, (x, 89, z), (x, 89.1, z), r, count=8)
    else:
        # Two banks of gulls, seen nearly edge-on.
        feather = ink("Gulls", "467890")
        for x, z, w, bank in [
            (-62, 14.4, 3.2, -0.14),
            (-57.5, 16.5, 2, 0.19),
            (-57.7, 13.1, 1.8, 0.23),
            (68.5, 17.7, 2.5, -0.08),
            (65, 16.1, 1.6, 0.13),
        ]:
            bird = group("Gull", at=(x, 40, z), rot=(0, bank, 0))
            for side in [-1, 1]:
                tube(
                    "Wing",
                    bird,
                    feather,
                    [
                        (side * w * a, 0, w * b, t)
                        for a, b, t in [
                            (0, 0, 0.84),
                            (0.19, 0.13, 1),
                            (0.33, 0.142, 0.75),
                            (0.52, 0.10, 0.08),
                        ]
                    ],
                    w * 0.033,
                )


atmosphere()
if args.save:
    scene.render.filepath = "//sky-night.webp" if args.night else "//sky-day.webp"
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.shading.color_type = "MATERIAL"
                area.spaces.active.overlay.show_overlays = False
    bpy.ops.wm.save_as_mainfile(filepath=args.save, compress=True)
    scene.render.filepath = args.out
bpy.ops.render.render(write_still=True)
