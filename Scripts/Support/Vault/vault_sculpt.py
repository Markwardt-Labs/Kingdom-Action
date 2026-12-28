"""Sculpted stone: relief panels out of height pictures, and the colossal statues (outline and depth of a clay picture made
into a round body, joined with modelled arms by a voxel remesh). Runs inside Blender; finished figures are kept in the scratch folder.
"""
import hashlib

import bpy
from PIL import Image

from vault_kit import *

HEIGHTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Heights")


def picture(name, step=1):
    a = np.asarray(Image.open(os.path.join(HEIGHTS, name + ".png")), np.float32)
    a = a / (65535.0 if a.max() > 255 else 255.0)
    if step > 1:
        h, w = a.shape[0] // step * step, a.shape[1] // step * step
        a = a[:h, :w].reshape(h // step, step, w // step, step).mean((1, 3))
    return a


def blur(a, k=1):
    for _ in range(k):
        p = np.pad(a, 1, mode="edge")
        a = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 4 * p[1:-1, 1:-1]) / 8
    return a


def relief(name, w, h, deep, step=4, material=None, edge=0.04, crop=(0, 1, 0, 1)):
    """Panel in the local XY plane, centered, looking along +Z; its ground lies at z 0. The rim runs down to the ground."""
    a = picture(name, step)
    rows, cols = a.shape
    a = a[int(crop[2] * rows):int(crop[3] * rows), int(crop[0] * cols):int(crop[1] * cols)]
    rows, cols = a.shape
    s, t = np.meshgrid(np.linspace(0, 1, cols), np.linspace(0, 1, rows))
    rim = np.clip(np.minimum(np.minimum(s, 1 - s) * w, np.minimum(t, 1 - t) * h) / max(edge * h, 1e-6), 0, 1)
    z = a * deep * (0.25 + 0.75 * rim)
    v = np.stack([(s - 0.5) * w, (0.5 - t) * h, z], -1).reshape(-1, 3)
    i = (np.arange(rows - 1)[:, None] * cols + np.arange(cols - 1)[None]).reshape(-1)
    f = np.concatenate([np.stack([i, i + cols, i + cols + 1], 1), np.stack([i, i + cols + 1, i + 1], 1)])
    uv = np.stack([crop[0] + s * (crop[1] - crop[0]), crop[2] + t * (crop[3] - crop[2])], -1).reshape(-1, 2)
    m = Mesh(v, f, uv=uv)
    # The picture is painted with its own light and shade: soften the normals so that both do not add up.
    n = m.n * [0.8, 0.8, 1]
    m.n = (n / np.linalg.norm(n, axis=1, keepdims=True)).astype(np.float32)
    return [(material or name, m)]


# ------------------------------------------------------------------------------------------------- figures

FIGURES = {
    # meters per picture point across and up, center column, shoulder that carries the arm (column, row), depth of the picture,
    # thickness behind the middle plane
    "Smith": dict(sx=0.047, sy=0.054, mid=254, shoulder=(136, 117), deep=15.0, back=5.5, side=-1),
    "Huntress": dict(sx=0.050, sy=0.054, mid=250, shoulder=(334, 200), deep=13.0, back=5.0, side=1),
    "Ferrywoman": dict(sx=0.046, sy=0.046, mid=255, shoulder=(345, 172), deep=12.0, back=5.0, side=1),
    "Scholar": dict(sx=0.042, sy=0.042, mid=255, shoulder=(160, 178), deep=11.0, back=5.0, side=-1),
    "Orvane": dict(sx=0.0158, sy=0.0158, mid=255, shoulder=(255, 710), deep=3.4, back=1.5, side=0),
}


