"""Water and coastal light for Shiomi. World coordinates are in metres."""

from math import cos, sin
from random import Random

import bpy
from geometry import add, box, material, srgb
from mathutils import Vector
from scenery import SEA, SPAN, TRAVEL
from spectrum import SUN_DIRECTION, WATER_IOR, spectrum
from surfaces import Shader


def seafloor(im):
    # The camera sees the sand and shingle only through the refractive surface.
    import bmesh

    m = material("Sunlit sand", "bda075", 0.21, 0)
    s = Shader(m.node_tree)
    co = s.n("TexCoord")
    co.object = bpy.data.objects["Passing track"]
    uv = co.outputs["Object"]
    absolute = s.n("NewGeometry").outputs["Position"]
    scale = s.n("VectorMath", operation="SCALE")
    s.plug(absolute, scale.inputs[0])
    scale.inputs["Scale"].default_value = 2 / TRAVEL
    light = s.n("TexImage")
    light.image = im
    light.interpolation = "Cubic"
    s.plug(scale.outputs[0], light.inputs[0])
    medium = s.noise(uv, 0.54, 4)
    grain = s.noise(uv, 26, 2)
    color = s.ramp(medium, [(0.237, "153830"), (0.37, "357667"), (0.48, "54bbab"), (0.64, "afddba")])
    color = s.mix(0.35, color, s.ramp(grain, [(0.21, "633f30"), (0.78, "fbf2d6")]), "MULTIPLY")
    caustic = s.map(light.outputs[0], 0, 3.5, 0.28, 2.52)
    color = s.mix(0.89, color, caustic, "MULTIPLY")
    sun = s.nodes["Principled BSDF"]
    s.plug(color, sun.inputs["Base Color"])
    s.plug(s.bump(grain, 0.024, 0.6), sun.inputs["Normal"])
    box("Sandbank", None, m, (0, 0, SEA - 1.77), (800, 800, 0.59))
    # Rock clusters vary in scale and tilt. They share the same caustic field.
    rng = Random(213)
    from geometry import group

    shingle = group("Submerged rocks", bpy.data.objects["Passing track"])
    stones = []
    for j, tint in enumerate(["355552", "317068", "213e42", "6b866c", "87937e"]):
        stone = material("Sea-worn basalt", tint, 0.17, 0)
        g = Shader(stone.node_tree)
        pt = g.n("NewGeometry").outputs["Position"]
        mineral = g.noise(pt, 5, 4)
        tone = g.mix(0.77, srgb(tint), g.ramp(mineral, [(0.29, "142428"), (0.77, "fffcbd")]), "MULTIPLY")
        index = g.n("VectorMath", operation="SCALE")
        g.plug(pt, index.inputs[0])
        index.inputs["Scale"].default_value = 2 / TRAVEL
        beam = g.n("TexImage")
        beam.image = im
        g.plug(index.outputs[0], beam.inputs[0])
        pat = g.mix(0.83, tone, beam.outputs[0], "MULTIPLY")
        bs = g.nodes["Principled BSDF"]
        g.plug(pat, bs.inputs["Base Color"])
        g.plug(g.bump(mineral, 0.046, 0.7), bs.inputs["Normal"])
        geo = bpy.data.meshes.new("Eroded stone")
        b = bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=2, radius=1)
        for v in b.verts:
            v.co *= rng.uniform(0.81, 1.15)
        b.to_mesh(geo)
        b.free()
        geo.materials.append(stone)
        stones.append(geo)
    for i in range(-3, 6):
        for j in range(8):
            px = i * SPAN + rng.uniform(-2.1, 2.1)
            py = rng.uniform(-4.6, 1.22)
            for k in range(9):
                r = rng.uniform(0.08, 0.98) ** 2
                stone = add(
                    bpy.data.objects.new("Shingle", rng.choice(stones)),
                    shingle,
                    (px + rng.uniform(-1.4, 1.4), py + rng.uniform(-0.8, 0.8), SEA - 1.482 + r * 0.24),
                    (rng.uniform(-0.4, 0.4), rng.uniform(-0.32, 0.32), rng.uniform(0, 3)),
                )
                stone.scale = (r, r * 0.71, r * rng.uniform(0.32, 0.79))


