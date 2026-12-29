"""The common soldiers of the dark army: hunched brutes with long arms, tusks and burning eyes, and the iron, chains and rags they wear.

Supports build.py and is not run directly. Runs inside Blender. Many of them are on the screen at once, so everything here is made of few triangles.
"""
import math

import bmesh
import bpy
import numpy as np

import bake
import garments as g
import surface
from person import Person
from skin import rgb
from surface import Body, Noise, Piece, catmull, circle, lerp, smoothstep, sweep, unit

rust = "#66422d"
iron = "#5f5650"


def body(source, aim, name, shape, look, **more):
    """A body of the dark army. The details given are added to those that all of them share."""
    details = {
        "arms/measure-upperarm-length": 0.8, "arms/measure-lowerarm-length": 0.9, "arms/lowerarm-muscle": 1.0, "hands/hand-scale": 0.8, "hands/hand-fingers-diameter": 0.9,
        "legs/measure-upperleg-height": -1.2, "legs/measure-lowerleg-height": -1.0, "neck/measure-neck-circ": 0.9, "neck/neck-scale-vert": -0.6,
        "chin/chin-prognathism": 1.7, "chin/chin-prominent": 1.0, "chin/chin-width": 1.4, "chin/chin-jaw-drop": 1.0, "chin/chin-bones": 0.6, "head/head-square": 0.6, "forehead/forehead-trans": -0.6, "forehead/forehead-scale-vert": -0.6,
        "eyebrows/eyebrows-trans": -1.2, "eyebrows/eyebrows-angle": -1.4, "cheek/cheek-bones": 0.9, "cheek/cheek-inner": -0.5, "nose/nose-width2": 0.9, "nose/nose-width3": 0.8, "nose/nose-scale-vert": -0.5, "nose/nose-point": 0.4, "nose/nose-hump": 0.3, "nose/nose-flaring": 0.8,
        "mouth/mouth-scale-horiz": 0.9, "mouth/mouth-lowerlip-volume": 0.9, "mouth/mouth-angles": -0.6, "mouth/mouth-trans": 0.1, "ears/ear-shape-pointed": 1.0, "ears/ear-scale": 0.7, "ears/ear-scale-vert": 0.8, "ears/ear-wing": 0.6, "eyes/eye-scale": 0.1, "eyes/eye-trans": 0.1,
        **shape.pop("details", {})}
    shape = {**dict(gender="male", muscle=0.9, weight=0.45, height=0.45, proportions=0.35, age=0.15), **shape, "details": details}
    look = {**dict(skin="#707a5e", shade="#2c3126", blush_color="#7d4f3c", blush=0.1, nose=0.3, flush=0.14, cavity=0.95, shine=0.4, muscle=0.9, stubble=0.0, liner=0.9, liner_color="#14100c", lower_liner=0.8, socket=0.75, lips="#4c4238", lips_amount=0.55,
                       nails="#2b231c", nostrils=0.7, brow=dict(color="#23201a", width=0.16, amount=0.5, line=[(-0.7, 0.36), (-0.2, 0.6), (0.35, 0.78), (0.95, 0.62)]), roughness=0.5), **look}
    look["layers"] = [grime(more.get("seed", 1)), *look.get("layers", [])]
    return Person(name, source, aim, shape, look, **{**dict(eyes=dict(iris="#ff8a1c", dark="#a83206", sclera="#c9a262", pupil=0.2), head=1.16, hands=1.3, feet=1.25, lashes=""), **more})


