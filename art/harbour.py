"""The last local crossing the bay. Cover for the video guide."""

import argparse
import sys
from math import cos, pi, sin
from pathlib import Path
from random import Random

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import add, box, cylinder, group, ink, lathe, srgb, tube
from railcar import motorcar
from scenery import SEA, horizon, viaduct, water

parser = argparse.ArgumentParser()
parser.add_argument("--width", type=int, default=1680)
parser.add_argument("--samples", type=int, default=32)
parser.add_argument("--out", required=True)
parser.add_argument("--save")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = args.samples
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 2
scene.render.resolution_x = args.width
scene.render.resolution_y = round(args.width * 3 / 5)
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.view_settings.view_transform = "Standard"
scene.render.filepath = args.out

angle = 0.295
eye = (7.75, -35.5, 5.83)
forward = Vector((-sin(angle), cos(angle), -0.058))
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
ramp[0].position = 0.5
ramp[0].color = srgb("ff9e76")
ramp[1].color = srgb("5a599b")
ramp.new(0.63).color = srgb("ffce76")
ramp.new(0.78).color = srgb("ff926f")
tree.links.new(coord.outputs["Window"], separate.inputs[0])
tree.links.new(separate.outputs[1], sky.inputs[0])
tree.links.new(sky.outputs[0], tree.nodes["Background"].inputs[0])
tree.nodes["Background"].inputs[1].default_value = 1
twilight = tree.nodes.new("ShaderNodeBackground")
twilight.inputs[0].default_value = srgb("9c87c4")
twilight.inputs[1].default_value = 0.52
paths = tree.nodes.new("ShaderNodeLightPath")
mix = tree.nodes.new("ShaderNodeMixShader")
tree.links.new(paths.outputs[0], mix.inputs[0])
tree.links.new(twilight.outputs[0], mix.inputs[1])
tree.links.new(tree.nodes["Background"].outputs[0], mix.inputs[2])
tree.links.new(mix.outputs[0], tree.nodes["World Output"].inputs[0])

sun = bpy.data.lights.new("Last light", "SUN")
sun.color = srgb("ffb354")[:3]
sun.energy = 4.9
sun.angle = 0.045
towards = Vector((5, 9, 3))
add(bpy.data.objects.new("Last light", sun), None, towards, (-towards).to_track_quat("-Z", "Y").to_euler())
motorcar(group("Evening service"), night=True)
for name in ("Vermilion enamel", "Fresh paint"):
    bpy.data.materials[name].node_tree.nodes["Principled BSDF"].inputs[
        "Emission Strength"
    ].default_value = 0.285
viaduct()
water()
bpy.data.objects["Ripple coordinates"].rotation_euler.z = angle
rig = horizon(cam)
rig.location.xy = eye[:2]
rig.rotation_euler.z = angle
scene.frame_set(32)

# The wide shot needs a longer span of wire to keep the poles clear of the car.
for part in bpy.data.objects["Passing track"].children:
    if part.name.startswith(("Catenary", "Feeder span", "Dropper")):
        part.location.x *= 1.25
        if part.type == "CURVE":
            part.scale.x *= 1.25

# Let the water reflect the underside of the bridge in this low shot.
for item in [bpy.data.objects["Deck shadow"], bpy.data.objects["Reflected edge"]]:
    item.hide_render = True

# Separate the sails, the setting sun and the train in the wider shot.
for child in rig.children:
    if child.name.startswith("Headland"):
        for vertex in child.data.vertices:
            x, d, z = vertex.co
            if z > SEA and x < 0:
                vertex.co.z = SEA + (z - SEA) * max(0.36, 1 + 2.8 * x / d)
    elif child.name.startswith(("Summer cloud", "Wind shear", "Lower shadow")):
        centre = sum(v.co.x for v in child.data.vertices) / len(child.data.vertices)
        if 24 < centre < 132:
            child.location.x += 30
            child.location.z -= 7
        elif centre < -68:
            child.scale.z = 1.34
    elif child.name.startswith("Sailing boat"):
        if child.location.y == 82:
            child.location.x += 9.94
            child.scale *= 0.79
        elif child.location.y == 125:
            child.location.x -= 11
            child.scale *= 0.74
        elif child.location.y == 149:
            child.location.x -= 24