def body(name):
    """The figure of the picture as a closed body in its own frame: X right in the picture, Y up, +Z to the viewer.
    The origin is at the middle column, at the height of the carrying shoulder, on the middle plane."""
    k = FIGURES[name]
    step = 2
    d, a = picture("Statue" + name, step), picture(f"Statue{name}_a", step)
    far, wide = picture(f"Statue{name}_d", step) * 256, picture(f"Statue{name}_w", step) * 256
    rows, cols = d.shape
    mask = (a > 0.5) & (wide > 3.5)          # without hair thin parts such as a bowstring
    c, r = np.meshgrid((np.arange(cols) + 0.5) * step, (np.arange(rows) + 0.5) * step)
    size = (k["sx"] + k["sy"]) / 2
    near = np.abs(c - k["shoulder"][0]) + np.abs(r - k["shoulder"][1] - 25) < 30 if k["side"] else np.abs(c - k["mid"]) + np.abs(r - 170) < 40
    zero = float(d[near & mask].mean())
    front = (d - zero) * k["deep"] + k["back"] * 0.28
    thick = np.minimum(2.3 * wide * size, front + k["back"])
    thick = np.maximum(blur(thick, 2), 0.5 * k["back"] * 0.3)
    round_ = np.minimum(wide, k["back"] * 0.55 / size)
    t = np.sqrt(np.clip(1 - (1 - np.clip(far / np.maximum(round_, 1), 0, 1)) ** 2, 0, 1))
    x, y = (c - k["mid"]) * k["sx"], (k["shoulder"][1] - r) * k["sy"]
    middle = front - thick / 2
    zf = middle + t * thick / 2
    # Long folds of the cloak on the back.
    q = np.stack([x / (k["back"] * 0.9), y / (k["back"] * 3.0), np.zeros_like(x)], -1).reshape(-1, 3)
    fold = np.sin(x / k["back"] * 9.0 + 3.0 * fbm(q, 2, 3).reshape(x.shape))
    zb = middle - t * thick / 2 * (1 + 0.10 * fold * np.clip(wide * size / k["back"], 0, 1))
    index = np.cumsum(mask.ravel()).reshape(mask.shape) - 1
    count = int(mask.sum())
    v = np.concatenate([np.stack([x[mask], y[mask], zf[mask]], 1), np.stack([x[mask], y[mask], zb[mask]], 1)])
    q = mask[:-1, :-1] & mask[1:, :-1] & mask[1:, 1:] & mask[:-1, 1:]
    p0, p1, p2, p3 = index[:-1, :-1][q], index[1:, :-1][q], index[1:, 1:][q], index[:-1, 1:][q]
    f = np.concatenate([np.stack([p0, p1, p2], 1), np.stack([p0, p2, p3], 1)])
    # The rim: every edge that belongs to one triangle only is joined with its twin on the back.
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    key = np.sort(e, 1)
    _, first, times = np.unique(key[:, 0] * count + key[:, 1], return_index=True, return_counts=True)
    rim = e[first[times == 1]]
    sides = np.concatenate([np.stack([rim[:, 1], rim[:, 0], rim[:, 0] + count], 1), np.stack([rim[:, 1], rim[:, 0] + count, rim[:, 1] + count], 1)])
    m = Mesh(v, np.concatenate([f, f[:, ::-1] + count, sides]))

    def detail(mesh):
        """Picture coordinates, and how much a point belongs to the front that the picture shows (color A)."""
        cc, rr = mesh.v[:, 0] / k["sx"] + k["mid"], k["shoulder"][1] - mesh.v[:, 1] / k["sy"]
        i, j = np.clip((rr / step).astype(int), 0, rows - 1), np.clip((cc / step).astype(int), 0, cols - 1)
        on = np.where(mask[i, j], zf[i, j], -1e9)
        close = np.clip(1.6 - np.abs(mesh.v[:, 2] - on) / (0.12 * k["back"]), 0, 1)
        mesh.uv = np.stack([cc / 512, rr / 768], 1).astype(np.float32)
        mesh.c[:, 3] = np.clip(mesh.n[:, 2] * 2.2 - 0.35, 0, 1) * close
        return mesh

    return m, detail


def limb(points, radii, n=14):
    """Closed round body along points: tubes with balls at the joints."""
    out = []
    for i, (p, r) in enumerate(zip(points, radii)):
        out.append(ball(p, (r, r, r)))
        if i:
            a, b = np.asarray(points[i - 1], float), np.asarray(p, float)
            out.append(tube([a, (a + b) / 2, b], [radii[i - 1], (radii[i - 1] + r) / 2, r], n))
    return out


