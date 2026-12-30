"""Paints what people wear: every part gets a hand-painted material, and all of it is baked into one set of textures with Cycles.

Supports build.py and is not run directly. Runs inside Blender. Colors are worked with as they appear on the screen, as a painter would.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Vector

here = os.path.dirname(os.path.abspath(__file__))
means = {}


def picture(name):
    """One of the painted materials, or a picture made for one character (a path)."""
    path = name if os.path.sep in name else f"{here}/Data/Textures/{name}.jpg"
    image = bpy.data.images.get(path) or bpy.data.images.load(path)
    image.name = path
    image.colorspace_settings.name = "Non-Color"
    # The transparency of a decal is a mark for metal, it must not darken the color below it.
    image.alpha_mode = "CHANNEL_PACKED"
    if name not in means:
        pixels = np.array(image.pixels[:], np.float32).reshape(-1, 4)
        means[name] = np.maximum(pixels[:, :3].mean(0), 0.02)
    return image, means[name]


# What a material is made of: its picture, how many meters one picture spans, contrast, shine, metal, bumps, wear along edges, dirt in corners.
presets = {
    "leather": dict(image="leather", span=0.34, contrast=0.85, rough=0.5, metal=0.0, bump=0.35, wear=0.45, dirt=0.75),
    "gloss": dict(image="leather", span=0.5, contrast=0.35, rough=0.22, metal=0.0, bump=0.12, wear=0.35, dirt=0.8),
    "suede": dict(image="leather", span=0.3, contrast=0.6, rough=0.85, metal=0.0, bump=0.3, wear=0.3, dirt=0.7),
    "linen": dict(image="linen", span=0.5, contrast=0.9, rough=0.9, metal=0.0, bump=0.3, wear=0.1, dirt=0.7),
    "cloth": dict(image="silk", span=0.5, contrast=0.35, rough=0.75, metal=0.0, bump=0.12, wear=0.1, dirt=0.7, along=True),
    "silk": dict(image="silk", span=0.55, contrast=0.75, rough=0.4, metal=0.0, bump=0.2, wear=0.1, dirt=0.65, along=True),
    "steel": dict(image="steel", span=0.4, contrast=0.8, rough=0.34, metal=0.55, bump=0.12, wear=0.75, dirt=0.85),
    "iron": dict(image="steel", span=0.3, contrast=0.9, rough=0.5, metal=0.45, bump=0.3, wear=0.55, dirt=0.9),
    "rust": dict(image="leather", span=0.2, contrast=1.15, rough=0.68, metal=0.22, bump=0.55, wear=0.75, dirt=0.95, worn=(1.75, 1.6, 1.5)),
    "gold": dict(image="gold", span=0.25, contrast=0.6, rough=0.3, metal=0.55, bump=0.1, wear=0.7, dirt=0.9),
    "wood": dict(image="wood", span=0.35, contrast=0.8, rough=0.6, metal=0.0, bump=0.3, wear=0.3, dirt=0.75, along=True),
    "bone": dict(image="bone", span=0.25, contrast=0.8, rough=0.55, metal=0.0, bump=0.2, wear=0.3, dirt=0.85),
    "rope": dict(image="linen", span=0.12, contrast=0.8, rough=0.9, metal=0.0, bump=0.3, wear=0.2, dirt=0.9),
    "fur": dict(image="fur", span=0.22, contrast=0.9, rough=0.95, metal=0.0, bump=0.5, wear=0.0, dirt=0.7, along=True),
    "skin": dict(image="leather", span=0.4, contrast=0.12, rough=0.55, metal=0.0, bump=0.05, wear=0.1, dirt=0.6),
    "plain": dict(image="silk", span=0.5, contrast=0.1, rough=0.5, metal=0.0, bump=0.0, wear=0.2, dirt=0.7),
}


def hex_color(c):
    if isinstance(c, str):
        c = c.lstrip("#")
        return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return tuple(c)


class Nodes:
    """A short way to write node trees."""

    def __init__(self, material):
        material.use_nodes = True
        self.t = material.node_tree
        self.t.nodes.clear()

    def new(self, kind, **settings):
        n = self.t.nodes.new(kind)
        for k, v in settings.items():
            setattr(n, k, v)
        return n

    def set(self, socket, value):
        if hasattr(value, "is_output") or isinstance(value, bpy.types.NodeSocket):
            self.t.links.new(value, socket)
        elif value is not None:
            if isinstance(value, (tuple, list, np.ndarray)):
                value = tuple(float(x) for x in value)
                if len(socket.default_value) == 4 and len(value) == 3:
                    value = value + (1.0,)
            socket.default_value = value

    def math(self, operation, a, b=None, clamp=False):
        n = self.new("ShaderNodeMath", operation=operation, use_clamp=clamp)
        self.set(n.inputs[0], a)
        if b is not None:
            self.set(n.inputs[1], b)
        return n.outputs[0]

    def mix(self, factor, a, b, blend="MIX"):
        n = self.new("ShaderNodeMix", data_type="RGBA", blend_type=blend)
        self.set(n.inputs[0], factor)
        self.set(n.inputs[6], a)
        self.set(n.inputs[7], b)
        return n.outputs[2]

    def ramp(self, value, a, b, low=0.0, high=1.0):
        n = self.new("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        for i, x in enumerate((value, a, b, low, high)):
            self.set(n.inputs[i], x)
        return n.outputs[0]


def painted(name, looks):
    """A Blender material for a part, with sockets kept for each of the passes."""
    k = {**presets[name], **looks}
    material = bpy.data.materials.new(name)
    n = Nodes(material)
    image, mean = picture(k["image"])
    texture = n.new("ShaderNodeTexImage", image=image)
    mapping = n.new("ShaderNodeMapping")
    s = 1.0 / k["span"]
    if k.get("along"):
        source = n.new("ShaderNodeUVMap", uv_map="Meters").outputs[0]
    else:
        source = n.new("ShaderNodeTexCoord").outputs["Object"]
        texture.projection, texture.projection_blend = "BOX", 0.35
    n.set(mapping.inputs["Vector"], source)
    mapping.inputs["Scale"].default_value = (s, s, s)
    mapping.inputs["Location"].default_value = (k.get("shift", 0.0), k.get("shift", 0.0) * 1.7, 0.3)
    n.set(texture.inputs[0], mapping.outputs[0])
    normalized = n.mix(1.0, texture.outputs[0], tuple(1 / m for m in mean), "MULTIPLY")
    if k.get("grey", True):
        grey = n.new("ShaderNodeRGBToBW")
        n.set(grey.inputs[0], normalized)
        # A little of the painter's own color stays in, the rest follows the tint.
        normalized = n.mix(k.get("chroma", 0.25), grey.outputs[0], normalized)
    detail = n.mix(k["contrast"], (1, 1, 1), normalized)
    fit = n.new("ShaderNodeUVMap", uv_map="Fit").outputs[0]
    gilded = 0.0
    if "decal" in k:
        picture_node = n.new("ShaderNodeTexImage", image=picture(k["decal"])[0], extension="EXTEND")
        n.set(picture_node.inputs[0], fit)
        tint = picture_node.outputs[0]
        # The transparency of a decal says where it is metal.
        gilded = n.math("SUBTRACT", 1.0, picture_node.outputs[1])
    else:
        tint = hex_color(k.get("color", "#8a5a3a"))
    color = n.mix(1.0, tint, detail, "MULTIPLY")
    if "color2" in k:
        fade = n.new("ShaderNodeSeparateXYZ")
        n.set(fade.inputs[0], fit)
        a, b = k.get("fade", (0.0, 1.0))
        color = n.mix(n.ramp(fade.outputs[1], a, b), color, n.mix(1.0, hex_color(k["color2"]), detail, "MULTIPLY"))
    geometry = n.new("ShaderNodeNewGeometry")
    split = n.new("ShaderNodeSeparateXYZ")
    n.set(split.inputs[0], geometry.outputs["Normal"])
    # Light from above, painted in.
    color = n.mix(1.0, color, n.ramp(split.outputs[2], -1.0, 1.0, 1 - k.get("light", 0.2), 1 + k.get("light", 0.2) * 0.6), "MULTIPLY")
    if k["metal"] > 0.3 or k["rough"] < 0.3:
        # Glossy things get a painted band of sky and a dark horizon under it.
        band = n.ramp(split.outputs[2], 0.05, 0.55)
        under = n.ramp(split.outputs[2], -0.45, 0.0)
        color = n.mix(n.math("MULTIPLY", band, 0.35), color, n.mix(1.0, color, (1.55, 1.55, 1.6), "MULTIPLY"))
        color = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, under), 0.3), color, n.mix(1.0, color, (0.55, 0.52, 0.55), "MULTIPLY"))
    folds = k.get("folds", 0.55)
    if folds:
        # Hollows are painted darker and ridges lighter, the way a brush would follow the form.
        point = geometry.outputs["Pointiness"]
        color = n.mix(n.math("MULTIPLY", n.ramp(point, 0.5, 0.44), folds), color, n.mix(1.0, color, k.get("shade", (0.42, 0.33, 0.36)), "MULTIPLY"))
        color = n.mix(n.math("MULTIPLY", n.ramp(point, 0.5, 0.57), folds * 0.8), color, n.mix(1.0, color, k.get("ridge", (1.45, 1.4, 1.35)), "MULTIPLY"))
    bevel = n.new("ShaderNodeBevel", samples=6)
    bevel.inputs["Radius"].default_value = k.get("edge", 0.006)
    bent = n.new("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    n.set(bent.inputs[0], bevel.outputs[0])
    n.set(bent.inputs[1], geometry.outputs["Normal"])
    # A corner that points out catches wear, one that points in gathers dirt: the two are told apart by the occlusion.
    occlusion = n.new("ShaderNodeAmbientOcclusion", samples=24)
    occlusion.inputs["Distance"].default_value = k.get("reach", 0.09)
    ao = occlusion.outputs[1]
    edge = n.ramp(n.math("SUBTRACT", 1.0, bent.outputs["Value"]), 0.02, 0.2)
    edge = n.math("MULTIPLY", edge, n.ramp(ao, 0.45, 0.75))
    broken = n.new("ShaderNodeTexNoise")
    broken.inputs["Scale"].default_value = 28
    edge = n.math("MULTIPLY", edge, n.ramp(broken.outputs[0], 0.35, 0.6, 0.35, 1.0))
    worn = n.mix(1.0, color, k.get("worn", (1.7, 1.6, 1.5)), "MULTIPLY")
    color = n.mix(n.math("MULTIPLY", edge, k["wear"]), color, worn)
    dark = n.ramp(ao, 0.1, 0.95)
    color = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, dark), k["dirt"]), color, n.mix(1.0, color, k.get("shade", (0.3, 0.22, 0.26)), "MULTIPLY"))
    luma = n.new("ShaderNodeRGBToBW")
    n.set(luma.inputs[0], normalized)
    rough = n.math("ADD", k["rough"], n.math("MULTIPLY", n.math("SUBTRACT", 1.0, luma.outputs[0]), 0.18), True)
    metal = k["metal"]
    if "decal" in k:
        rough = n.math("ADD", n.math("MULTIPLY", rough, n.math("SUBTRACT", 1.0, gilded)), n.math("MULTIPLY", gilded, 0.32))
        metal = n.math("MULTIPLY", gilded, 0.55)
    surface = n.new("ShaderNodeCombineColor")
    n.set(surface.inputs[0], n.ramp(ao, 0.0, 0.9))
    n.set(surface.inputs[1], rough)
    n.set(surface.inputs[2], metal)
    height = luma.outputs[0]
    if "decal" in k:
        height = n.math("ADD", height, n.math("MULTIPLY", gilded, 1.2))
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = min(k["bump"], 1.0)
    bump.inputs["Distance"].default_value = 0.004
    n.set(bump.inputs["Height"], height)
    diffuse = n.new("ShaderNodeBsdfDiffuse")
    n.set(diffuse.inputs["Normal"], bump.outputs[0])
    emission = n.new("ShaderNodeEmission")
    out = n.new("ShaderNodeOutputMaterial")
    target = n.new("ShaderNodeTexImage")
    n.t.nodes.active = target
    material["passes"] = "ready"
    material_sockets[material.name] = dict(color=color, surface=surface.outputs[0], diffuse=diffuse.outputs[0], emission=emission, out=out, target=target, n=n)
    return material


material_sockets = {}


def start(samples=32):
    """An empty scene that bakes on the graphics card where there is one."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    material_sockets.clear()
    means.clear()
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.world = bpy.data.worlds.new("World")
    scene.view_settings.view_transform = "Raw"
    try:
        preferences = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("CUDA", "OPTIX", "HIP", "METAL"):
            try:
                preferences.compute_device_type = kind
                preferences.get_devices()
                devices = [d for d in preferences.devices if d.type == kind]
                if devices:
                    for d in preferences.devices:
                        d.use = d.type == kind
                    scene.cycles.device = "GPU"
                    break
            except TypeError:
                continue
    except KeyError:
        pass


