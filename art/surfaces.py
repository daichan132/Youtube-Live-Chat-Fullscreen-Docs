"""Salt air, coach paint and track hardware. All texture lengths are in metres."""

import bpy
from geometry import srgb


class Surface:
    """Build a Principled material with texture coordinates local to each moving part."""

    def __init__(self, name, metal, rough, specular=0.46, glow=0.008):
        mat = bpy.data.materials[name]
        tree = mat.node_tree
        self.bsdf = tree.nodes["Principled BSDF"].inputs
        self.bsdf["Metallic"].default_value = metal
        self.bsdf["Specular IOR Level"].default_value = specular
        self.bsdf["Roughness"].default_value = rough
        self.bsdf["Emission Strength"].default_value = glow
        self.nodes = tree.nodes
        self.link = tree.links.new
        self.coords = self.node("TexCoord", "Local space")
        self.xyz = self.coords.outputs["Object"]

    def node(self, kind, label):
        n = self.nodes.new("ShaderNode" + kind)
        n.label = label
        return n

    def noise(self, name, scale, detail=3, stretch=None):
        v = self.xyz
        if stretch:
            mapping = self.node("VectorMath", name + " direction")
            mapping.operation = "MULTIPLY"
            self.link(v, mapping.inputs[0])
            mapping.inputs[1].default_value = stretch
            v = mapping.outputs[0]
        n = self.node("TexNoise", name)
        self.link(v, n.inputs["Vector"])
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = 0.58
        return n.outputs["Fac"]

    def tint(self, fac, stops, label):
        ramp = self.node("ValToRGB", label)
        self.link(fac, ramp.inputs[0])
        items = ramp.color_ramp.elements
        for i, (at, color) in enumerate(stops):
            point = items[i] if i < 2 else items.new(at)
            point.position = at
            point.color = srgb(color) if isinstance(color, str) else (color, color, color, 1)
        return ramp.outputs[0]

    def color(self, color):
        for socket in ("Base Color", "Emission Color"):
            self.link(color, self.bsdf[socket])

    def relief(self, fac, depth, strength, coat=False):
        bump = self.node("Bump", "Surface relief")
        self.link(fac, bump.inputs["Height"])
        bump.inputs["Strength"].default_value = strength
        bump.inputs["Distance"].default_value = depth
        self.link(bump.outputs[0], self.bsdf["Normal"])
        if coat:
            self.link(bump.outputs[0], self.bsdf["Coat Normal"])

    def vertical(self):
        split = self.node("SeparateXYZ", "Height on surface")
        self.link(self.coords.outputs["Generated"], split.inputs[0])
        return split.outputs["Z"]

    def multiply(self, a, b, strength):
        mix = self.node("MixRGB", "Layer tint")
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = strength
        self.link(a, mix.inputs[1])
        self.link(b, mix.inputs[2])
        return mix.outputs[0]


def coach_finish():
    for name, low, high in [
        ("Vermilion enamel", "e41c10", "ff3722"),
        ("Fresh paint", "f72a15", "ff5136"),
        ("Cream enamel", "f3ddb3", "fff5d7"),
    ]:
        lacquer = Surface(name, 0.065, 0.26, 0.34, 0.049)
        lacquer.bsdf["Coat Weight"].default_value = 0.69
        lacquer.bsdf["Coat Roughness"].default_value = 0.16
        # Very slight unevenness in the rolled panels bends long bands of reflected light.
        wall = lacquer.noise("Pressed sheet", 1.7, 1.3, (1, 1, 1.4))
        lacquer.relief(wall, 0.012, 0.35, coat=True)
        wear = lacquer.noise("Salt runoff", 2.9, 3, (1.2, 1.2, 0.33))
        pigments = lacquer.tint(wear, [(0.22, low), (0.63, high)], "Pigment")
        apron = lacquer.tint(
            lacquer.vertical(),
            [(0, 0.56), (0.22, 0.96), (0.68, 1), (0.97, 0.87), (1, 0.46)],
            "Dirt below the sill",
        )
        lacquer.color(lacquer.multiply(pigments, apron, 0.49))
        lacquer.link(lacquer.tint(wear, [(0.28, 0.18), (0.67, 0.084)], "Wax"), lacquer.bsdf["Coat Roughness"])

    roof = Surface("Roof zinc", 0.42, 0.61)
    patina = roof.noise("Rolled zinc", 6.5, 4, (0.32, 1, 1.4))
    roof.color(roof.tint(patina, [(0.24, "818986"), (0.48, "a6ada5"), (0.72, "b8bcb7")], "Oxide"))
    roof.relief(roof.noise("Pitted finish", 34, 2), 0.004, 0.36)
    roof.link(roof.tint(patina, [(0.22, 0.42), (0.74, 0.65)], "Tarnish"), roof.bsdf["Roughness"])

    for name, metal, low, high, roughness in [
        ("Aluminium", 0.77, "92a5a7", "c6d1c9", 0.245),
        ("Dark rail", 0.7, "344353", "596776", 0.34),
        ("Cast iron", 0.63, "101824", "273641", 0.53),
        ("Suspension", 0.53, "1f323c", "425867", 0.4),
    ]:
        part = Surface(name, metal, roughness)
        grain = part.noise("Rolled stock", 14, 2, (0.12, 1, 1.3))
        part.color(part.tint(grain, [(0.29, low), (0.68, high)], "Brushing"))
        part.relief(grain, 0.002, 0.22)
    gasket = Surface("Rubber gasket", 0.03, 0.51, 0.25)
    gasket.relief(gasket.noise("Rubber", 42, 1), 0.001, 0.2)