def grime(seed):
    """A layer of paint: blotches, a paler belly, dark hands and feet, and old scars."""
    def paint(painter):
        p = painter.c.p
        noise = Noise(seed + 60)
        large, small = noise.rough(p, 1.1, 3), noise.rough(p + 9, 4.5, 3)
        painter.tint(smoothstep(0.0, 0.7, large) * 0.55, "#3f4433")
        painter.tint(smoothstep(0.15, 0.7, -large) * 0.25, "#958c70")
        painter.tint(smoothstep(0.35, 0.8, small) * 0.45, "#46382b")
        weight = lambda names: sum(painter.c.of(painter.c.source.weights[:, painter.c.source.bones.index(b)]) for b in names)
        ends = weight([f"{b}_{s}" for b in ("hand", "foot", "ball") for s in "lr"] + [f"{f}_0{i}_{s}" for f in ("thumb", "index", "middle", "ring", "pinky") for i in (1, 2, 3) for s in "lr"])
        painter.tint(ends * (0.35 + 0.25 * small), "#3e382c")
        # Scars: short pale lines with a dark edge.
        r = np.random.default_rng(seed)
        front = smoothstep(0.05, 0.5, painter.z)
        for _ in range(7):
            c = np.array([r.uniform(-1.3, 1.3), r.uniform(1.5, 5.3)])
            a = r.uniform(0, math.pi)
            d = np.array([math.cos(a), math.sin(a)])
            q = np.stack([painter.x, painter.y], 1) - c
            along, across = q @ d, np.abs(q @ np.array([-d[1], d[0]]) + 0.03 * noise(p, 5))
            line = smoothstep(0.45, 0.3, np.abs(along)) * front
            painter.tint(np.exp(-((across - 0.045) / 0.03) ** 2) * line * 0.5, "#42392c")
            painter.tint(np.exp(-(across / 0.026) ** 2) * line * 0.6, "#b09a80")
    return paint


def lean(p, piece, share):
    """Leaves out a part of the triangles of a piece where they are missed least."""
    o = bake.add_object("Lean", piece.v, piece.f)
    m = bmesh.new()
    m.from_mesh(o.data)
    bmesh.ops.remove_doubles(m, verts=m.verts, dist=1e-5)
    m.to_mesh(o.data)
    m.free()
    o.modifiers.new("Lean", "DECIMATE").ratio = share
    made = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    made.calc_loop_triangles()
    q = np.array([v.co for v in made.vertices])
    f = np.array([t.vertices for t in made.loop_triangles])
    v = np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1)
    weights = Body(piece.v, piece.f, piece.w).nearest(v)[2]
    bpy.data.objects.remove(o)
    piece.v, piece.f, piece.w, piece.uv, piece.fit = v, np.c_[f, -np.ones(len(f), int)], weights, None, np.zeros((len(v), 2))
    if piece.sharp is None:
        piece.sharp = math.radians(60)
    return piece


# The face.

def burning_eyes(p, bright="#ff8c1e", deep="#e03404", size=27):
    """The irises give light of their own around a small dark pupil."""
    for side, s in (("Left", "l"), ("Right", "r")):
        center, radius = p.eye_ball(s)
        a = np.radians(np.linspace(8, size, 4))
        ring = surface.lathe(np.stack([np.sin(a), np.cos(a)], 1), 14)
        v = ring.v[:, [0, 2, 1]] * (1, -1, 1)
        v = v * (1.004 + 0.025 * np.exp(-((1 - v[:, 2]) / 0.12) ** 2))[:, None]
        t = np.repeat(np.linspace(0, 1, 4), 14)[:, None]
        piece = Piece(v * radius + center, ring.f, np.tile(p.only(f"{side}Eye"), (len(v), 1)), surface="Glow", colors=rgb(bright) * (1 - t) + rgb(deep) * t)
        if (piece.normals() * (piece.v - center)).sum() < 0:
            piece.flip()
        p.pieces.append(piece)


def tusks(p, length=0.04, spread=0.35, x=0.21, thick=0.0075, sides=(1, 1), lean_out=0.5, color="#d8c696"):
    """A pair of tusks that grow out of the lower lip and open with the mouth. Sides says how long the left and the right one are."""
    base = p.source.vertices
    skin = p.body_vertices
    for sign, share in ((1, sides[0]), (-1, sides[1])):
        if not share:
            continue
        near = np.linalg.norm(base[skin] - (sign * x, 6.6, 1.5), axis=1)
        i = skin[int(np.argmin(near))]
        o = p.h.v[i]
        size = length * share
        root = o + (0, -0.006, -0.012)
        path = catmull([root, o + (sign * 0.002, 0.004, 0.0035), o + (sign * spread * size * 0.6, size * 0.6, lean_out * size * 0.75), o + (sign * spread * size * 0.75, size, lean_out * size * 0.55)], 7)
        wide = thick * np.array([1.0, 1.1, 1.05, 0.92, 0.72, 0.42, 0.06])
        tusk = surface.tube(path, wide, 7, (0, 0, 1))
        t = np.r_[np.repeat(np.linspace(0, 1, 7), 7), 0, 1][:, None]
        tusk.looks["colors"] = lerp(rgb("#7a5a34"), rgb(color), smoothstep(0.05, 0.55, t)) * (1 - 0.1 * t)
        tusk.surface, tusk.follows = "Face", i
        tusk.w = np.tile(p.only("Head"), (len(tusk.v), 1))
        p.pieces.append(tusk)


