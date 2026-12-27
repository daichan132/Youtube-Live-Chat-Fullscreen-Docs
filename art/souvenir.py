"""The café car's enamel mug and a punched Shiomi ticket, lit for a cutout."""

import argparse
import sys
from math import cos, pi, radians, sin, sqrt
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import add, box, group, lathe, lettering, material, mesh, slab, srgb, tube

args = argparse.ArgumentParser()
args.add_argument("--out", default="//mug.png")
args.add_argument("--save")
args.add_argument("--samples", type=int, default=32)
opt = args.parse_args(sys.argv[sys.argv.index("--") + 1 :])
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = opt.samples
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 4
scene.render.resolution_x = 640
scene.render.resolution_y = 520
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.film_transparent = True
scene.render.filepath = opt.out
scene.view_settings.view_transform = "Standard"


def glaze(name, color, roughness=0.27):
    paint = material(name, color, 0.26, 0.01)
    bsdf = paint.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Coat Weight"].default_value = 0.14
    return paint


red = glaze("Carriage red", "ed2518")
cream = glaze("Warm ivory", "fff3dc")
navy = glaze("Rolled rim", "16394a")
coffee = glaze("Coffee", "461f0e", 0.16)
crema = glaze("Crema", "b87030", 0.32)
card = material("Printed railway ticket", "ffdc94")
print_ink = material("Letterpress", "572718")

# An oval handle joins the body under the rolled steel rim.
mug = group("Café car 27 · Shiomi", at=(0, 0, 0.045), rot=(0, 0, radians(14)))
profile = [
    (0, 0.69),
    (0.002, 0.74),
    (0.009, 0.77),
    (0.03, 0.806),
    (0.095, 0.823),
    (0.19, 0.828),
    (0.23, 0.828),
    (1.38, 0.858),
    (1.45, 0.859),
    (1.475, 0.86),
    (1.504, 0.86),
    (1.506, 0.814),
    (1.48, 0.811),
    (0.18, 0.789),
    (0.1, 0.744),
    (0.09, 0.70),
]
body = lathe("Enamel body", mug, red, profile, count=120, axis="z")
body.data.materials.append(cream)
for face in body.data.polygons:
    if face.index >= 120 * 10 and face.index != len(body.data.polygons) - 2:
        face.material_index = 1


def ring(name, paint, z, radius, depth):
    section = [(z + depth * sin(i * pi / 9), radius + depth * cos(i * pi / 9)) for i in range(19)]
    return lathe(name, mug, paint, section, count=120, axis="z", caps=False)


def band(z, height, r):
    # A pair of thin stripes from the waist rail of car 27.
    lathe("Pinstripe", mug, cream, [(z, r), (z + height, r + 0.026 * height)], count=120, axis="z", caps=False)


band(0.191, 0.045, 0.83)
band(1.306, 0.087, 0.858)
handle = tube(
    "Handle",
    mug,
    red,
    [
        (0.812, 0, 1.18, 1.32),
        (1.16, 0, 1.2),
        (1.407, 0, 1.04),
        (1.44, 0, 0.787),
        (1.34, 0, 0.511),
        (1.09, 0, 0.329),
        (0.78, 0, 0.33, 1.32),
    ],
    0.096,
)
handle.data.bevel_resolution = 6
ring("Midnight blue lip", navy, 1.496, 0.84, 0.05)
lathe(
    "Brew",
    mug,
    coffee,
    [(1.29, 0.8), (1.375, 0.81), (1.369, 0.797), (1.365, 0.78), (1.365, 0.64)],
    count=112,
    axis="z",
)

for offset, span, w in [
    (0.18, 0.3, 0.009),
    (1.32, 1.04, 0.017),
    (2.53, 0.19, 0.007),
    (3.35, 1.26, 0.015),
    (4.69, 0.29, 0.006),
    (5.7, 0.58, 0.01),
]:
    points = []
    for i in range(13):
        angle = offset + span * i / 12
        r = 0.792 + 0.003 * cos(17 * angle)
        points.append((r * cos(angle), r * sin(angle), 1.375, 0.35 + 0.68 * sin(i * pi / 12)))
    tube("Crema", mug, crema, points, w)
