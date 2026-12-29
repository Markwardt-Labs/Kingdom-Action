"""Renders the title of the game: chiseled chrome letters, with a sword for the T.

Run inside Blender 4.2: blender -b --factory-startup --python logo.py -- <out.png> [width]
"""
import math
import os
import sys

import bpy
from mathutils import Vector

repository = os.path.abspath(f"{os.path.dirname(os.path.abspath(__file__))}/../../..")
font_path = f"{repository}/Assets/Interface/Fonts/NewRocker.ttf"
words = sys.argv[sys.argv.index("--") + 1:]
out = os.path.abspath(words[0])
width = int(words[1]) if len(words) > 1 else 1800

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
font = bpy.data.fonts.load(font_path)


def nodes(material):
    material.use_nodes = True
    tree = material.node_tree
    tree.nodes.clear()
    return tree, tree.nodes.new("ShaderNodeOutputMaterial")


def chrome():
    m = bpy.data.materials.new("Chrome")
    tree, end = nodes(m)
    n, l = tree.nodes, tree.links
    b = n.new("ShaderNodeBsdfPrincipled")
    b.inputs["Metallic"].default_value = 1
    b.inputs["Roughness"].default_value = 0.11
    b.inputs["Base Color"].default_value = (0.86, 0.87, 0.92, 1)
    # The faces are flat, but mirror as if every line of letters were bent outward: sky at the top, fire at the bottom.
    place = n.new("ShaderNodeNewGeometry")
    split = n.new("ShaderNodeSeparateXYZ")
    l.new(place.outputs["Position"], split.inputs[0])
    row = n.new("ShaderNodeMath")
    row.operation = "GREATER_THAN"
    row.inputs[1].default_value = -0.28
    l.new(split.outputs["Y"], row.inputs[0])
    middle_of = n.new("ShaderNodeMapRange")
    middle_of.inputs["To Min"].default_value, middle_of.inputs["To Max"].default_value = -1.19, 0.67
    l.new(row.outputs[0], middle_of.inputs["Value"])
    off = n.new("ShaderNodeMath")
    off.operation = "SUBTRACT"
    l.new(split.outputs["Y"], off.inputs[0])
    l.new(middle_of.outputs["Result"], off.inputs[1])
    ripple = n.new("ShaderNodeTexNoise")
    ripple.inputs["Scale"].default_value = 1.3
    l.new(place.outputs["Position"], ripple.inputs["Vector"])
    wave = n.new("ShaderNodeMath")
    wave.operation = "MULTIPLY_ADD"
    wave.inputs[1].default_value, wave.inputs[2].default_value = 0.42, -0.21
    l.new(ripple.outputs["Fac"], wave.inputs[0])
    both = n.new("ShaderNodeMath")
    both.operation = "MULTIPLY_ADD"
    both.inputs[1].default_value = 0.62
    l.new(off.outputs[0], both.inputs[0])
    l.new(wave.outputs[0], both.inputs[2])
    tilt = n.new("ShaderNodeCombineXYZ")
    l.new(both.outputs[0], tilt.inputs["Y"])
    add = n.new("ShaderNodeVectorMath")
    l.new(place.outputs["Normal"], add.inputs[0])
    l.new(tilt.outputs[0], add.inputs[1])
    even = n.new("ShaderNodeVectorMath")
    even.operation = "NORMALIZE"
    l.new(add.outputs[0], even.inputs[0])
    l.new(even.outputs[0], b.inputs["Normal"])
    l.new(b.outputs[0], end.inputs[0])
    return m


def plain(name, color, metallic, roughness):
    m = bpy.data.materials.new(name)
    tree, end = nodes(m)
    b = tree.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = roughness
    tree.links.new(b.outputs[0], end.inputs[0])
    return m


steel = chrome()
iron = plain("Iron", (0.03, 0.022, 0.03), 0.8, 0.42)
gold = plain("Gold", (0.95, 0.52, 0.13), 1, 0.24)
leather = plain("Leather", (0.16, 0.03, 0.02), 0, 0.5)


def text(body, size, at, extrude, bevel, material, offset=0.0, resolution=3):
    curve = bpy.data.curves.new(body, "FONT")
    curve.body, curve.font, curve.size = body, font, size
    curve.extrude, curve.bevel_depth, curve.bevel_resolution, curve.offset = extrude, bevel, resolution, offset
    # The font sets its letters so tight that neighbouring stems read as one more letter.
    curve.resolution_u, curve.space_character = 10, 1.1
    o = bpy.data.objects.new(body, curve)
    scene.collection.objects.link(o)
    o.location = at
    o.data.materials.append(material)
    bpy.context.view_layer.update()
    return blunted(o)