# Iron.

def links(path, size=0.03, wide=0.62, wire=0.0042, steps=8, sides=4, up=(0, 0, 1), turn=0.0, open_end=False, **looks):
    """The links of a chain along a line, each with its place along it (0 to 1)."""
    path = np.asarray(path, float)
    total = np.linalg.norm(np.diff(path, axis=0), axis=1).sum()
    pitch = size - 2.4 * wire
    count = max(int(round(total / pitch)), 1)
    line = catmull(path, count * 2 + 1)
    t, across, normal = surface.carried_frames(line, up)
    a = np.linspace(0, 2 * math.pi, steps, endpoint=False) + math.pi / steps
    along = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.8 * (size / 2 - wire)
    out = np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.7 * (size * wide / 2 - wire)
    made = []
    for k in range(count):
        i = 2 * k + 1
        angle = turn + (k % 2) * math.pi / 2
        side = across[i] * math.cos(angle) + normal[i] * math.sin(angle)
        ring = line[i] + t[i] * along[:, None] + side * out[:, None]
        if open_end and k == count - 1:
            # The last link has been bent open.
            piece = sweep(np.roll(ring, 2, 0)[: steps - 1] + side * 0.003, circle(sides, wire), np.cross(t[i], side), **looks)
        else:
            piece = sweep(ring, circle(sides, wire), np.cross(t[i], side), closed=True, **looks)
        made.append((piece, (k + 0.5) / count))
    return made


def chain(p, path, w=None, bone=None, name=None, joints=3, surface_name=None, **more):
    """A chain along a line. With a name it hangs from a bone and swings on bones of its own."""
    look = {**dict(material="rust", color=rust, wear=0.7), **more}
    pieces = links(path, **look)
    if name:
        line = catmull(path, 40)
        last, names = bone, []
        for j in range(joints):
            b = f"Cloth_{name}_0_{j}"
            p.sk.add(b, last, line[int(j / joints * 39)])
            names.append(b)
            last = b
        weights = [p.only(names[min(int(t * joints), joints - 1)]) for _, t in pieces]
    elif w is not None or bone:
        weights = [p.only(bone) if w is None else w] * len(pieces)
    else:
        weights = [p.body.nearest(piece.v.mean(0)[None])[2][0] for piece, _ in pieces]
    for (piece, _), share in zip(pieces, weights):
        piece.w = np.tile(p.pad(share[None]), (len(piece.v), 1))
    whole = surface.join([piece for piece, _ in pieces])
    if surface_name:
        whole.surface = surface_name
    return p.add(whole)


def ring_around(center, radius, count=28, tilt=0.0, squash=1.0, rise=0.0):
    """A closed level circle: points and the ways outward. Tilt lowers its front by degrees."""
    a = np.linspace(0, 2 * math.pi, count, endpoint=False)
    d = np.stack([np.sin(a), 0 * a, np.cos(a)], 1)
    q = d * (radius, 0, radius * squash)
    q[:, 1] = -np.cos(a) * radius * squash * math.tan(math.radians(tilt)) + rise * np.cos(a) ** 2
    return q + np.asarray(center, float), d


