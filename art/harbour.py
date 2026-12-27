"""Golden hour from the train window. One continuous shot for the three guide panels."""

import argparse
import sys
from math import cos, pi, sin
from pathlib import Path
from random import Random

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import add, box, cylinder, group, ink, lathe, srgb, tube
from scenery import SEA, horizon, water

parser = argparse.ArgumentParser()
parser.add_argument("--width", type=int, default=2592)
parser.add_argument("--samples", type=int, default=16)
parser.add_argument("--out", required=True)
parser.add_argument("--save")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = args.samples
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 1
scene.render.resolution_x = args.width
scene.render.resolution_y = round(args.width / 6)
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.view_settings.view_transform = "Standard"
scene.render.filepath = args.out

eye = (12.6, -10.1, 4.03)
forward = Vector((-sin(0.895), cos(0.895), -0.015))
camera = bpy.data.cameras.new("Looking over the bay")
camera.lens = 39.8
camera.shift_x = 0.046
camera.clip_end = 2400
cam = add(bpy.data.objects.new("Camera", camera), None, eye, forward.to_track_quat("-Z", "Y").to_euler())
scene.camera = cam
scene.world = bpy.data.worlds.new("Evening")
tree = scene.world.node_tree
coord = tree.nodes.new("ShaderNodeTexCoord")
separate = tree.nodes.new("ShaderNodeSeparateXYZ")
sky = tree.nodes.new("ShaderNodeValToRGB")
ramp = sky.color_ramp.elements
ramp[0].position = 0.32
ramp[0].color = srgb("ff9e76")
ramp[1].color = srgb("776fb0")
ramp.new(0.57).color = srgb("ffd68f")
ramp.new(0.79).color = srgb("fead8f")
tree.links.new(coord.outputs["Window"], separate.inputs[0])
tree.links.new(separate.outputs[1], sky.inputs[0])
tree.links.new(sky.outputs[0], tree.nodes["Background"].inputs[0])
tree.nodes["Background"].inputs[1].default_value = 1

water()
rig = horizon(cam)
# Clear the sun above the western ridge in this low, much wider camera.
for child in rig.children:
    if child.name.startswith("Headland"):
        for vertex in child.data.vertices:
            x, d, z = vertex.co
            if z > SEA and x < 0:
                vertex.co.z = SEA + (z - SEA) * max(0.36, 1 + 2.8 * x / d)
    elif child.name.startswith("Sailing boat"):
        if child.location.y == 82:
            child.location.x += 2.4
            child.scale *= 0.79
        if child.location.y == 125:
            child.location.x -= 1.9
            child.scale *= 0.74
for name, tone in [
    ("8cc3d1", "dc8794"), ("569fbf", "b36f88"), ("327ca0", "795979"), ("256881", "4b4367"),
    ("High cloud", "fff2c2"), ("Cloud base", "ffb98b"), ("Thin cloud", "ffe1b2"),
    ("Mist blue", "9d7a85"), ("Salt white", "fff4c7"), ("Tiles", "804559"),
]:
    bpy.data.materials[name].node_tree.nodes["Emission"].inputs[0].default_value = srgb(tone)

waves = bpy.data.materials["Lapiz to turquoise"].node_tree
sea = waves.nodes["Color Ramp"].color_ramp.elements
for point, color in zip(sea, ["102f55", "133456", "294a78", "855581", "f39879"]):
    point.color = srgb(color)
waves.nodes["Emission"].inputs[0].links[0].from_node.inputs[2].default_value = srgb("ffdfb0")

def offset(x, d):
    return (x - 0.454) * d * 36 / camera.lens

# A low sun, silhouetted islands, and a narrow broken reflection on the water.
sun = ink("Sun", "fff9d7")
glow = ink("Glint", "ffcd86")
sun_x = 0.118
cylinder("Sun", rig, sun, (offset(sun_x, 645), 645, 22.2), (offset(sun_x, 645), 645.1, 22.2), 9.4, count=144)
random = Random(40)
for i in range(188):
    d = random.uniform(72, 214)
    x = sun_x + random.gauss(0, 0.022 - d * 0.000078)
    stripe = random.uniform(0.002, 0.024)
    box("Reflected light", rig, random.choice([sun, glow, glow]), (offset(x, d), d, SEA + 0.038),
        (stripe * d, d * random.uniform(0.003, 0.016), 0.015))

# Harbour light at the end of the breakwater.
paint = ink("Ivory", "fff1cb")
red = ink("Red lead", "c14e4e")
iron = ink("Railing", "433954")
light = group("Harbour light", rig, (offset(0.962, 112), 112, SEA))
box("Breakwater", light, iron, (6.2, 0, 0), (18, 2.3, 1.45))
lathe("Foundation", light, iron, [(0.7, 1.19), (1, 1.19), (1.36, 0.91)], axis="z")
for i, color in enumerate([paint, red, paint, red, paint]):
    lathe("Band", light, color, [(1.36 + i, 0.84 - i * 0.052), (2.36 + i, 0.788 - i * 0.052)], axis="z")
lathe("Platform", light, iron, [(6.36, 0.58), (6.48, 0.99), (6.61, 0.99)], axis="z")
lathe("Beacon", light, sun, [(6.61, 0.47), (7.47, 0.47)], axis="z")
lathe("Roof", light, red, [(7.47, 0.69), (7.57, 0.69), (8, 0.058)], axis="z")
for i in range(10):
    x, y = 0.94 * cos(i * pi / 5), 0.94 * sin(i * pi / 5)
    cylinder("Rail", light, iron, (x, y, 6.6), (x, y, 7.03), 0.028, count=8)
tube("Rail", light, iron, [(0.94 * cos(i * pi / 5), 0.94 * sin(i * pi / 5), 7.03) for i in range(10)], 0.033, True)
cylinder("Finial", light, iron, (0, 0, 8), (0, 0, 8.48), 0.033)

if args.save:
    scene.render.filepath = "//harbour.png"
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.shading.color_type = "MATERIAL"
                area.spaces.active.overlay.show_overlays = False
    bpy.ops.wm.save_as_mainfile(filepath=args.save, compress=True)
    scene.render.filepath = args.out
bpy.ops.render.render(write_still=True)