for name, tone in [
    ("8cc3d1", "dc8794"),
    ("569fbf", "b36f88"),
    ("327ca0", "795979"),
    ("256881", "4b4367"),
    ("High cloud", "fff2c2"),
    ("Cloud base", "ffb98b"),
    ("Thin cloud", "ffe1b2"),
    ("Deck shadow", "352d4e"),
    ("Foam", "bf7492"),
    ("Reflections", "462f4a"),
    ("Mist blue", "9d7a85"),
    ("Salt white", "fff4c7"),
    ("Tiles", "804559"),
]:
    bpy.data.materials[name].node_tree.nodes["Emission"].inputs[0].default_value = srgb(tone)

waves = bpy.data.materials["Lapiz to turquoise"].node_tree
sea = waves.nodes["Color Ramp"].color_ramp.elements
for point, color in zip(sea, ["182c46", "433861", "995174", "f4956b", "f8bd83"]):
    point.color = srgb(color)
waves.nodes["Emission"].inputs[0].links[0].from_node.inputs[2].default_value = srgb("ffdfb0")

# Rippled reflection of the lighted saloon and trestles.
ripple = waves.nodes.new("ShaderNodeBump")
ripple.inputs["Strength"].default_value = 0.47
ripple.inputs["Distance"].default_value = 0.054
waves.links.new(waves.nodes["Noise Texture"].outputs["Fac"], ripple.inputs["Height"])
mirror = waves.nodes.new("ShaderNodeBsdfAnisotropic")
mirror.inputs["Roughness"].default_value = 0.053
waves.links.new(ripple.outputs["Normal"], mirror.inputs["Normal"])
mix = waves.nodes.new("ShaderNodeMixShader")
mix.inputs[0].default_value = 0.53
waves.links.new(waves.nodes["Emission"].outputs[0], mix.inputs[1])
waves.links.new(mirror.outputs[0], mix.inputs[2])
waves.links.new(mix.outputs[0], waves.nodes["Material Output"].inputs["Surface"])


def offset(x, d):
    return (x - 0.454) * d * 36 / camera.lens


# Two small flocks in the gap between clouds.
birds = ink("Evening gulls", "3e3554")
for x, z, w, bank in [
    (0.264, 21.2, 0.91, 0.16),
    (0.209, 22.5, 1.43, -0.16),
    (0.29, 20.48, 0.68, -0.12),
    (0.521, 18.11, 0.46, -0.12),
    (0.539, 18.8, 0.62, 0.18),
]:
    bird = group("Gull", rig, at=(offset(x, 106), 106, z), rot=(0, bank, 0))
    for side in [-1, 1]:
        tube(
            "Wing",
            bird,
            birds,
            [
                (side * w * a, 0, w * b, t)
                for a, b, t in [
                    (0, 0, 0.84),
                    (0.18, 0.14, 1),
                    (0.45, 0.24, 0.82),
                    (0.7, 0.25, 0.48),
                    (1, 0.17, 0.01),
                ]
            ],
            w * 0.068,
        )

# A low sun and a narrow broken trail of reflections on the bay.
sun = ink("Sun", "fff9d7")
glow = ink("Glint", "ffcd86")
sun_x = 0.655
cylinder("Sun", rig, sun, (offset(sun_x, 645), 645, 57.2), (offset(sun_x, 645), 645.1, 57.2), 25.7, count=144)
random = Random(40)
for i in range(455):
    d = random.uniform(21, 172)
    x = sun_x + random.gauss(0, 0.04 - d * 0.00015)
    stripe = random.uniform(0.003, 0.033)
    box(
        "Reflected light",
        rig,
        random.choice([sun, glow, glow]),
        (offset(x, d), d, SEA + 0.038),
        (stripe * d, d * random.uniform(0.003, 0.018), 0.015),
    )

# Harbour light at the end of the breakwater.
paint = ink("Ivory", "fff1cb")
red = ink("Red lead", "c14e4e")
iron = ink("Railing", "433954")
light = group("Harbour light", rig, (offset(0.915, 95), 95, SEA))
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
tube(
    "Rail",
    light,
    iron,
    [(0.94 * cos(i * pi / 5), 0.94 * sin(i * pi / 5), 7.03) for i in range(10)],
    0.033,
    True,
)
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