def collar(p, radius=0.082, height=0.045, thick=0.012, at="neck-0.012", ahead=0.012, tilt=24, color=rust, hanging=0.2, joints=3, spikes=0, seed=0):
    """An iron collar with its rivets, and a broken length of chain that swings from it."""
    neck = p.joint["Neck"]
    center = np.array([0, p.y(at), neck[2] + ahead])
    path, out = ring_around(center, radius, 26, tilt, 1.12)
    tip = unit(out + np.array([0, 0.18, 0]))
    w = p.only("UpperChest") * 0.62 + p.only("Neck") * 0.38
    shape = surface.strap_profile(height, thick, 0.35)
    weights = np.tile(w, (len(path), 1))
    p.add(sweep(path, shape, tip, closed=True, weights=weights, material="rust", color=color, wear=0.7, sharp=math.radians(35)))
    for shift in (-0.5, 0.5):
        rim = path + np.cross(unit(np.roll(path, -1, 0) - np.roll(path, 1, 0)), tip) * height * 0.44 * shift * 2
        p.add(sweep(rim, surface.strap_profile(0.008, thick * 1.5, 0.3), tip, closed=True, weights=weights, material="iron", color=iron, wear=0.8))
    if spikes:
        g.studs(p, path + tip * thick, tip, weights, 0.011, 2 * math.pi * radius / spikes, closed=True, start=0.5, pointed=True, sides=6, height=0.034, material="iron", color=iron, wear=0.8)
    else:
        g.studs(p, path + tip * thick, tip, weights, 0.0055, 0.06, closed=True, start=0.5, sides=6, material="iron", color=iron, wear=0.8)
    front = path[0] + tip[0] * thick
    eye = catmull([front + (-0.013, 0.004, -0.004), front + (-0.011, -0.004, 0.017), front + (0.011, -0.004, 0.017), front + (0.013, 0.004, -0.004)], 7)
    p.add(surface.tube(eye, 0.0052, 5, (0, 1, 0), weights=np.tile(w, (7, 1)), material="iron", color=iron, wear=0.8))
    if hanging:
        r = np.random.default_rng(seed)
        start = front + (0, -0.008, 0.012)
        points = [start]
        for k in range(1, 6):
            low = start + (r.uniform(-0.004, 0.004), -hanging * k / 5, 0)
            skin = p.body.outer((low[0], low[1], neck[2]), (0, 0, 1), 0.5)
            points.append(np.array([low[0], low[1], max(neck[2] + (skin or 0) + 0.014, start[2] - 0.05 * k / 5)]))
        chain(p, points, bone="UpperChest", name="Collar", joints=joints, size=0.036, wire=0.0052, open_end=True, color=color)
    return path, tip


def shackle(p, side, bone="LowerArm", t=0.86, width=0.045, thick=0.009, lift=0.006, color=rust, hanging=0.0, name=None, joints=2):
    """An iron ring around a wrist or an ankle, perhaps with some links left on it."""
    ring = g.cuff_ring(p, side, bone, t, width=width, thick=thick, lift=lift, columns=16, material="rust", color=color, wear=0.75, sharp=math.radians(35))
    middle = ring.v.reshape(-1, 6, 3) if len(ring.v) % 6 == 0 else None
    if middle is not None:
        o = middle[:, 3:5].mean(1)
        out = unit(o - o.mean(0))
        k = int(np.argmax(out @ np.array([1.0 if side == "Left" else -1.0, 0, 0.3])))
        w = ring.w[0:1]
        g.studs(p, o, out, np.tile(w, (len(o), 1)), 0.005, 0.055, closed=True, sides=5, material="iron", color=iron)
        if hanging:
            start = o[k] + out[k] * 0.008
            chain(p, [start, start + (0, -hanging * 0.5, 0), start + (0, -hanging, 0)], bone=side + bone, name=name or f"Shackle{side}", joints=joints, size=0.03, wire=0.0044, open_end=True, color=color)
    return ring


def spike(length=0.05, radius=0.014, sides=6, **looks):
    """A forged spike that points along Z."""
    piece = g.stand(surface.lathe([(radius * 1.25, 0), (radius, length * 0.1), (radius * 0.62, length * 0.5), (0.0004, length)], sides, **{**dict(material="iron", color=iron, wear=0.9), **looks}))
    piece.sharp = math.radians(25)
    return piece


def edged(piece):
    """From drawn in X and Y to an edge that looks where the knuckles do."""
    return piece.moved(np.array([[0, 0, -1.0], [0, 1.0, 0], [1.0, 0, 0]]))