def blunted(o):
    """Widening an outline shoots a needle out of a corner that doubles back (X, A), so those tips are cut off first."""
    letters = o.data.copy()
    letters.extrude, letters.bevel_depth, letters.offset, letters.fill_mode = 0, 0, 0, "NONE"
    bare = bpy.data.objects.new("Outline", letters)
    scene.collection.objects.link(bare)
    bpy.context.view_layer.update()
    outline = bpy.data.meshes.new_from_object(bare.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(bare)
    joined = {frozenset(e.vertices) for e in outline.edges}
    curve = bpy.data.curves.new(o.name, "CURVE")
    curve.dimensions, curve.fill_mode = "2D", "BOTH"
    curve.extrude, curve.offset = o.data.extrude, o.data.offset
    curve.bevel_depth, curve.bevel_resolution = o.data.bevel_depth, o.data.bevel_resolution
    loop = []
    for i, v in enumerate(outline.vertices):
        if not loop or (v.co.xy - loop[-1]).length > 0.02:
            loop.append(v.co.xy.copy())
        # A loop is a run of neighbouring vertices, closed by an edge back to its first.
        if frozenset((i, i + 1)) in joined:
            continue
        points = []
        for k, here in enumerate(loop):
            back, on = loop[k - 1] - here, loop[(k + 1) % len(loop)] - here
            if back.angle(on, math.pi) < math.radians(30):
                points += [here + back.normalized() * min(0.05, back.length / 2), here + on.normalized() * min(0.05, on.length / 2)]
            else:
                points.append(here)
        spline = curve.splines.new("POLY")
        spline.points.add(len(points) - 1)
        for point, at in zip(spline.points, points):
            point.co = (at.x, at.y, 0, 1)
        spline.use_cyclic_u = True
        loop = []
    held = bpy.data.objects.new(o.name, curve)
    scene.collection.objects.link(held)
    held.location = o.location
    curve.materials.append(o.data.materials[0])
    bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    return held


def ends(o):
    xs = [(o.matrix_world @ Vector(c)).x for c in o.bound_box]
    return min(xs), max(xs)


def word(body, size, x, y, tilt=0.0):
    """Letters in front of a wider dark plate of themselves."""
    face = text(body, size, (x, y, 0.06), 0.0, 0.05, steel, offset=-0.012, resolution=0)
    back = text(body, size, (x, y, -0.12), 0.08, 0.05, iron, offset=0.06)
    return face, back


def mesh(name, points, faces, material, smooth=False):
    m = bpy.data.meshes.new(name)
    m.from_pydata(points, [], faces)
    m.materials.append(material)
    o = bpy.data.objects.new(name, m)
    scene.collection.objects.link(o)
    if smooth:
        for p in m.polygons:
            p.use_smooth = True
    return o


def lathe(name, profile, material, sides=40):
    points, faces = [], []
    for y, r in profile:
        points += [(r * math.cos(2 * math.pi * k / sides), y, r * math.sin(2 * math.pi * k / sides)) for k in range(sides)]
    for i in range(len(profile) - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    return mesh(name, points, faces, material, True)


def sword(x, y, tall):
    """A sword standing on its point, whose guard is the bar of the T."""
    parts = []
    w, d = 0.17 * tall / 2.2, 0.075
    top, tip = 0.0, -tall
    outline = [(top, w * 1.12), (top - 0.12, w), (tip + 0.42, w * 0.8), (tip, 0.004)]
    points, faces = [], []
    for v, s in outline:
        points += [(-s, v, 0), (-s * 0.22, v, d), (s * 0.22, v, d), (s, v, 0), (0, v, -d)]
    # The fuller runs down two thirds of the blade.
    for i in range(len(outline) - 1):
        for k in range(5):
            a, b = i * 5 + k, i * 5 + (k + 1) % 5
            faces.append((a, a + 5, b + 5, b))
    parts.append(mesh("Blade", points, faces, steel))
    half = 0.56 * tall / 2.2
    guard = []
    rows = 24
    points, faces = [], []
    for i in range(rows + 1):
        t = i / rows * 2 - 1
        r = 0.062 + 0.05 * abs(t) ** 3
        bend = -0.13 * abs(t) ** 2.4
        sides = 16
        points += [(t * half, bend + r * math.cos(2 * math.pi * k / sides) * 1.15, r * math.sin(2 * math.pi * k / sides) * 1.1) for k in range(sides)]
        if i:
            for k in range(sides):
                a, b = (i - 1) * sides + k, (i - 1) * sides + (k + 1) % sides
                faces.append((a, b, b + sides, a + sides))
    faces += [tuple(range(15, -1, -1)), tuple(rows * 16 + k for k in range(16))]
    parts.append(mesh("Guard", points, faces, gold, True))
    grip = [(0.05 + 0.46 * i / 24, 0.055 + 0.012 * math.sin(i * math.pi)) for i in range(25)]
    grip = [(v, 0.056 + 0.008 * (1 if i % 3 == 0 else 0)) for i, (v, _) in enumerate(grip)]
    parts.append(lathe("Grip", grip, leather))
    parts.append(lathe("Pommel", [(0.5 + 0.2 * t, 0.115 * math.sqrt(max(1 - (2 * t - 1) ** 2, 0.0)) + 0.001) for t in [i / 16 for i in range(17)]], gold))
    for o in parts:
        o.location = (x, y, 0.16)
        o.scale = (1, 1, 1.25)
    return parts


# MAXIMUM on top, MIGHT below it, both as wide as they come out. The sword is the T.
m_face, m_back = word("MAXIMUM", 2.0, 0, 0)
left, right = ends(m_back)
middle = (left + right) / 2
face, back = word("MIGH", 2.0, 0, -1.86)
first, last = ends(back)
# From the end of the letters to the middle of the sword, and on to the tip of its guard.
gap, reach = 0.56, 0.58
total = (last - first) + gap + reach
start = middle - total / 2
for o in (face, back):
    o.location.x += start - first
sword(start + (last - first) + gap, -0.62, 2.25)
# What the chrome mirrors: a night sky above a burning horizon.
world = bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
tree = world.node_tree
n, l = tree.nodes, tree.links
place = n.new("ShaderNodeTexCoord")
split = n.new("ShaderNodeSeparateXYZ")
l.new(place.outputs["Generated"], split.inputs[0])
ramp = n.new("ShaderNodeValToRGB")
colors = [(0.0, (0.05, 0.006, 0.004)), (0.33, (0.5, 0.05, 0.008)), (0.455, (1.7, 0.5, 0.1)), (0.495, (2.6, 1.6, 0.8)), (0.505, (0.012, 0.012, 0.03)), (0.62, (0.05, 0.07, 0.2)), (0.8, (0.45, 0.6, 1.1)), (1.0, (2.3, 2.5, 2.9))]
while len(ramp.color_ramp.elements) < len(colors):
    ramp.color_ramp.elements.new(0.5)
for e, (at, c) in zip(ramp.color_ramp.elements, colors):
    e.position, e.color = at, (*c, 1)
up = n.new("ShaderNodeMapRange")
up.inputs["From Min"].default_value, up.inputs["From Max"].default_value = -1, 1
l.new(split.outputs["Y"], up.inputs["Value"])
l.new(up.outputs["Result"], ramp.inputs["Fac"])
l.new(ramp.outputs["Color"], n["Background"].inputs["Color"])
n["Background"].inputs["Strength"].default_value = 0.9

for at, color, power, reach in (((-6, 5, 7), (0.75, 0.85, 1), 700, 3), ((9, -6, 5), (1, 0.42, 0.12), 900, 3), ((3, 7, 4), (1, 0.95, 0.9), 420, 1.5)):
    lamp = bpy.data.lights.new("Lamp", "AREA")
    lamp.color, lamp.energy, lamp.size = color, power, reach
    o = bpy.data.objects.new("Lamp", lamp)
    scene.collection.objects.link(o)
    o.location = Vector(at) + Vector((middle, -0.8, 0))
    o.rotation_euler = (Vector((middle, -0.8, 0)) - o.location).to_track_quat("-Z", "Y").to_euler()

lens = bpy.data.cameras.new("Lens")
lens.type, lens.ortho_scale = "PERSP", 1
lens.lens = 70
camera = bpy.data.objects.new("Camera", lens)
scene.collection.objects.link(camera)
span = max(right - left, total) + 0.7
far = span / (36 / 70)
camera.location = (middle, -0.92 - far * 0.10, far)
camera.rotation_euler = (math.atan(0.10), 0, 0)
scene.camera = camera
scene.render.engine = "CYCLES"
preferences = bpy.context.preferences.addons["cycles"].preferences
preferences.compute_device_type = "CUDA"
preferences.get_devices()
for device in preferences.devices:
    device.use = True
scene.cycles.device = "GPU"
scene.cycles.samples = 160
scene.cycles.use_denoising = True
scene.render.film_transparent = True
scene.render.resolution_x = width
scene.render.resolution_y = int(width * 0.52)
scene.view_settings.view_transform = "Filmic"
scene.view_settings.look = "High Contrast"
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