def to_blender(v):
    return np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)


def add_object(name, v, faces, materials=(), slots=None, sharp=None):
    """A mesh in the scene, from vertices in the game's axes."""
    mesh = bpy.data.meshes.new(name)
    polygons = [[i for i in f if i >= 0] for f in np.asarray(faces).tolist()]
    mesh.from_pydata(to_blender(v).tolist(), [], polygons)
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    for m in materials:
        mesh.materials.append(m)
    if slots is not None:
        mesh.polygons.foreach_set("material_index", list(slots))
    if sharp:
        mesh.set_sharp_from_angle(angle=sharp)
    o = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(o)
    return o


def set_uv(mesh, layer, values):
    mesh.uv_layers.new(name=layer, do_init=False)
    mesh.uv_layers[layer].data.foreach_set("uv", np.asarray(values, np.float32).reshape(-1))


def corner_values(piece, per_corner=None, per_vertex=None):
    """Values in the order of a mesh's face corners."""
    ok = piece.f.reshape(-1) >= 0
    if per_corner is not None:
        return per_corner.reshape(-1, 2)[ok]
    return per_vertex[piece.f.reshape(-1)[ok]]


def select(objects):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def lay_out(objects, unwrapped, size, margin=3, sizes=None):
    """Puts the islands of all parts side by side into one square. Parts without a layout of their own are unwrapped first. Sizes gives objects, by name, a greater or smaller share."""
    for o in objects:
        mesh = o.data
        mesh.uv_layers.active = mesh.uv_layers["Atlas"]
    need = [o for o in objects if o.name in unwrapped]
    if need:
        select(need)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0.0, scale_to_bounds=False)
        bpy.ops.object.mode_set(mode="OBJECT")
    select(objects)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    if sizes:
        bpy.ops.object.mode_set(mode="OBJECT")
        for o in objects:
            layer = o.data.uv_layers["Atlas"].data
            uv = np.empty(len(layer) * 2, np.float32)
            layer.foreach_get("uv", uv)
            layer.foreach_set("uv", uv * sizes.get(o.name, 1.0))
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, rotate_method="AXIS_ALIGNED", margin_method="FRACTION", margin=margin / size, shape_method="AABB")
    bpy.ops.object.mode_set(mode="OBJECT")