def bridge_finish():
    wood = Surface("Sleepers", 0, 0.78, 0.26)
    # Shift the fibres for each tie, repeating the sequence at the track period.
    offset = wood.node("VectorMath", "Cut from a different board")
    offset.operation = "ADD"
    wood.link(wood.xyz, offset.inputs[0])
    wood.link(wood.node("ObjectInfo", "Tie number").outputs["Object Index"], offset.inputs[1])
    wood.xyz = offset.outputs[0]
    knots = wood.noise("Sawn grain", 22, 2.4, (1, 0.105, 1.2))
    wood.color(
        wood.tint(knots, [(0.24, "2e2120"), (0.39, "49322a"), (0.57, "7e5140"), (0.76, "a47251")], "Creosote")
    )
    wood.relief(knots, 0.008, 0.51)

    for name, lo, hi, metal in [
        ("Steel", "352e2a", "704633", 0.48),
        ("Deck edging", "6d7a71", "b1c0ab", 0.42),
        ("Stonework", "756b54", "ccbf9c", 0.03),
        ("Posts", "223549", "5b7380", 0.52),
        ("Iron bolts", "54301d", "98704d", 0.55),
    ]:
        s = Surface(name, metal, 0.49)
        drip = s.noise("Rain", 3.4, 3, (1.4, 1.4, 0.26))
        base = s.tint(drip, [(0.23, lo), (0.73, hi)], "Weathering")
        salt = s.noise("Salt deposits", 17, 2)
        pits = s.tint(salt, [(0.26, 0.17), (0.4, 0.69), (0.58, 1)], "Oxidation")
        s.color(s.multiply(base, pits, 0.51))
        s.relief(salt, 0.006, 0.4)
    rail = Surface("Polished steel", 0.89, 0.19)
    bands = rail.noise("Wheel marks", 120, 1.2, (0.0005, 1, 1))
    rail.color(rail.tint(bands, [(0.31, "5e625a"), (0.66, "dadace")], "Rolled running face"))
    rail.link(rail.tint(bands, [(0.31, 0.34), (0.64, 0.13)], "Polishing"), rail.bsdf["Roughness"])


class Shader:
    """Construct linked procedural patterns shared by the stone, paint, sky and water."""

    def __init__(self, tree):
        self.nodes = tree.nodes
        self.link = tree.links.new

    def plug(self, value, socket):
        if isinstance(value, (float, int, tuple)):
            socket.default_value = value
        else:
            self.link(value, socket)

    def n(self, k, **props):
        n = self.nodes.new("ShaderNode" + k)
        for prop, v in props.items():
            setattr(n, prop, v)
        return n

    def math(self, k, a, b=0):
        n = self.n("Math", operation=k)
        self.plug(a, n.inputs[0])
        self.plug(b, n.inputs[1])
        return n.outputs[0]

    def ramp(self, value, stops):
        n = self.n("ValToRGB")
        e = n.color_ramp.elements
        for i, (p, c) in enumerate(stops):
            el = e[i] if i < 2 else e.new(p)
            el.position = p
            el.color = srgb(c) if isinstance(c, str) else c
        self.plug(value, n.inputs[0])
        return n.outputs[0]

    def noise(self, uv, scale, detail=3, stretch=None, distort=0.15):
        if stretch:
            m = self.n("VectorMath", operation="MULTIPLY")
            self.plug(uv, m.inputs[0])
            m.inputs[1].default_value = stretch
            uv = m.outputs[0]
        n = self.n("TexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = 0.54
        n.inputs["Distortion"].default_value = distort
        self.plug(uv, n.inputs["Vector"])
        return n.outputs["Fac"]

    def mix(self, f, a, b, method="MIX"):
        n = self.n("MixRGB", blend_type=method)
        for s, v in zip(n.inputs, (f, a, b)):
            self.plug(v, s)
        return n.outputs[0]

    def map(self, x, a, b, c=0, d=1):
        n = self.n("MapRange")
        for s, v in zip(n.inputs, (x, a, b, c, d)):
            self.plug(v, s)
        return n.outputs[0]

    def bump(self, h, dist, strength, norm=None):
        n = self.n("Bump")
        n.inputs["Distance"].default_value = dist
        n.inputs["Strength"].default_value = strength
        self.plug(h, n.inputs["Height"])
        if norm:
            self.plug(norm, n.inputs["Normal"])
        return n.outputs[0]