def sea(frame, rig, *, movie, night):
    mat = material("Sea surface", "132231")
    lightmap = spectrum(frame, movie=movie, night=night, material=mat)
    if not night:
        seafloor(lightmap)
    s = Shader(mat.node_tree)
    g = s.n("NewGeometry")
    pos = g.outputs["Position"]
    local = s.n("TexCoord")
    local.object = rig
    uv = local.outputs["Object"]
    length = s.n("CameraData").outputs["View Distance"]
    wind = s.noise(uv, 1.95, 2.4, (0.92, 3.4, 1), 0.31)
    little = s.noise(uv, 10.7, 1.6, (0.77, 2, 1), 0.37)
    intensity = 0.40 if night else 0.58
    normal = s.bump(wind, 0.021, intensity)
    normal = s.bump(little, 0.006, intensity * 0.74, normal)
    # Refraction through the shoal gives way to light scattered by deeper water.
    shelf = s.noise(pos, 0.154, 4, (1.0, 0.52, 1))
    depth = s.math("ADD", s.math("MULTIPLY", s.math("SUBTRACT", shelf, 0.5), 0.42), s.map(length, 11, 45))
    palette = ["14637a", "104369", "102b4b", "12223c"] if night else ["216e75", "126079", "0e506d", "092746"]
    col = s.ramp(depth, list(zip([0, 0.28, 0.55, 1], palette)))
    # A fringe of disturbed water and a few small broken ripples around each pile.
    tr = s.n("TexCoord")
    tr.object = bpy.data.objects["Passing track"]
    sp = s.n("SeparateXYZ")
    s.plug(tr.outputs["Object"], sp.inputs[0])
    xx = s.math("PINGPONG", sp.outputs[0], SPAN / 2)
    yy = s.math("ABSOLUTE", sp.outputs[1])
    dx = s.math("MAXIMUM", 0, s.math("SUBTRACT", xx, 0.57))
    dy = s.math("MAXIMUM", 0, s.math("SUBTRACT", yy, 1.32))
    radius = s.math("SQRT", s.math("ADD", s.math("MULTIPLY", dx, dx), s.math("MULTIPLY", dy, dy)))
    edge = s.math("ADD", radius, s.map(wind, 0.27, 0.71, -0.108, 0.108))
    col = s.mix(s.map(radius, 0.19, 1.15, 0.78, 0), col, srgb("06323c"), "MULTIPLY")
    wash = s.math(
        "ADD",
        s.map(edge, 0.305, 0.162),
        s.map(s.math("ABSOLUTE", s.math("SUBTRACT", edge, 0.386)), 0.092, 0.012, 0, 0.54),
    )
    crest = s.math("MULTIPLY", s.map(little, 0.414, 0.647, 0, 0.26 if night else 0.48), wash)
    crest = s.math("MULTIPLY", crest, s.map(s.noise(pos, 2.15, 3), 0.32, 0.613, 0.08, 1))
    col = s.mix(crest, col, srgb("dcf8f4"))
    # A diffuse term receives the real bridge shadow and a small scattering fill.
    dif = s.n("BsdfDiffuse")
    s.plug(col, dif.inputs["Color"])
    em = s.n("Emission")
    s.plug(col, em.inputs[0])
    em.inputs[1].default_value = 0.094
    addsh = s.n("AddShader")
    s.plug(dif.outputs[0], addsh.inputs[0])
    s.plug(em.outputs[0], addsh.inputs[1])
    fresnel = s.n("Fresnel")
    fresnel.inputs["IOR"].default_value = WATER_IOR
    s.plug(normal, fresnel.inputs["Normal"])
    spec = s.n("BsdfAnisotropic")
    spec.inputs["Roughness"].default_value = 0.046 if night else 0.078
    spec.inputs["Color"].default_value = (0.95, 0.993, 1, 1)
    s.plug(normal, spec.inputs["Normal"])
    mix = s.n("MixShader")
    s.plug(s.map(fresnel.outputs[0], 0.019, 1, 0.18 if night else 0.09, 0.92), mix.inputs[0])
    s.plug(addsh.outputs[0], mix.inputs[1])
    s.plug(spec.outputs[0], mix.inputs[2])
    s.plug(mix.outputs[0], s.nodes["Material Output"].inputs[0])
    breaking = s.n("Attribute")
    breaking.attribute_name = "Breaking"
    foam = s.math("MULTIPLY", s.map(little, 0.32, 0.601), breaking.outputs["Fac"])
    wavelets = s.math("MAXIMUM", foam, crest)
    if not night:
        ref = s.n("BsdfRefraction")
        ref.inputs["IOR"].default_value = WATER_IOR
        ref.inputs["Color"].default_value = srgb("64bcdf")
        ref.inputs["Roughness"].default_value = 0.025
        s.plug(normal, ref.inputs["Normal"])
        shallow = s.n("MixShader")
        s.plug(s.map(length, 16, 32, 0.49, 0), shallow.inputs[0])
        s.plug(addsh.outputs[0], shallow.inputs[1])
        s.plug(ref.outputs[0], shallow.inputs[2])
        s.plug(shallow.outputs[0], mix.inputs[1])
        shadow = s.n("LightPath")
        through = s.n("BsdfTransparent")
        s.plug(srgb("a4ecf3"), through.inputs[0])
        rays = s.n("MixShader")
        s.plug(shadow.outputs["Is Shadow Ray"], rays.inputs[0])
        s.plug(mix.outputs[0], rays.inputs[1])
        s.plug(through.outputs[0], rays.inputs[2])
        mix = rays
    white = s.n("BsdfDiffuse")
    white.inputs[0].default_value = srgb("dcf5fa")
    cap = s.n("MixShader")
    s.plug(wavelets, cap.inputs[0])
    s.plug(mix.outputs[0], cap.inputs[1])
    s.plug(white.outputs[0], cap.inputs[2])
    s.plug(cap.outputs[0], s.nodes["Material Output"].inputs[0])