def bake(objects, size, passes=("color", "surface", "normal"), samples=32, margin=6):
    """Bakes the painted materials of objects that share a layout. Returns pictures as arrays, top row first."""
    scene = bpy.context.scene
    scene.cycles.samples = samples
    results = {}
    for name in passes:
        image = bpy.data.images.new(f"bake_{name}", size, size, alpha=False, float_buffer=True)
        image.colorspace_settings.name = "Non-Color"
        for o in objects:
            for m in o.data.materials:
                s = material_sockets[m.name]
                s["target"].image = image
                s["n"].t.nodes.active = s["target"]
                if name == "normal":
                    s["n"].t.links.new(s["diffuse"], s["out"].inputs[0])
                else:
                    s["n"].t.links.new(s[name], s["emission"].inputs[0])
                    s["n"].t.links.new(s["emission"].outputs[0], s["out"].inputs[0])
        for o in objects:
            o.data.uv_layers.active = o.data.uv_layers["Atlas"]
        select(objects)
        bpy.ops.object.bake(type="NORMAL" if name == "normal" else "EMIT", margin=margin, use_clear=True)
        pixels = np.array(image.pixels[:], np.float32).reshape(size, size, 4)[::-1, :, :3]
        results[name] = pixels.copy()
        bpy.data.images.remove(image)
    return results