def ball(p, r, n=16):
    y = np.linspace(1, -1, n // 2 + 1) * math.pi / 2
    prof = [(math.cos(t), math.sin(t)) for t in y]
    m = lathe([(max(q, 0.001), h) for q, h in prof], n)
    return m.scale(*r).move(*p)


def remesh(parts, voxel, faces, smooth=5):
    """One skin around all the parts, smoothed and thinned out."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mesh = merge(parts)
    data = bpy.data.meshes.new("Sculpt")
    data.from_pydata(mesh.v.tolist(), [], mesh.f.tolist())
    o = bpy.data.objects.new("Sculpt", data)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new("Skin", "REMESH")
    m.mode, m.voxel_size = "VOXEL", voxel
    m = o.modifiers.new("Soft", "SMOOTH")
    m.factor, m.iterations = 0.5, smooth
    m = o.modifiers.new("Triangles", "TRIANGULATE")
    done = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    count = len(done.polygons)
    if count > faces:
        m = o.modifiers.new("Fewer", "DECIMATE")
        m.ratio = faces / count
        m = o.modifiers.new("Triangles2", "TRIANGULATE")
        done = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    v = np.zeros(len(done.vertices) * 3, np.float32)
    done.vertices.foreach_get("co", v)
    f = np.zeros(len(done.polygons) * 3, np.int32)
    done.polygons.foreach_get("vertices", f)
    print(f"  sculpted: {count} triangles thinned to {len(done.polygons)}")
    return Mesh(v.reshape(-1, 3), f.reshape(-1, 3))


def kept(name, version, make):
    """Sculpting takes long: the result is kept in the scratch folder until the scripts or the pictures change."""
    with open(os.path.abspath(__file__), "rb") as file:
        text = file.read()
    key = hashlib.md5(text + repr(version).encode() + str([os.path.getsize(os.path.join(HEIGHTS, n)) for n in sorted(os.listdir(HEIGHTS))]).encode()).hexdigest()[:10]
    path = os.path.join(SCRATCH, "sculpt", f"{name}_{key}.npz")
    if os.path.exists(path):
        z = np.load(path)
        return Mesh(z["v"], z["f"], z["n"], z["uv"], z["c"])
    m = make()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for old in os.listdir(os.path.dirname(path)):
        if old.startswith(name + "_"):
            os.remove(os.path.join(os.path.dirname(path), old))
    np.savez_compressed(path, v=m.v, f=m.f, n=m.n, uv=m.uv, c=m.c)
    return m


def figure(name, extra=(), voxel=0.15, faces=46000, version=0):
    def make():
        m, detail = body(name)
        out = remesh([m, *extra], voxel, faces)
        return detail(out)
    return kept(name, (version, voxel, faces, [float(e.v.sum()) for e in extra]), make)


def kneeling(name, x, z, toward):
    """One of the four colossi beside the causeway, in world coordinates. toward: +1 when the bowl is on its -Z side.
    Returns [(material, mesh)]."""
    k = FIGURES[name]
    s = 1 if x > 0 else -1
    along = (k["shoulder"][0] - k["mid"]) * k["sx"]
    r = basis(-90 if s > 0 else 90)
    origin = np.array([s * 17.4, -21.35, 0.0])
    origin[2] = (z - toward * 1.6) - (r @ [along, 0, 0])[2]
    to_local = lambda p: tuple((np.asarray(p, float) - origin) @ r)
    at = lambda px, y, pz: to_local((s * px, y, z - toward * pz))
    arm = limb([at(17.3, -23.6, 1.6), at(17.0, -25.0, 3.4), at(16.6, -26.05, 5.0)], [2.1, 1.95, 1.7])
    arm += limb([at(16.6, -26.05, 5.0), at(14.2, -27.25, 4.6), at(12.7, -28.6, 4.2)], [1.6, 1.42, 1.0])
    # The hand lies under the bowl, the fingers come up around it.
    arm.append(ball(at(11.2, -29.75, 4.0), (1.5, 0.62, 1.5)))
    for a in (100, 140, 180, 220, 262, 20):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        f = lambda reach, y: at(11.0 + reach * c, y, 4.0 + reach * q)
        arm += limb([f(0.9, -29.8), f(1.75, -29.35), f(2.2, -28.7)], [0.42, 0.40, 0.30], 10)
    m = figure(name, arm, version=2).copy()
    return [("Statue" + name, m.rotate(r).move(*origin))]


def founder(yaw=0.0):
    """Orvane, about 11 m high, feet at y 0, looking along +Z."""
    m = figure("Orvane", voxel=0.05, faces=60000).copy()
    return [("StatueOrvane", m.rot(yaw))]
