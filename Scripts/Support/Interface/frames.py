"""Renders the iron and steel that panels, buttons and bars are framed in, as pictures that are stretched between their corners.

Run inside Blender 4.2: blender -b --factory-startup --python frames.py -- <folder>
"""
import math
import os
import sys

import bpy
from mathutils import Vector

folder = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
os.makedirs(folder, exist_ok=True)


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    n, l = world.node_tree.nodes, world.node_tree.links
    place, split, ramp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeValToRGB")
    colors = [(0.0, (0.25, 0.03, 0.01)), (0.42, (0.9, 0.22, 0.05)), (0.495, (1.5, 0.8, 0.35)), (0.505, (0.02, 0.02, 0.045)), (0.62, (0.2, 0.24, 0.4)), (0.75, (0.34, 0.4, 0.66)), (1.0, (1.5, 1.7, 2.2))]
    while len(ramp.color_ramp.elements) < len(colors):
        ramp.color_ramp.elements.new(0.5)
    for e, (at, c) in zip(ramp.color_ramp.elements, colors):
        e.position, e.color = at, (*c, 1)
    up = n.new("ShaderNodeMapRange")
    # What faces the viewer mirrors the sky a little above the horizon.
    up.inputs["From Min"].default_value, up.inputs["From Max"].default_value = -1.25, 0.75
    l.new(place.outputs["Generated"], split.inputs[0])
    l.new(split.outputs["Y"], up.inputs["Value"])
    l.new(up.outputs["Result"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], n["Background"].inputs["Color"])
    return scene