def plain_ao(o, size, uv, distance=0.12, samples=64):
    """How open each place of a body is to its surroundings, and how it curves, in the layout named."""
    m = bpy.data.materials.new("ao")
    n = Nodes(m)
    ao = n.new("ShaderNodeAmbientOcclusion", samples=16)
    ao.inputs["Distance"].default_value = distance
    near = n.new("ShaderNodeAmbientOcclusion", samples=16)
    near.inputs["Distance"].default_value = 0.025
    geometry = n.new("ShaderNodeNewGeometry")
    c = n.new("ShaderNodeCombineColor")
    n.set(c.inputs[0], ao.outputs[1])
    n.set(c.inputs[1], geometry.outputs["Pointiness"])
    n.set(c.inputs[2], near.outputs[1])
    e = n.new("ShaderNodeEmission")
    n.set(e.inputs[0], c.outputs[0])
    out = n.new("ShaderNodeOutputMaterial")
    n.t.links.new(e.outputs[0], out.inputs[0])
    target = n.new("ShaderNodeTexImage")
    image = bpy.data.images.new("ao", size, size, alpha=False, float_buffer=True)
    image.colorspace_settings.name = "Non-Color"
    target.image = image
    n.t.nodes.active = target
    o.data.materials.clear()
    o.data.materials.append(m)
    o.data.uv_layers.active = o.data.uv_layers[uv]
    bpy.context.scene.cycles.samples = samples
    select([o])
    bpy.ops.object.bake(type="EMIT", margin=4, use_clear=True)
    out = np.array(image.pixels[:], np.float32).reshape(size, size, 4)[::-1, :, :3].copy()
    bpy.data.images.remove(image)
    return out


