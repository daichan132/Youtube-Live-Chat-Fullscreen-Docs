"""Render the Seaside Line tracking shot with Blender Cycles."""

import argparse
import sys
from math import radians
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import add, group, motion, srgb
from headlands import headlands
from railcar import motorcar
from scenery import SEA, scenery

args = argparse.ArgumentParser()
args.add_argument("--width", type=int, default=1280)
args.add_argument("--samples", type=int, default=5)
args.add_argument("--out", default="//preview.png")
args.add_argument("--metal", action="store_true")
args.add_argument("--save")
args.add_argument("--portrait", action="store_true")
args.add_argument("--night", action="store_true")
args.add_argument("--frame", type=int, default=1)
args.add_argument("--end", type=int)
opt = args.parse_args(sys.argv[sys.argv.index("--") + 1 :])

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
if opt.metal:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    for device in prefs.get_devices_for_type("METAL"):
        device.use = device.type == "METAL"
    scene.cycles.device = "GPU"
scene.cycles.samples = opt.samples
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 2
scene.cycles.diffuse_bounces = 1
scene.cycles.glossy_bounces = 1
scene.render.resolution_x = opt.width
scene.render.resolution_y = round(opt.width * 5 / 4 if opt.portrait else opt.width * 9 / 16)
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.filepath = opt.out
scene.view_settings.view_transform = "Standard"
scene.frame_start = 1
scene.frame_end = 192
scene.render.fps = 30
scene.render.use_persistent_data = True
scene.render.use_motion_blur = opt.end is not None
scene.render.motion_blur_shutter = 0.34


sun = bpy.data.lights.new("Afternoon", "SUN")
sun.energy = 1.08 if opt.night else 3.27
sun.color = srgb("96baf4" if opt.night else "fff0d4")[:3]
sun.angle = radians(3.0)
pos = Vector((8.1, -2.44, 6.94))
add(bpy.data.objects.new("Afternoon", sun), None, pos, (-pos).to_track_quat("-Z", "Y").to_euler())
sky = bpy.data.worlds.new("Coastal light")
scene.world = sky
nodes = sky.node_tree.nodes
links = sky.node_tree.links
background = nodes["Background"]
background.inputs[0].default_value = srgb("617bb7" if opt.night else "b7d6ff")
background.inputs[1].default_value = 0.27 if opt.night else 0.571
camera_bg = nodes.new("ShaderNodeBackground")
tc = nodes.new("ShaderNodeTexCoord")
separate = nodes.new("ShaderNodeSeparateXYZ")
links.new(tc.outputs["Window"], separate.inputs[0])
ramp = nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.766 if opt.portrait else 0.559
ramp.color_ramp.elements[0].color = srgb("d98b8e" if opt.night else "fff4cc")
ramp.color_ramp.elements[1].color = srgb("172a47" if opt.night else "b0e4fb")
ramp.color_ramp.elements.new(0.89 if opt.portrait else 0.766).color = srgb(
    "314974" if opt.night else "59bde9"
)
links.new(separate.outputs[1], ramp.inputs[0])
links.new(ramp.outputs[0], camera_bg.inputs[0])
path = nodes.new("ShaderNodeLightPath")
mix = nodes.new("ShaderNodeMixShader")
links.new(path.outputs[0], mix.inputs[0])
links.new(background.outputs[0], mix.inputs[1])
links.new(camera_bg.outputs[0], mix.inputs[2])
links.new(mix.outputs[0], nodes["World Output"].inputs[0])

eye = Vector((12.6, -10.1, 4.03))
target = Vector((0, 0, 2.579))
camera = bpy.data.cameras.new("Tracking shot")
cam = add(
    bpy.data.objects.new("Camera", camera), None, eye, (target - eye).to_track_quat("-Z", "Y").to_euler()
)
scene.camera = cam
camera.lens = 34.8
camera.shift_x = 0.01
if opt.portrait:
    camera.lens = 49
    camera.shift_x = -0.078
    camera.shift_y = -0.224
camera.clip_end = 2400
# Lean slightly towards the headboard as the tracking vehicle accelerates.
motion(cam, "location", 0, "12.6-.41*(1-cos(2*pi*@))")
motion(cam, "location", 1, "-10.1+.163*sin(2*pi*@)")
motion(cam, "location", 2, "4.03+.118*sin(2*pi*@)-.014*sin(6*pi*@)")
train = group("The Seaside Line")
motorcar(train, opt.night)
rig = scenery(cam)
headlands(rig, SEA, opt.portrait, opt.night)
if opt.night:
    for name, tone in [
        ("8cc3d1", "605986"),
        ("569fbf", "3c4670"),
        ("327ca0", "26345a"),
        ("256881", "192d49"),
        ("High cloud", "685d85"),
        ("Cloud base", "4e4c75"),
        ("Thin cloud", "a48da8"),
        ("Mist blue", "4d607a"),
        ("Salt white", "f9d297"),
        ("Tiles", "bd745c"),
        ("Deck shadow", "0c2032"),
        ("Reflections", "0a2d47"),
        ("Foam", "4285a0"),
    ]:
        bpy.data.materials[name].node_tree.nodes["Emission"].inputs[0].default_value = srgb(tone)
    waves = bpy.data.materials["Lapiz to turquoise"].node_tree
    sea = waves.nodes["Color Ramp"].color_ramp.elements
    for point, color in zip(sea, ["246789", "0e5275", "16426b", "283e6b", "755882"]):
        point.color = srgb(color)
    waves.nodes["Emission"].inputs[0].links[0].from_node.inputs[2].default_value = srgb("85b8db")
    # Only the signal, lantern and headlamps bloom in the salt air.
    bpy.data.materials["Warm lamp glass"].node_tree.nodes["Emission"].inputs[1].default_value = 3.8
    for name, amount in [("Vermilion enamel", 0.096), ("Fresh paint", 0.086), ("Lettering", 0.5)]:
        bpy.data.materials[name].node_tree.nodes["Principled BSDF"].inputs[
            "Emission Strength"
        ].default_value = amount
    effects = bpy.data.node_groups.new("Harbour lights", "CompositorNodeTree")
    scene.compositor_effects.new("Harbour lights").node_group = effects
    if not opt.metal:
        scene.render.compositor_device = "CPU"
    effects.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    layers = effects.nodes.new("CompositorNodeRLayers")
    glow = effects.nodes.new("CompositorNodeGlare")
    glow.inputs["Type"].default_value = "Fog Glow"
    glow.inputs["Size"].default_value = 0.75
    glow.inputs["Threshold"].default_value = 0.96
    glow.inputs["Strength"].default_value = 3
    output = effects.nodes.new("NodeGroupOutput")
    glow.location.x = 320
    output.location.x = 620
    effects.links.new(layers.outputs["Image"], glow.inputs["Image"])
    effects.links.new(glow.outputs["Image"], output.inputs["Image"])
scene.frame_set(opt.frame)
if opt.save:
    scene.render.filepath = "//frames/coast-"
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.shading.color_type = "MATERIAL"
                area.spaces.active.overlay.show_overlays = False
    bpy.ops.wm.save_as_mainfile(filepath=opt.save, compress=True)
    scene.render.filepath = opt.out
if opt.end:
    scene.frame_start = opt.frame
    scene.frame_end = opt.end
    bpy.ops.render.render(animation=True)
else:
    bpy.ops.render.render(write_still=True)