# Slip-transfer print follows the cylindrical wall.
logo = group("Headmark", mug, rot=(0, 0, radians(-22)))


def transfer_point(x, z):
    radius = 0.832 + (0.805 + z - 0.22) * 0.026
    return (radius * sin(x / radius), -radius * cos(x / radius), 0.805 + z)


def transfer(name, xs, limits):
    verts = []
    faces = []
    for x in xs:
        low, high = limits(x)
        i = len(verts)
        verts.extend([transfer_point(x, low), transfer_point(x, high)])
        if i:
            faces.append((i - 2, i, i + 1, i - 1))
    mesh(name, logo, cream, verts, faces)


def bubble(x):
    extent = 0.18 + sqrt(max(0, 0.105**2 - max(abs(x) - 0.29, 0) ** 2))
    return -extent, extent


transfer("YLC", [0.395 * sin(pi * (i / 80 - 0.5)) for i in range(81)], bubble)
transfer(
    "Speech bubble tail",
    [-0.248 + 0.218 * i / 16 for i in range(17)],
    lambda x: (-0.474 + (x + 0.248) * 0.869, -0.284),
)

# A buff railway ticket with a clipped edge and a half-round conductor punch.
stub = group("Local ticket", at=(-0.315, -0.35, 0), rot=(0, 0, radians(-22)))
perimeter = [(-1.52, -0.56), (1.48, -0.56), (1.54, -0.5), (1.54, 0.56), (-1.52, 0.56), (-1.52, 0.12)]
perimeter.extend([(-1.52 + 0.12 * sin(i * pi / 14), 0.12 * cos(i * pi / 14)) for i in range(1, 15)])
slab("Ticket", stub, card, (0, 0, 0.022), perimeter, 0.044, bevel=0.006)
for y in [-0.465, 0.465]:
    box("Frame", stub, print_ink, (0, y, 0.046), (2.879, 0.015, 0.002))
for x in [-1.407, -0.72]:
    box("Frame", stub, print_ink, (x, 0, 0.046), (0.015, 0.93, 0.002))
for i in range(9):
    box("Perforation", stub, print_ink, (-0.63, 0.40 - i * 0.1, 0.046), (0.012, 0.054, 0.002))
for title, size, y in [("SEASIDE", 0.115, 0.298), ("27", 0.478, -0.014), ("LOCAL", 0.115, -0.311)]:
    label = lettering(stub, print_ink, title, (-1.06, y, 0.049), size)
    label.rotation_euler = (0, 0, 0)

scene.world = bpy.data.worlds.new("Daylight")
bg = scene.world.node_tree.nodes["Background"]
bg.inputs[0].default_value = srgb("e1eef9")
bg.inputs[1].default_value = 0.53


def light(name, power, color, location, size):
    lamp = bpy.data.lights.new(name, "AREA")
    lamp.energy = power
    lamp.size = size
    lamp.color = srgb(color)[:3]
    pos = Vector(location)
    add(bpy.data.objects.new(name, lamp), None, pos, (-pos).to_track_quat("-Z", "Y").to_euler())


light("Window", 466, "fff1d7", (-4, -3.5, 6), 4.5)
light("Reflection", 228, "ffedca", (3.1, 4, 4.5), 3.8)
light("Bounce", 72, "d4edff", (4, -4, 1.9), 3.5)

eye = Vector((0.26, -8.2, 5.6))
aim = Vector((-0.227, -0.05, 0.633))
camera = bpy.data.cameras.new("Product")
camera.type = "ORTHO"
camera.ortho_scale = 3.95
scene.camera = add(
    bpy.data.objects.new("Camera", camera), None, eye, (aim - eye).to_track_quat("-Z", "Y").to_euler()
)
if opt.save:
    scene.render.filepath = "//mug.png"
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.shading.color_type = "MATERIAL"
                area.spaces.active.overlay.show_overlays = False
    bpy.ops.wm.save_as_mainfile(filepath=opt.save, compress=True)
    scene.render.filepath = opt.out
bpy.ops.render.render(write_still=True)