def values(o, size, uv, **fields):
    """Values given per vertex, three each, as pictures in the layout named."""
    out = {}
    o.data.uv_layers.active = o.data.uv_layers[uv]
    bpy.context.scene.cycles.samples = 1
    for name, field in fields.items():
        o.data.attributes.new(name, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.asarray(field, np.float32).reshape(-1))
        m = bpy.data.materials.new(name)
        n = Nodes(m)
        e = n.new("ShaderNodeEmission")
        n.t.links.new(n.new("ShaderNodeAttribute", attribute_name=name).outputs["Vector"], e.inputs[0])
        n.t.links.new(e.outputs[0], n.new("ShaderNodeOutputMaterial").inputs[0])
        target = n.new("ShaderNodeTexImage")
        target.image = image = bpy.data.images.new(name, size, size, alpha=False, float_buffer=True)
        image.colorspace_settings.name = "Non-Color"
        n.t.nodes.active = target
        o.data.materials.clear()
        o.data.materials.append(m)
        select([o])
        bpy.ops.object.bake(type="EMIT", margin=4, use_clear=True)
        out[name] = np.array(image.pixels[:], np.float32).reshape(size, size, 4)[::-1, :, :3].copy()
        bpy.data.images.remove(image)
    return out


def daylight(o, size, uv, spots, ways, samples=64, sky=0.3, high=45.0):
    """How brightly each place of a body is lit from above, in the layout named: 1 where it is upright and lies open, more where it looks up. A part of it (sky) comes from a sky that is brightest above, the rest from a soft sun that stands before whatever side is looked at, so many degrees high, so that all that juts out has a clear lower edge.
    The body is moved to the places given for it, and nothing else throws a shadow. Ways say for every vertex to which side it looks, small forms aside."""
    scene = bpy.context.scene
    others = [x for x in scene.objects if x is not o and not x.hide_render]
    side = values(o, size, uv, Way=ways)["Way"]
    before = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", before)
    o.data.vertices.foreach_set("co", to_blender(spots).astype(np.float32).reshape(-1))
    o.data.update()
    for x in others:
        x.hide_render = True
    m = bpy.data.materials.new("daylight")
    n = Nodes(m)
    n.t.links.new(n.new("ShaderNodeBsdfDiffuse").outputs[0], n.new("ShaderNodeOutputMaterial").inputs[0])
    target = n.new("ShaderNodeTexImage")
    target.image = image = bpy.data.images.new("daylight", size, size, alpha=False, float_buffer=True)
    image.colorspace_settings.name = "Non-Color"
    n.t.nodes.active = target
    o.data.materials.clear()
    o.data.materials.append(m)
    o.data.uv_layers.active = o.data.uv_layers[uv]
    select([o])

    def lit(samples):
        scene.cycles.samples = samples
        bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, margin=4, use_clear=True)
        return np.array(image.pixels[:], np.float32).reshape(size, size, 4)[::-1, :, 0].copy()

    n = Nodes(scene.world)
    way = n.new("ShaderNodeSeparateXYZ")
    n.set(way.inputs[0], n.new("ShaderNodeTexCoord").outputs["Generated"])
    above = n.new("ShaderNodeBackground")
    n.set(above.inputs["Strength"], n.ramp(way.outputs[2], 0.0, 0.9))
    n.t.links.new(above.outputs[0], n.new("ShaderNodeOutputWorld").inputs[0])
    # Both are told in shares of what an upright open place gets of them.
    out = lit(samples) / 0.31 * sky
    n.t.nodes.clear()
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy, sun.data.angle = math.pi, math.radians(40)
    sun.rotation_mode = "QUATERNION"
    scene.collection.objects.link(sun)
    aside, up = math.cos(math.radians(high)), math.sin(math.radians(high))
    for x, z in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        sun.rotation_quaternion = Vector((x * aside, -z * aside, up)).to_track_quat("Z", "Y")
        share = np.maximum(side[..., 0] * x + side[..., 2] * z, 0) ** 2 / np.maximum(side[..., 0] ** 2 + side[..., 2] ** 2, 1e-6)
        out += share * lit(max(samples // 4, 16)) / (0.99 * aside) * (1 - sky)
    bpy.data.objects.remove(sun)
    bpy.data.images.remove(image)
    o.data.vertices.foreach_set("co", before)
    o.data.update()
    for x in others:
        x.hide_render = False
    return out