def cargo_hook(reach=0.46, belly=0.13, thick=0.02, shank=0.16, color=rust, barb=True):
    """A cargo hook on a short wooden handle: the pieces, along Y, its point looks along Z and back."""
    low, high = -0.085, 0.085
    pieces = g.handle(low, high, 0.0185, "#5d3b20", material="leather", turns=7)
    pieces.append(surface.lathe([(0.0, low - 0.022), (0.02, low - 0.018), (0.024, low - 0.006), (0.02, low + 0.006), (0.0, low + 0.006)], 8, material="iron", color=iron))
    pieces.append(surface.lathe([(0.0, high - 0.012), (0.024, high - 0.012), (0.027, high), (0.021, high + 0.016), (0.017, high + 0.035), (0.0, high + 0.036)], 8, material="iron", color=iron))
    top = reach
    line = [(high, 0), (high + shank * 0.6, -0.006), (high + shank, -0.02), (top - belly * 0.42, -0.022), (top, belly * 0.42), (top - belly * 0.25, belly * 1.35), (top - belly * 1.0, belly * 1.72), (top - belly * 1.75, belly * 1.55)]
    path = catmull([(0, y, z) for y, z in line], 22)
    size = thick * np.interp(np.linspace(0, 1, 22), [0, 0.3, 0.6, 0.85, 1.0], [0.62, 0.78, 1.15, 0.72, 0.05])
    pieces.append(sweep(path, circle(7, 1.0, 0.72), (1, 0, 0), scale=size, material="rust", color=color, wear=0.85, sharp=math.radians(50)))
    if barb:
        q, d = path[-4], unit(path[-1] - path[-4])
        side = np.array([0, -d[2], d[1]])
        side = side if side[2] < 0 else -side
        pieces.append(surface.tube(np.array([q, q + side * 0.022 - d * 0.012, q + side * 0.036 - d * 0.03]), np.array([0.008, 0.005, 0.0006]), 5, (1, 0, 0), material="rust", color=color, wear=0.9))
    return pieces


# Rags.

def tail(p, name, start, down, width, bone, out=(0, 0, 1), joints=2, seed=0, color="#7a2a1c", bow=0.012, torn=0.5, **more):
    """A torn strip of cloth that hangs and swings."""
    start, down, out = np.asarray(start, float), np.asarray(down, float), unit(out)
    return g.flap(p, [start, start + down * 0.45 + out * bow, start + down], width, bone=bone, name=name, chain_joints=joints, columns=4, torn=torn, up=out, seed=seed, tail=0.6, material="linen", color=color, **more)


def head_ring(p, front, back, lift=0.004, count=40, side=None):
    """A closed line around the head: heights in front, at the sides and behind, over the middle of the eyes."""
    eye = p.h.joint("joint-l-eye")[1]
    head = p.limb_body("", "head")
    side = lerp(front, back, 0.5) if side is None else side
    middle = np.array([0, eye, p.joint["Head"][2] + 0.012])
    a = np.linspace(0, 2 * math.pi, count, endpoint=False)
    y = eye + np.interp(np.abs(np.degrees((a + math.pi) % (2 * math.pi) - math.pi)), [0, 90, 180], [front, side, back])
    d = np.stack([np.sin(a), a * 0, np.cos(a)], 1)
    r = np.array([head.outer((0, y[i], middle[2]), d[i], 0.4) or 0.09 for i in range(count)])
    flat = d * r[:, None]
    for _ in range(10):
        across = (np.roll(flat, 1, 0) + np.roll(flat, -1, 0)) / 2
        grow = np.linalg.norm(across, axis=1) > np.linalg.norm(flat, axis=1)
        flat[grow] = across[grow]
    path = flat + d * lift + np.stack([a * 0, y, a * 0 + middle[2]], 1)
    return path, d


def wrapped(p, side, bone, start, end, color="#8a7050", turns=5, width=0.03, seed=0, thick=0.004, lift=0.003):
    """Strips of cloth wound around a limb."""
    kind = "arm" if "Arm" in bone else "leg"
    limb = p.limb_body(side, kind)
    r = np.random.default_rng(seed)
    for k in range(turns):
        t = lerp(start, end, (k + 0.5) / turns) + r.uniform(-0.01, 0.01)
        g.cuff_ring(p, side, bone, t, width=width * r.uniform(0.9, 1.25), thick=thick * (1 + 0.4 * (k % 2)), lift=lift, columns=16, body=limb, tilt=r.uniform(-0.012, 0.012), material="linen", color="#" + "".join(f"{int(c * 255 * r.uniform(0.85, 1.05)):02x}" for c in np.minimum(rgb(color), 0.94)))


