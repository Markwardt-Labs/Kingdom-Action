"""Bakes ambient occlusion into the red channel of the vertex colors, with Cycles. Runs inside Blender."""
import time

import bpy
import numpy as np

from vault_core import Mesh, merge


FLOOR = 0.14            # nothing gets blacker than this: what the player sees has to stay readable


def _object(name, mesh):
    data = bpy.data.meshes.new(name)
    v = np.stack([mesh.v[:, 0], -mesh.v[:, 2], mesh.v[:, 1]], 1).astype(np.float32)
    data.vertices.add(len(v))
    data.vertices.foreach_set("co", v.ravel())
    f = mesh.f.astype(np.int32)
    data.loops.add(f.size)
    data.loops.foreach_set("vertex_index", f.ravel())
    data.polygons.add(len(f))
    data.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype=np.int32))
    data.polygons.foreach_set("use_smooth", np.ones(len(f), dtype=bool))
    data.update(calc_edges=True)
    n = np.stack([mesh.n[:, 0], -mesh.n[:, 2], mesh.n[:, 1]], 1)
    if bpy.app.version < (4, 1):
        data.use_auto_smooth = True
    data.normals_split_custom_set_from_vertices(n.tolist())
    color = data.color_attributes.new("AO", "FLOAT_COLOR", "POINT")
    data.color_attributes.active_color = color
    out = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(out)
    return out


def gpu():
    """Switches the graphics card on (CUDA: OPTIX compiles for minutes)."""
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "CUDA"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == "CUDA"
        return any(d.use for d in prefs.devices)
    except (KeyError, TypeError):
        return False


def setup(samples, distance):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU" if gpu() else "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.world = scene.world or bpy.data.worlds.new("World")
    scene.world.light_settings.distance = distance
    scene.render.bake.target = "VERTEX_COLORS"
    scene.render.bake.use_clear = False
    scene.render.bake.margin = 0


def bake_ao(target, others, samples=48, distance=7.0):
    """Occlusion per vertex of the target mesh, with the other meshes standing around it."""
    setup(samples, distance)
    t = _object("Target", target)
    for i, o in enumerate(others):
        _object(f"Other{i}", o)
    for o in bpy.data.objects:
        o.select_set(o is t)
    bpy.context.view_layer.objects.active = t
    bpy.ops.object.bake(type="AO")
    out = np.zeros(len(t.data.vertices) * 4, np.float32)
    t.data.color_attributes["AO"].data.foreach_get("color", out)
    return np.clip(out.reshape(-1, 4)[:, 0], 0, 1)


def probes(mesh, ao):
    """Corners that lie inside of another stone are black, and a stone with all its corners covered would be black as a whole.
    Such corners take the light of the middle of their largest face: returns the points and a small mesh to bake there."""
    dark = ao < 0.12
    t = mesh.v[mesh.f]
    area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)
    best, size = np.full(len(ao), -1), np.zeros(len(ao))
    order = np.argsort(area, kind="stable")          # later ones win: the largest face of every corner
    for k in range(3):
        c = mesh.f[order, k]
        larger = np.full(len(ao), -1)
        larger[c] = order
        better = (larger >= 0) & (np.where(larger >= 0, area[larger], 0) > size)
        best = np.where(better, larger, best)
        size = np.where(better, area[larger], size)
    use = np.flatnonzero(dark & (size > 0.03))
    if not len(use):
        return use, None
    faces, back = np.unique(best[use], return_inverse=True)
    mid = t[faces].mean(1, keepdims=True)
    small = mid + (t[faces] - mid) * 0.05
    n = np.cross(t[faces][:, 1] - t[faces][:, 0], t[faces][:, 2] - t[faces][:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    small = small + n[:, None] * 0.02                         # above whatever is inlaid in a floor
    m = Mesh(small.reshape(-1, 3), np.arange(len(faces) * 3).reshape(-1, 3), np.repeat(n, 3, 0))
    return (use, back.reshape(-1)), m


def bake(area, samples=48, distance=7.0, open_materials=("Water", "DeepWater", "Mist", "SkyGlow", "Leaves")):
    """Always is shaded by itself, Before and After each by themselves together with Always. Water, mist and foliage keep their own colors."""
    start = time.time()
    solid = lambda s: [m for state, name, m, _ in area.parts if state == s and not name.startswith(open_materials)]
    base = solid("Always")
    for state in ("Always", "Before", "After"):
        mine = solid(state)
        if not mine:
            continue
        target = merge(mine)
        others = [merge(base)] if state != "Always" else []
        ao = bake_ao(target, others, samples, distance)
        who, probe = probes(target, ao)
        if probe is not None:
            use, back = who
            ao[use] = np.maximum(ao[use], 0.85 * bake_ao(probe, [target, *others], samples, distance).reshape(-1, 3).mean(1)[back])
        at = 0
        for m in mine:
            m.c[:, 0] = FLOOR + (1 - FLOOR) * ao[at:at + len(m.v)]
            at += len(m.v)
    print(f"  occlusion baked in {time.time() - start:.0f} s")
