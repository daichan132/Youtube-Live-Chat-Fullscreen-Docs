"""Modeling primitives for the coastal train. Units are metres."""

from math import cos, pi, sin, tau

import bpy
from mathutils import Vector


def srgb(hex_color):
    def linear(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return tuple(linear(n / 255) for n in bytes.fromhex(hex_color)) + (1,)


def material(name, color, shine=0.13, glow=0.04):
    """Paint with a deliberately narrow range of highlights."""
    m = bpy.data.materials.new(name)
    m.diffuse_color = srgb(color)
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = m.diffuse_color
    shader.inputs["Specular IOR Level"].default_value = shine
    shader.inputs["Roughness"].default_value = 0.5
    shader.inputs["Emission Color"].default_value = m.diffuse_color
    shader.inputs["Emission Strength"].default_value = glow
    return m


def ink(name, color, strength=1):
    """Flat distant colour, already tinted by atmospheric perspective."""
    m = bpy.data.materials.new(name)
    m.diffuse_color = srgb(color)
    tree = m.node_tree
    node = tree.nodes.new("ShaderNodeEmission")
    node.inputs[0].default_value = m.diffuse_color
    node.inputs[1].default_value = strength
    tree.links.new(node.outputs[0], tree.nodes["Material Output"].inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m


def add(obj, parent, location, rotation=(0, 0, 0), mat=None):
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location = location
    obj.rotation_euler = rotation
    if mat:
        obj.data.materials.append(mat)
    return obj


def group(name, parent=None, at=(0, 0, 0), rot=(0, 0, 0)):
    obj = bpy.data.objects.new(name, None)
    obj.empty_display_size = 0.15
    return add(obj, parent, at, rot)


def rounded(obj, width):
    modifier = obj.modifiers.new("Rounded edges", "BEVEL")
    modifier.width = width
    modifier.segments = 3
    if obj.type == "MESH":
        modifier.harden_normals = True
        obj.modifiers.new("Smooth faces", "WEIGHTED_NORMAL")
    return obj


def mesh(name, parent, mat, vertices, faces, at=(0, 0, 0), rot=(0, 0, 0), smooth=True, bevel=0):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    if smooth:
        data.polygons.foreach_set("use_smooth", [True] * len(faces))
    obj = add(bpy.data.objects.new(name, data), parent, at, rot, mat)
    return rounded(obj, bevel) if bevel else obj


def lathe(name, parent, mat, profile, at=(0, 0, 0), rot=(0, 0, 0), count=64, axis="x", caps=True):
    """Closed rings along an axis. Profile rows: position, two radii, vertical offset."""
    verts, faces = [], []
    for j, row in enumerate(profile):
        x, a = row[:2]
        b = row[2] if len(row) > 2 else a
        z0 = row[3] if len(row) > 3 else 0
        for i in range(count):
            t = tau * i / count
            y, z = a * cos(t), b * sin(t) + z0
            verts.append((x, y, z) if axis == "x" else (y, z, x) if axis == "z" else (-y, x, z))
            if j:
                p, q = (j - 1) * count + i, (j - 1) * count + (i + 1) % count
                faces.append((p, q, q + count, p + count))
    if caps:
        faces.extend([tuple(reversed(range(count))), tuple(range(len(verts) - count, len(verts)))])
    return mesh(name, parent, mat, verts, faces, at, rot)


def cylinder(name, parent, mat, a, b, r, bevel=0, count=40):
    a, b = Vector(a), Vector(b)
    h = (b - a).length / 2
    obj = lathe(
        name, parent, mat, [(-h, r), (h, r)], (a + b) / 2, (b - a).to_track_quat("Z", "Y").to_euler(), count, "z"
    )
    if bevel:
        rounded(obj, bevel)
    return obj


def tube(name, parent, mat, coords, radius, loop=False, smooth=True):
    d = bpy.data.curves.new(name, type="CURVE")
    d.dimensions = "3D"
    d.resolution_u = 10
    d.bevel_depth = radius
    d.bevel_resolution = 1
    d.use_fill_caps = True
    s = d.splines.new("BEZIER" if smooth else "POLY")
    points = s.bezier_points if smooth else s.points
    points.add(len(coords) - 1)
    for p, coord in zip(points, coords):
        if smooth:
            p.co = coord[:3]
            p.handle_left_type = p.handle_right_type = "AUTO"
        else:
            p.co = (*coord[:3], 1)
        if len(coord) == 4:
            p.radius = coord[3]
    s.use_cyclic_u = loop
    return add(bpy.data.objects.new(name, d), parent, (0, 0, 0), mat=mat)


def outline(w, h, r=0, steps=6):
    if not r:
        return [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    corners = [(w / 2 - r, h / 2 - r), (-w / 2 + r, h / 2 - r), (-w / 2 + r, -h / 2 + r), (w / 2 - r, -h / 2 + r)]
    return [
        (x + r * cos((i + j / steps) * pi / 2), y + r * sin((i + j / steps) * pi / 2))
        for i, (x, y) in enumerate(corners)
        for j in range(steps + 1)
    ]


def slab(name, parent, mat, at, profile, thickness, axis="z", bevel=0, rot=(0, 0, 0)):
    vertices = []
    n = len(profile)
    for t in [-thickness / 2, thickness / 2]:
        for x, y in profile:
            vertices.append((x, y, t) if axis == "z" else (t, x, y) if axis == "x" else (x, -t, y))
    faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    faces.extend([tuple(reversed(range(n))), tuple(range(n, n * 2))])
    return mesh(name, parent, mat, vertices, faces, at, rot, smooth=False, bevel=bevel)


def box(name, parent, mat, at, size, bevel=0, rot=(0, 0, 0)):
    x, y, z = size
    return slab(name, parent, mat, at, outline(x, y), z, bevel=bevel, rot=rot)


def lettering(parent, mat, body, p, size, axis="x"):
    data = bpy.data.curves.new("Enamel lettering", type="FONT")
    data.body = body
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    data.size = size
    data.space_character = 1.18
    data.offset = 0.002
    return add(bpy.data.objects.new(body, data), parent, p, (pi / 2, 0, pi / 2 if axis == "x" else 0), mat)


def motion(obj, path, index, expr):
    obj.driver_add(path, index).driver.expression = expr.replace("@", "((frame-1)/192)")