def skull(size=0.05, **looks):
    """A small trophy skull that looks along Z, as one piece."""
    look = {**dict(material="bone", color="#c9b88c", dirt=1.0), **looks}
    dome = surface.ball(size, 6, 10, **look).moved(scale=(0.82, 0.86, 1.0))
    face = surface.box((size * 1.0, size * 0.95, size * 0.9), 0.35, **look).moved(offset=(0, -size * 0.62, size * 0.42))
    pieces = [dome, face]
    for s in (-1, 1):
        pieces.append(surface.ball(size * 0.27, 4, 7, **{**look, "color": "#1c130c"}).moved(offset=(s * size * 0.36, -size * 0.2, size * 0.78)))
    return pieces


def planed(piece):
    """Lays the picture of a flat thing along its Y axis, each of its sides on a place of its own."""
    f = piece.f
    corner = piece.v[np.where(f >= 0, f, f[:, :1])]
    n = np.cross(corner[:, 1] - corner[:, 0], corner[:, 2] - corner[:, 0])
    main = np.abs(n).argmax(1)
    way = np.sign(n[np.arange(len(f)), main])
    across = np.where(main[:, None] == 0, corner[..., 2], corner[..., 0])
    along = np.where(main[:, None] == 1, corner[..., 2], corner[..., 1])
    piece.uv = np.stack([across * np.where(way, way, 1)[:, None] + (main * 2 + (way > 0))[:, None] * 3.0, along], -1)
    return piece


def door(wide=0.74, high=1.2, planks=5, thick=0.034, seed=0, wood="#6a4a2c", paint=None):
    """An iron-bound cellar door as pieces that stand in X and Y and look along Z, its middle at the origin."""
    r = np.random.default_rng(seed)
    pieces = []
    edges = np.linspace(-wide / 2, wide / 2, planks + 1)
    for k in range(planks):
        a, c = edges[k] + 0.002, edges[k + 1] - 0.002
        top, low = high / 2 - r.uniform(0, 0.05), -high / 2 + r.uniform(0, 0.03)
        # The upper corner is broken off, and every plank ends a little differently.
        if k == planks - 1:
            top -= 0.15
        n = 5
        teeth = lambda y, way: [(x, y + way * r.uniform(-0.022, 0.012)) for x in np.linspace(a, c, n)]
        outline = teeth(low, -1) + teeth(top, 1)[::-1]
        shade = "#" + "".join(f"{int(255 * x):02x}" for x in np.clip(rgb(wood) * r.uniform(0.78, 1.12), 0, 1))
        plank = surface.extrude(outline, thick * r.uniform(0.85, 1.05), 0.004, material="wood", color=shade, wear=0.7, dirt=1.0)
        plank.v[:, 2] += r.uniform(-0.002, 0.002)
        pieces.append(planed(plank))
    bar = lambda y, size, tall=0.052: surface.box((size, tall, 0.012), 0.35, material="rust", color=rust, wear=0.75).moved(offset=((wide - size) * 0.0, y, thick / 2 + 0.006))
    for y, size in ((high * 0.335, wide * 0.985), (-high * 0.33, wide * 1.02)):
        pieces.append(bar(y, size))
        for x in np.linspace(-size / 2 + 0.035, size / 2 - 0.035, 6):
            pieces.append(g.stud(0.0105, sides=6, material="iron", color=iron, wear=0.9).moved(offset=(x, y, thick / 2 + 0.011)))
    for y in (high * 0.335, -high * 0.33):
        pieces.append(planed(surface.box((0.05, wide * 0.96, 0.02), 0.2, material="wood", color=wood, dirt=1.0)).moved(np.array([[0, 1.0, 0], [-1.0, 0, 0], [0, 0, 1.0]]), (0, y, -thick / 2 - 0.008)))
    return pieces
