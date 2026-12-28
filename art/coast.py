"""Render the Seaside Line tracking shot with Blender Cycles."""

import argparse
import sys
from math import radians
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bridge import viaduct
from geometry import add, box, group, ink, motion, srgb
from headlands import gulls, headlands
from railcar import motorcar
from scenery import SEA, horizon
from shiomi import port
from spectrum import LOOP_FRAMES, spectrum
from tides import sea, sky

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
scene.render.resolution_x = opt.width
scene.render.resolution_y = round(opt.width * 5 / 4 if opt.portrait else opt.width * 9 / 16)
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.filepath = opt.out
scene.frame_start = 1
scene.frame_end = LOOP_FRAMES
scene.render.fps = 30
scene.render.use_persistent_data = True
scene.render.use_motion_blur = opt.end is not None
scene.render.motion_blur_shutter = 0.52


scene.world = bpy.data.worlds.new("Coastal light")
sky(scene, opt.night)

eye = Vector((12.6, -10.1, 4.03))
target = Vector((0, 0, 2.579))
camera = bpy.data.cameras.new("Tracking shot")
cam = add(
    bpy.data.objects.new("Camera", camera), None, eye, (target - eye).to_track_quat("-Z", "Y").to_euler()
)
scene.camera = cam
# Leave the left-hand shallows clear of the desktop controls and the mobile chat.
camera.lens = 33.4 if opt.portrait else 29.3
camera.shift_x = -0.142 if opt.portrait else 0.012
camera.shift_y = -0.266 if opt.portrait else -0.058
camera.clip_end = 2400
camera.dof.use_dof = True
camera.dof.focus_distance = 17.5
camera.dof.aperture_fstop = 1.22 * (1.68 if opt.portrait else 1)
camera.dof.aperture_blades = 8
# Lean slightly towards the headboard as the tracking vehicle accelerates.
motion(cam, "location", 0, "12.6-.52*(1-cos(2*pi*@))-.32*sin(2*pi*@)")
motion(cam, "location", 1, "-10.1+.38*sin(2*pi*@)")
# Leave the carriage clear of the live badge and chat panel in the portrait crop.
rise = 0.085 if opt.portrait else 0.22
motion(cam, "location", 2, f"4.03+{rise}*sin(2*pi*@)-.038*sin(4*pi*@)")
motion(cam, "rotation_euler", 2, f"{cam.rotation_euler.z}+.022*sin(2*pi*@)")
train = group("The Seaside Line")
motorcar(train, opt.night)
viaduct()
rig = horizon()
headlands(rig, SEA, opt.portrait, opt.night)
port(rig, SEA, opt.portrait, opt.night)
gulls(rig, opt.night)
if not opt.night:
    for name, tone in [
        ("8cc3d1", "bfd4b7"),
        ("569fbf", "8ebbb2"),
        ("327ca0", "62989b"),
        ("256881", "4a818a"),
        ("High cloud", "fff8dc"),
        ("Cloud base", "b0cfd1"),
        ("Thin cloud", "ebe8d1"),
    ]:
        bpy.data.materials[name].node_tree.nodes["Emission"].inputs[0].default_value = srgb(tone)
else:
    for name, tone in [
        ("8cc3d1", "605986"),
        ("569fbf", "3c4670"),
        ("327ca0", "26345a"),
        ("256881", "192d49"),
        ("High cloud", "b08aa1"),
        ("Cloud base", "4e4c75"),
        ("Thin cloud", "725c84"),
        ("Mist blue", "4d607a"),
        ("Salt white", "f9d297"),
        ("Tiles", "bd745c"),
    ]:
        bpy.data.materials[name].node_tree.nodes["Emission"].inputs[0].default_value = srgb(tone)
    # Small warm dots along the opposite shore, visible in gaps between headlands.
    village = ink("Quayside lights", "ffca78", 1.65)
    for x in [33, 35.2, 36.3, 37.8, 40.2, 40.8, 52, 54, 55.2, 56, 57.9]:
        box("Pier lamp", rig, village, (x, 201.5, SEA + 0.42), (0.28, 0.28, 0.27))
    # Only the signal, lantern and headlamps bloom in the salt air.
    bpy.data.materials["Warm lamp glass"].node_tree.nodes["Emission"].inputs[1].default_value = 3.8
    for name, amount in [("Vermilion enamel", 0.143), ("Fresh paint", 0.104), ("Lettering", 0.5)]:
        bpy.data.materials[name].node_tree.nodes["Principled BSDF"].inputs[
            "Emission Strength"
        ].default_value = amount
    # Project both headlamps onto the running rails a few metres ahead.
    for side in [-1, 1]:
        light = bpy.data.lights.new("Dipped beam", "SPOT")
        light.energy = 1750
        light.color = srgb("ffe1a7")[:3]
        light.spot_size = radians(36)
        light.spot_blend = 0.93
        light.shadow_soft_size = 0.125
        direction = Vector((4.48, -0.04 * side, -3.71))
        add(
            bpy.data.objects.new("Dipped beam", light),
            bpy.data.objects["Sprung body"],
            (0.267, 0.872 * side, 3.689),
            direction.to_track_quat("-Z", "Y").to_euler(),
        )


def bloom():
    effects = bpy.data.node_groups.new("Harbour lights", "CompositorNodeTree")
    scene.compositor_effects.new("Harbour lights").node_group = effects
    if not opt.metal:
        scene.render.compositor_device = "CPU"
    effects.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    layers = effects.nodes.new("CompositorNodeRLayers")
    glow = effects.nodes.new("CompositorNodeGlare")
    glow.inputs["Type"].default_value = "Fog Glow"
    glow.inputs["Size"].default_value = 0.75
    glow.inputs["Threshold"].default_value = 0.83 if opt.night else 0.88
    glow.inputs["Strength"].default_value = 1.8 if opt.night else 0.50
    output = effects.nodes.new("NodeGroupOutput")
    glow.location.x = 320
    output.location.x = 620
    effects.links.new(layers.outputs["Image"], glow.inputs["Image"])
    effects.links.new(glow.outputs["Image"], output.inputs["Image"])


bloom()
sea(opt.frame, rig, movie=bool(opt.end), night=opt.night)
scene.frame_set(opt.frame)
if opt.save:
    if not opt.night:
        bpy.data.images["Refracted light on sand"].pack()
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
    for frame in range(opt.frame, opt.end + 1):
        scene.frame_set(frame)
        if frame != opt.frame:
            spectrum(frame, movie=True, night=opt.night)
        scene.render.filepath = opt.out + f"{frame:04d}.png"
        bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(write_still=True)