def metal(name, color, roughness, dents=0.0, metallic=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = roughness
    if dents:
        noise, bump = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump")
        noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 3.2, 5
        place = n.new("ShaderNodeNewGeometry")
        l.new(place.outputs["Position"], noise.inputs["Vector"])
        bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = dents, 0.15
        l.new(noise.outputs["Fac"], bump.inputs["Height"])
        l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def add(points, faces, material, smooth=False):
    mesh = bpy.data.meshes.new("Part")
    mesh.from_pydata(points, [], faces)
    mesh.materials.append(material)
    for p in mesh.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new("Part", mesh)
    bpy.context.scene.collection.objects.link(o)
    return o


def corners(w, h, cut):
    """A box whose corners are cut off, counterclockwise."""
    return [(w - cut, -h), (w, -h + cut), (w, h - cut), (w - cut, h), (-w + cut, h), (-w, h - cut), (-w, -h + cut), (-w + cut, -h)]


def ring(w, h, cut, profile, material):
    """A frame with a profile of (how far inward, how high)."""
    points, faces = [], []
    for inward, high in profile:
        points += [(x, y, high) for x, y in corners(w - inward, h - inward, max(cut - inward * 0.6, 0.001))]
    for i in range(len(profile) - 1):
        for k in range(8):
            a, b = i * 8 + k, i * 8 + (k + 1) % 8
            faces.append((a, b, b + 8, a + 8))
    return add(points, faces, material)


def plate(w, h, cut, z, material):
    points = [(x, y, z) for x, y in corners(w, h, cut)]
    return add(points, [tuple(range(8))], material)


def spike(x, y, r, tall, material, sides=4, turn=math.pi / 4):
    base = [(x + r * math.cos(turn + 2 * math.pi * k / sides), y + r * math.sin(turn + 2 * math.pi * k / sides), 0) for k in range(sides)]
    return add(base + [(x, y, tall)], [(k, (k + 1) % sides, sides) for k in range(sides)], material)


def stud(x, y, r, material):
    points, faces, rings, sides = [], [], 7, 24
    for i in range(rings):
        a = i / (rings - 1) * math.pi / 2
        points += [(x + r * math.cos(a) * math.cos(2 * math.pi * k / sides), y + r * math.cos(a) * math.sin(2 * math.pi * k / sides), r * 0.75 * math.sin(a)) for k in range(sides)]
    for i in range(rings - 1):
        for k in range(sides):
            faces.append((i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k))
    return add(points, faces, material, True)


def shoot(name, w, h, scale):
    """Takes the picture from straight above, w by h units at so many pixels each."""
    scene = bpy.context.scene
    for at, color, power in (((-w, h * 1.5 + 2, 5), (0.8, 0.88, 1), 260), ((w + 1, -h - 2, 4), (1, 0.45, 0.15), 150)):
        lamp = bpy.data.lights.new("Lamp", "AREA")
        lamp.color, lamp.energy, lamp.size = color, power, 2
        o = bpy.data.objects.new("Lamp", lamp)
        scene.collection.objects.link(o)
        o.location = at
        o.rotation_euler = (-o.location).to_track_quat("-Z", "Y").to_euler()
    lens = bpy.data.cameras.new("Lens")
    lens.type, lens.ortho_scale = "ORTHO", 2 * max(w, h)
    camera = bpy.data.objects.new("Camera", lens)
    camera.location = (0, 0, 10)
    scene.collection.objects.link(camera)
    scene.camera = camera
    scene.render.engine = "CYCLES"
    preferences = bpy.context.preferences.addons["cycles"].preferences
    preferences.compute_device_type = "CUDA"
    preferences.get_devices()
    for device in preferences.devices:
        device.use = True
    scene.cycles.device = "GPU"
    scene.cycles.samples = 128
    scene.cycles.use_denoising = True
    scene.render.film_transparent = True
    scene.render.resolution_x, scene.render.resolution_y = int(2 * w * scale), int(2 * h * scale)
    scene.view_settings.view_transform = "Filmic"
    scene.view_settings.look = "Medium High Contrast"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.filepath = f"{folder}/{name}.png"
    bpy.ops.render.render(write_still=True)


def materials():
    return metal("Iron", (0.022, 0.018, 0.024), 0.5, 0.5, 0.75), metal("Steel", (0.8, 0.82, 0.9), 0.24, 0.035), metal("Dark", (0.12, 0.115, 0.13), 0.34, 0.2), metal("Gold", (0.9, 0.5, 0.14), 0.25)


# A panel: a dark hammered plate in a steel frame with spikes at its corners.
fresh()
iron, steel, dark, gold = materials()
plate(1.9, 1.9, 0.34, 0, iron)
ring(1.96, 1.96, 0.36, [(0, 0), (0, 0.1), (0.045, 0.16), (0.12, 0.16), (0.16, 0.09), (0.2, 0.09), (0.22, 0.0)], steel)
ring(1.7, 1.7, 0.24, [(0, 0), (0.0, 0.03), (0.02, 0.045), (0.035, 0.03), (0.035, 0)], dark)
for x in (-1, 1):
    for y in (-1, 1):
        spike(x * 1.73, y * 1.73, 0.17, 0.3, steel)
shoot("Panel", 2, 2, 96)

# A plate to press.
for name, hot in (("Plate", False), ("PlateHot", True)):
    fresh()
    iron, steel, dark, gold = materials()
    plate(1.92, 0.56, 0.2, 0, metal("Face", (0.2, 0.03, 0.012), 0.35, 0.35, 0.8) if hot else dark)
    ring(1.96, 0.6, 0.22, [(0, 0), (0, 0.05), (0.03, 0.1), (0.07, 0.1), (0.1, 0.04), (0.11, 0)], gold if hot else steel)
    for x in (-1, 1):
        stud(x * 1.72, 0, 0.065, gold if hot else steel)
    shoot(name, 2, 0.64, 57.5)

# A field to write in, sunk into the iron.
fresh()
iron, steel, dark, gold = materials()
plate(1.92, 0.5, 0.08, -0.1, metal("Deep", (0.008, 0.006, 0.01), 0.7, 0.1, 0.2))
ring(1.96, 0.54, 0.1, [(0, 0), (0.02, 0.05), (0.05, 0.05), (0.09, -0.1)], steel)
shoot("Field", 2, 0.58, 96)

# The frame of the health bar: steel rails between spiked ends, open in the middle.
fresh()
iron, steel, dark, gold = materials()
ring(3.5, 0.34, 0.16, [(0, 0), (0, 0.06), (0.03, 0.12), (0.075, 0.12), (0.11, 0.05), (0.12, 0)], steel)
for x in (-1, 1):
    add([(x * 3.42, 0.3, 0.02), (x * 3.42, -0.3, 0.02), (x * 3.96, 0, 0.02), (x * 3.5, 0, 0.17)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)] if x > 0 else [(1, 0, 3), (2, 1, 3), (0, 2, 3)], steel)
    stud(x * 3.3, 0, 0.13, gold)
    stud(x * 2.96, 0.29, 0.05, steel)
    stud(x * 2.96, -0.29, 0.05, steel)
shoot("Bar", 4, 0.5, 96)

# A link of the chain the bar hangs on, seen flat and seen from its edge.
fresh()
iron, steel, dark, gold = materials()
bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.085, major_segments=40, minor_segments=16)
o = bpy.context.object
o.scale = (0.8, 1.35, 1)
o.data.materials.append(steel)
for p in o.data.polygons:
    p.use_smooth = True
shoot("Link", 0.4, 0.55, 96)

# The sword that points at what is chosen.
fresh()
iron, steel, dark, gold = materials()
blade = [(-0.3, 0.1), (0.95, 0.075), (1.3, 0.0)]
points, faces = [], []
for x, s in blade:
    points += [(x, -s, 0), (x, 0, 0.06), (x, s, 0)]
for i in range(2):
    a = i * 3
    faces += [(a, a + 3, a + 4, a + 1), (a + 1, a + 4, a + 5, a + 2)]
add(points, faces, steel)
bpy.ops.mesh.primitive_cylinder_add(radius=0.06, depth=0.62, location=(-0.34, 0, 0.03), rotation=(math.pi / 2, 0, 0))
bpy.context.object.data.materials.append(gold)
bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=0.5, location=(-0.6, 0, 0.03), rotation=(0, math.pi / 2, 0))
bpy.context.object.data.materials.append(metal("Leather", (0.2, 0.03, 0.02), 0.5, 0.3, 0.0))
stud(-0.92, 0, 0.1, gold)
shoot("Pointer", 1.4, 0.45, 48)