def sky(scene, night):
    s = Shader(scene.world.node_tree)
    # The reflected sky and the sky seen directly share the same horizon.
    aim, elev = (0.102, 0.016) if night else (0.288, 0.321)
    sun = Vector((cos(0.895) * aim - sin(0.895), sin(0.895) * aim + cos(0.895), elev)).normalized()
    tc = s.n("TexCoord")
    normal = tc.outputs["Normal"]
    sep = s.n("SeparateXYZ")
    s.plug(normal, sep.inputs[0])
    distance = s.n("VectorMath", operation="DISTANCE")
    s.plug(normal, distance.inputs[0])
    distance.inputs[1].default_value = tuple(-sun)
    d = distance.outputs["Value"]
    lut = ["f48661", "654f80", "213356", "091936"] if night else ["fce6c4", "79b5dc", "3974a4", "1f5484"]
    height = s.math("MULTIPLY", sep.outputs[2], -1)
    sky = s.ramp(height, list(zip([0, 0.09, 0.27, 0.8], lut)))
    halo = s.map(d, 0, 0.5, 1, 0)
    warm = (0.95, 0.27, 0.1, 1) if night else (1.4, 1.2, 0.93, 1)
    sky = s.mix(s.math("POWER", halo, 5), sky, warm, "ADD")
    layer = s.noise(normal, 6.7, 5, (1, 1, 4.6), 0.44)
    clouds = s.math("MULTIPLY", s.map(height, 0.008, 0.1), s.map(layer, 0.49, 0.66, 0, 0.56))
    sky = s.mix(clouds, sky, srgb("c97576" if night else "fff6d9"))
    sky = s.mix(
        s.map(d, 0.016, 0.010) if night else s.map(d, 0.022, 0.006),
        sky,
        tuple((8 if night else 20) * v for v in warm[:3]) + (1,),
        "ADD",
    )
    dome = s.n("Background")
    s.plug(sky, dome.inputs[0])
    dome.inputs[1].default_value = 0.53 if night else 1.03
    original = s.nodes["Background"]
    original.inputs[0].default_value = srgb("829adb" if night else "d5ebff")
    original.inputs[1].default_value = 0.34 if night else 0.42
    path = s.n("LightPath")
    m = s.n("MixShader")
    s.plug(s.math("MAXIMUM", path.outputs["Is Camera Ray"], path.outputs["Is Glossy Ray"]), m.inputs[0])
    s.plug(original.outputs[0], m.inputs[1])
    s.plug(dome.outputs[0], m.inputs[2])
    s.plug(m.outputs[0], s.nodes["World Output"].inputs["Surface"])
    light = bpy.data.lights.new("Coastal light", "SUN")
    light.color = srgb("a6c6ff" if night else "fff1d9")[:3]
    light.energy = 1.12 if night else 3.25
    light.specular_factor = 0.22 if night else 0.62
    light.angle = 0.075 if night else 0.036
    direction = Vector((6, -4, 4) if night else SUN_DIRECTION)
    sunlamp = add(
        bpy.data.objects.new("Coastal light", light),
        None,
        direction,
        (-direction).to_track_quat("-Z", "Y").to_euler(),
    )
    sunlamp.visible_glossy = not night
    if night:
        # Raking light from the sea side reveals the joints below the deck.
        fill = bpy.data.lights.new("Harbour bounce", "AREA")
        fill.shape = "DISK"
        fill.size = 9
        fill.energy = 440
        fill.color = srgb("b0cffc")[:3]
        position = Vector((1, -9, 0.6))
        direction = Vector((1, 0, -1.6)) - position
        lamp = add(
            bpy.data.objects.new("Harbour bounce", fill),
            None,
            position,
            direction.to_track_quat("-Z", "Y").to_euler(),
        )
        lamp.visible_glossy = False
    scene.cycles.max_bounces = 5
    scene.cycles.transmission_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.diffuse_bounces = 1
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.40 if night else 0.35
