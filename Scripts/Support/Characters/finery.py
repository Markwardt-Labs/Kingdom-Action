"""Finery: cloth with two different sides, stones with flat faces, ornaments drawn on leather, things that hang from chains.

Supports build.py and is not run directly.
"""
import math

import numpy as np

import garments as g
import rig
import surface
from surface import Piece, catmull, lerp, smoothstep, sweep, unit


def facets(piece):
    """The same shape with a corner of its own for every face, so that each face is flat and catches the light by itself."""
    corners = piece.f.reshape(-1)
    keep = corners >= 0
    index = -np.ones(len(corners), int)
    index[keep] = np.arange(keep.sum())
    new = Piece(piece.v[corners[keep]], index.reshape(-1, 4), None if piece.w is None else piece.w[corners[keep]], piece.uv, piece.fit[corners[keep]], piece.material, piece.surface, **piece.looks)
    colors = piece.looks.get("colors")
    if colors is not None and np.ndim(colors) == 2:
        new.looks["colors"] = np.asarray(colors)[corners[keep]]
    return new


def crystal(length, radius, sides=6, low=0.28, high=0.42, bottom="#e9b8ff", top="#7a35d8", waist=0.8, turn=0.0, **looks):
    """A standing crystal that glows: brighter at its foot. Low and high say where its two shoulders are."""
    from skin import rgb
    profile = [(0.0, 0.0), (radius * waist, length * low * 0.35), (radius, length * low), (radius * 0.94, length * (1 - high)), (0.0, length)]
    piece = surface.lathe(profile, sides, start=turn, surface="Glow", **looks)
    t = np.clip(piece.v[:, 1:2] / length, 0, 1)
    piece.looks["colors"] = lerp(rgb(bottom), rgb(top), smoothstep(0.05, 0.85, t))
    new = facets(piece)
    # Every face has a shade of its own.
    shade = np.random.default_rng(int(length * 1e4)).uniform(0.72, 1.18, len(new.f))
    new.looks["colors"] = np.clip(new.looks["colors"] * np.repeat(shade, (new.f >= 0).sum(1))[:, None], 0, 1)
    return new


def stone(radius, height, sides=10, stretch=1.0, color="#b050ff", light="#f0c8ff", **looks):
    """A cut stone that glows a little."""
    from skin import rgb
    piece = g.gem(radius, height, sides, stretch, surface="Glow", **looks)
    piece.sharp = None
    r = np.linalg.norm(piece.v[:, :2] / (radius, radius * stretch), axis=1)
    piece.looks["colors"] = lerp(rgb(light), rgb(color), smoothstep(0.0, 0.9, r)[:, None])
    return facets(piece)


def sheet(p, grid, weights, toward, thick=0.004, front=None, back=None, rim=None, rim_size=0.005, rim_select=None, closed=False, fit=None, surface_name="Outfit"):
    """Stiff cloth over a grid of places (rows, columns) whose two sides differ. Front is the side that looks toward a direction, or away from a point given as ("from", point). Rim is a cord around its edges."""
    grid = np.asarray(grid, float)
    rows, columns = grid.shape[:2]
    v = grid.reshape(-1, 3)
    f = surface.grid_faces(rows, columns, closed)
    across = np.linalg.norm(np.diff(grid, axis=1), axis=2).sum(1).mean()
    down = np.linalg.norm(np.diff(grid, axis=0), axis=2).sum(0).mean()
    uv = surface.grid_uv(rows, columns, closed) * (across, down)
    if fit is None:
        fit = np.stack([np.tile(np.linspace(0, 1, columns), rows), np.repeat(np.linspace(0, 1, rows), columns)], 1)
    one = Piece(v, f, weights, uv, fit, surface=surface_name, **(front or {}))
    n = one.normals()
    if isinstance(toward, tuple) and toward[0] == "from":
        wrong = (n * (v - np.asarray(toward[1], float))).sum() < 0
    else:
        wrong = (n @ np.asarray(toward, float)).sum() < 0
    if wrong:
        one.flip()
        n = -n
    other = Piece(v - n * thick, f, weights, uv, fit, surface=surface_name, **(back or front or {}))
    if (other.normals() * n).sum() > 0:
        other.flip()
    p.add(one)
    p.add(other)
    w = np.asarray(weights).reshape(rows, columns, -1)
    normal = n.reshape(rows, columns, 3)
    if closed:
        lines = [(grid[k], normal[k], w[k], True) for k in (0, -1)]
    else:
        way = [(0, c) for c in range(columns)] + [(r, columns - 1) for r in range(1, rows)] + [(rows - 1, c) for c in range(columns - 2, -1, -1)] + [(r, 0) for r in range(rows - 2, 0, -1)]
        i, j = np.array(way).T
        lines = [(grid[i, j], normal[i, j], w[i, j], True)]
    for line, normals, weight, loop in lines:
        middle = line - normals * thick / 2
        if rim:
            if rim_select is not None:
                keep = rim_select(np.linspace(0, 1, len(line), endpoint=False))
                k = int(np.argmin(keep)) if not keep.all() else 0
                order = np.roll(np.arange(len(line)), -k)
                order = order[keep[order]]
                middle, normals, weight, loop = middle[order], normals[order], weight[order], bool(keep.all())
            p.add(sweep(middle, surface.circle(6, rim_size), normals, closed=loop, weights=weight, surface=surface_name, **rim))
        else:
            count = len(line)
            a = np.arange(count)
            b = (a + 1) % count
            edge = Piece(np.concatenate([line, line - normals * thick]), np.stack([a, b, b + count, a + count], 1), np.concatenate([weight, weight]), surface=surface_name, **(front or {}))
            out = line - grid.reshape(-1, 3).mean(0)
            if (edge.normals()[:count] * out).sum() < 0:
                edge.flip()
            p.add(edge)
    return one, other


def piping(p, piece, width=0.012, thick=0.013, lift=-0.0035, every=0.007, rounds=8, select=None, **looks):
    """A cord along the edges of a cut piece like Person.trim, but evened out more and sunk to the skin, so that no gap shows below it."""
    out = []
    for loop in piece.loops:
        if select is not None and not select(loop):
            continue
        closed = loop["closed"]
        q, n, w = loop["p"], loop["n"], loop["w"]
        if closed:
            q, n, w = (np.concatenate([x, x[:1]]) for x in (q, n, w))
        along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        count = max(int(along[-1] / every), 6)
        want = np.linspace(0, along[-1], count + 1)[:-1] if closed else np.linspace(0, along[-1], count)
        path, normal, weight = (np.stack([np.interp(want, along, x[:, k]) for k in range(x.shape[1])], 1) for x in (q, n, w))
        for _ in range(rounds):
            for x in (path, normal):
                if closed:
                    x[:] = (np.roll(x, 1, 0) + np.roll(x, -1, 0) + 2 * x) / 4
                else:
                    x[1:-1] = (x[:-2] + x[2:] + 2 * x[1:-1]) / 4
        normal = unit(normal)
        out.append(p.add(sweep(path + normal * lift, surface.circle(8, 0.5, 1.0) * (width, thick) + (0, thick * 0.25), normal, closed=closed, weights=weight, **looks)))
    return out


def on_skin(p, points, lift=0.0, body=None):
    """Places put onto the skin, with the normals and the weights there."""
    spots, normals, weights = (body or p.body).nearest(np.asarray(points, float))
    return spots + normals * lift, normals, weights


def ahead(p, x, y, lift=0.0, behind=False, body=None):
    """The place on the front (or the back) of the body at a distance from the middle and a height."""
    d = np.array([0, 0, -1.0 if behind else 1.0])
    o = np.array([x, p.y(y), 0.0])
    r = (body or p.body).outer(o, d, 0.45)
    return o + d * ((r if r is not None else 0.1) + lift)


def filigree(name, base, metal="#d9a13a", width=1024, height=512, size=0.3, rows=1, step=0.28, line=0.02, border=0.0, seed=0, second=None):
    """A picture of scrolls that turn into each other along a band."""
    from decals import Decal
    d = Decal(name, base, width, height)
    k = height / width
    count = max(int(round(1 / (step * k * 2))), 1)
    for row in range(rows):
        middle = (row + 0.5) / rows
        for i in range(count):
            x = (i + 0.5) / count
            up = 1 if (i + row) % 2 else -1
            for way in (1, -1):
                d.scroll((x + 0.02 * way * k, middle + 0.30 / rows * up), size / rows, metal, turn=way * up, angle=math.radians(90 * up + 25 * way), width=line)
            if second:
                d.disc((x, middle - 0.2 / rows * up), line * 1.8, second)
        # The stem they grow from.
        x = np.linspace(0, 1, count * 16 + 1)
        d.line(np.stack([x, middle + 0.27 / rows * np.cos(x * count * math.pi) * (1 if row % 2 else -1)], 1).tolist(), metal, line * 1.15, metal=True)
    if border:
        d.border(metal, border, sides="tb")
    return d


def drop(p, side, stone_color="#a040f0", light="#eec0ff", gold="#d9a13a", size=1.0, glow=False):
    """An earring: a ring, and below it a long stone in a golden frame."""
    from fitting import ear
    w = p.only("Head")
    c = ear(p, side) + np.array([0.004 * side, -0.002, 0.0])
    a = np.linspace(0, 2 * math.pi, 16, endpoint=False)
    ring = c + np.stack([a * 0, -0.007 + np.cos(a) * 0.008, np.sin(a) * 0.008], 1)
    p.add(sweep(ring, surface.circle(6, 0.0018), (1, 0, 0), closed=True, weights=np.tile(w, (16, 1)), material="gold", color=gold))
    middle = c + np.array([0.002 * side, -0.036 * size - 0.008, 0])
    out = unit(np.array([0.55 * side, 0, 0.85]))
    a = np.linspace(0, 2 * math.pi, 24, endpoint=False)
    across = np.cross((0, 1, 0), out)
    oval = middle + (np.sin(a) * 0.0115 * size)[:, None] * across + (np.cos(a) * 0.021 * size)[:, None] * np.array([0, 1.0, 0])
    p.add(sweep(oval, surface.circle(6, 0.0026), out, closed=True, weights=np.tile(w, (24, 1)), material="gold", color=gold))
    for way in (1, -1):
        look = dict(surface="Glow") if glow else dict(material="gloss", color=stone_color)
        one = stone(0.0105 * size, 0.006, 8, 1.85, stone_color, light) if glow else facets(g.gem(0.0105 * size, 0.006, 8, 1.85, **look))
        p.place(one, middle, out=out * way, snap=False, w=w)
    p.place(g.stud(0.003, material="gold", color=gold), middle - (0, 0.024 * size, 0), out=(0, -1, 0.01), up=(0, 0, 1), snap=False, w=w)


def chain(p, points, weights, link=0.011, wire=0.0016, **looks):
    """A chain of round links along a line."""
    line = np.asarray(points, float)
    along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    count = max(int(along[-1] / (link * 1.35)), 2)
    made = []
    look = {**dict(material="gold", color="#d9a13a"), **looks}
    for i in range(count + 1):
        s = i / count * along[-1]
        pick = lambda v: np.array([np.interp(s, along, v[:, k]) for k in range(v.shape[1])])
        c, t = pick(line), unit(pick(np.gradient(line, axis=0)))
        side = unit(np.cross(t, (0.3, 0.1, 1.0) if i % 2 else (0.1, 1.0, 0.3)))
        a = np.linspace(0, 2 * math.pi, 8, endpoint=False)
        ring = c + (np.cos(a) * link)[:, None] * t + (np.sin(a) * link * 0.62)[:, None] * side
        made.append(sweep(ring, surface.circle(4, wire), np.cross(t, side), closed=True, weights=np.tile(pick(np.asarray(weights)), (8, 1)), **look))
    return p.add(surface.join(made))


def dome(piece, tip, reach=0.056, edge=0.016):
    """Rounds the front of the cups of a top on both sides of the body: around each tip the cloth is brought onto the ball that fits best around it, leaving the cut edges where they are. Evening it out instead would iron the front flat."""
    tip = np.asarray(tip, float) * np.sign(tip)
    mirror = np.where(piece.v * (1, 0, 0) < 0, -1.0, 1.0)
    v = piece.v * mirror
    far = np.linalg.norm(v - tip, axis=1)
    around = v[(far > reach * 0.7) & (far < reach * 1.25) & (v[:, 2] > tip[2] - reach * 1.2)]
    solved = np.linalg.lstsq(np.c_[2 * around, np.ones(len(around))], (around ** 2).sum(1), rcond=None)[0]
    middle = solved[:3]
    size = math.sqrt(solved[3] + middle @ middle)
    near = smoothstep(reach, reach * 0.45, far)
    rim = np.concatenate([loop["p"] for loop in piece.loops])
    for i in np.nonzero(near > 0)[0]:
        near[i] *= smoothstep(0.002, edge, np.linalg.norm(rim - piece.v[i], axis=1).min())
    way = v - middle
    length = np.linalg.norm(way, axis=1)
    piece.v = (v + way / length[:, None] * ((size - length) * near)[:, None]) * mirror
    piece.smooth(6, 0.5, near)
    return piece


def sink(p, piece, field, depth=0.005, inside=0.003, reach=0.05):
    """Lays the skin of the game below a garment wherever it would come through. Field is what the garment was cut with."""
    count = len(p.body_vertices)
    cloth = surface.Body(piece.v, piece.f, np.ones((len(piece.v), 1)))
    for i in np.nonzero(field[:count] < -inside)[0]:
        k = p.body_vertices[i]
        out = p.soft[i]
        # Seen from outside the garment has to come first.
        hit = cloth.outer(p.v[i] - out * reach, out, reach * 2)
        if hit is None:
            continue
        far = (p.h.v[k] - p.v[i]) @ out + reach
        if far > hit - depth:
            p.h.v[k] -= out * (far - hit + depth)


def wound(p, side, bone, start, end, turns, width=0.012, thick=0.004, lift=0.01, phase=0.0, step=0.02, body=None, **looks):
    """A strap wound around a limb. The turns are counted toward the outer side; negative ones run the other way. Phase is where it begins, in degrees from the front."""
    sign = 1 if side == "Left" else -1
    kind = "arm" if "Arm" in bone else "leg"
    body = body or p.limb_body(side, kind)
    a, b = p.joint[side + bone], p.joint[rig.aims[side + bone]]
    axis = unit(b - a)
    front = unit(np.array([0, 0, 1.0]) - axis * axis[2])
    across = unit(np.cross(axis, front)) * -1
    across = across * np.sign(across[0] * sign or 1)
    length = np.linalg.norm(b - a)
    count = max(int(np.hypot((end - start) * length, abs(turns) * 0.38) / step), 8)
    path, out = [], []
    last = 0.05
    for t in np.linspace(0, 1, count):
        angle = math.radians(phase) + 2 * math.pi * turns * t
        d = front * math.cos(angle) + across * math.sin(angle)
        c = lerp(a, b, lerp(start, end, t))
        r = body.outer(c, d, 0.3)
        last = r if r is not None else last
        path.append(c + d * (last + lift))
        out.append(d)
    path, out = np.array(path), np.array(out)
    path[1:-1] = (path[:-2] + path[2:] + 2 * path[1:-1]) / 4
    return p.add(sweep(path, surface.strap_profile(width, thick), out, weights=body.nearest(path)[2], **{**dict(material="leather", color="#4a2c1a"), **looks}))


def stitches(p, loop, every=0.018, size=0.014, radius=0.0016, lift=0.001, inset=0.006, **looks):
    """Coarse stitches across the edge of a cut piece; the loop is one of those a cut piece keeps."""
    q, n, w = loop["p"], loop["n"], loop["w"]
    if loop["closed"]:
        q, n, w = (np.concatenate([x, x[:1]]) for x in (q, n, w))
    along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    way = np.gradient(q, axis=0)
    made = []
    r = np.random.default_rng(int(along[-1] * 1e4))
    for s in np.arange(every / 2, along[-1], every):
        pick = lambda v: np.array([np.interp(s, along, v[:, k]) for k in range(v.shape[1])])
        o, normal, t = pick(q), unit(pick(n)), unit(pick(way))
        # The mesh lies on the left of its edge.
        inward = unit(np.cross(normal, t) + t * r.uniform(-0.35, 0.35))
        points = np.stack([o - inward * size * 0.35 - normal * 0.002, o + inward * inset * 0.4 + normal * (lift + radius), o + inward * size - normal * 0.0005])
        made.append(surface.tube(catmull(points, 5), radius, 5, normal, weights=np.tile(pick(w), (5, 1)), **{**dict(material="rope", color="#2a1a10"), **looks}))
    return p.add(surface.join(made))


def hollows(amount, color):
    """Shadow below the cheekbones and at the temples, which makes a face gaunt."""
    def layer(painter):
        x, y, eye = painter.ax, painter.y, painter.eye
        q = np.clip((x - eye[0] - 0.02) / 0.42, 0, 1)
        line = eye[1] - lerp(0.98, 0.52, q)
        cheek = np.exp(-((y - line + 0.05) / lerp(0.10, 0.16, q)) ** 2) * smoothstep(eye[0] - 0.08, eye[0] + 0.14, x)
        temple = np.exp(-((y - eye[1] - 0.30) / 0.22) ** 2) * smoothstep(eye[0] + 0.22, eye[0] + 0.42, x) * 0.6
        painter.tint(np.maximum(cheek, temple) * painter.front * painter.head * amount, color)
    return layer


def brow(color, width=0.115, line=((-0.64, 0.62), (-0.2, 0.8), (0.36, 0.97), (1.0, 0.7)), amount=0.92):
    """A layer for the skin: brows with a clean shape and only a hint of hairs, which stays sharp in small textures. Give the look brow=None with it."""
    from skin import curve_distance, spline

    def paint(painter):
        ex, ey, _ = painter.eye
        u, v = (painter.ax - ex) / ex, (painter.y - ey) / ex
        d, t = curve_distance(u, v, spline(np.array(line, float), 40))
        half = width * np.interp(t, [0, 0.10, 0.5, 1], [0.55, 0.95, 0.85, 0.10])
        shape = 1 - smoothstep(half - 0.035, half + 0.03, d)
        grain = 0.5 + 0.5 * np.sin((u * 0.55 + v * 0.8) * 34)
        body = shape * (0.80 + 0.2 * grain) * lerp(0.55, 1.0, smoothstep(0, 0.22, t)) * painter.front
        painter.hair_mask = np.maximum(painter.hair_mask, body)
        painter.tint(body * amount, color)
    return paint


def flat_sole(p, boot, sole, high=0.02):
    """Sets right the sole of a boot without a heel: it ends below the heel and does not climb up behind it."""
    floor = sole.v[:, 1].min()
    low = boot.v[(boot.v[:, 1] < floor + 0.045) & (np.abs(boot.v[:, 0] - sole.v[:, 0].mean()) < 0.09)]
    a, b = sole.v[:, 2].min(), sole.v[:, 2].max()
    start = low[:, 2].min() + 0.004
    sole.v[:, 2] = start + (sole.v[:, 2] - a) * (b - start) / (b - a)
    sole.v[:, 1] = np.minimum(sole.v[:, 1], floor + high)


def calm(piece, weight, rounds=10):
    """Smooths a piece where the weight of each vertex says so, without closing or opening anything."""
    f = np.where(piece.f < 0, piece.f[:, :1], piece.f)
    edges = np.concatenate([np.stack([f[:, k], f[:, (k + 1) % f.shape[1]]], 1) for k in range(f.shape[1])])
    edges = np.unique(np.sort(edges, 1), axis=0)
    edges = edges[edges[:, 0] != edges[:, 1]]
    count = np.maximum(np.bincount(edges.reshape(-1), minlength=len(piece.v)), 1)[:, None]
    for _ in range(rounds):
        total = np.zeros_like(piece.v)
        np.add.at(total, edges[:, 0], piece.v[edges[:, 1]])
        np.add.at(total, edges[:, 1], piece.v[edges[:, 0]])
        piece.v = piece.v + (total / count - piece.v) * 0.6 * np.asarray(weight)[:, None]
    return piece


def bare_thighs(left=0.85, right=0.85):
    """A layer for the skin: a skirt or panel that swings leaves only a little of its shadow on the thighs, since they move out of it with every step."""
    def paint(painter):
        if painter.occlusion is None:
            return
        source = painter.c.source
        for side, amount in (("l", left), ("r", right)):
            thigh = smoothstep(0.35, 0.8, painter.c.of(source.weights[:, source.bones.index(f"thigh_{side}")]))
            painter.occlusion = lerp(painter.occlusion, np.maximum(painter.occlusion, 0.72), thigh * amount)
    return paint


def gathered(p, side, bone, t, wide, thick, seed=0, offset=0.010, wave=0.006, columns=40, rows=8, turn=(-100, 110), crease=0.12, **looks):
    """A roll of soft cloth or leather around a limb: a band pushed up, a boot that has slid down."""
    limb = p.limb_body(side, "arm" if "Arm" in bone else "leg")
    a, b = p.joint[side + bone], p.joint[rig.aims[side + bone]]
    axis = unit(b - a)
    front = (0, 0, 1)
    path, ahead_, across, angle, r = p.rings(limb, np.array([lerp(a, b, t + d) for d in (-0.01, 0.0, 0.01)]), front, columns, offset)
    out = ahead_[1] * np.cos(angle)[:, None] + across[1] * np.sin(angle)[:, None]
    ripple = np.sin(angle * 2 + seed * 1.9) * wave + np.sin(angle * 5 + seed) * wave * 0.4
    grid = []
    for x in np.radians(np.linspace(*turn, rows)):
        fold = crease * thick * (np.sin(x * 5 + angle * 1.0 + seed) + 0.7 * np.sin(x * 9 - angle * 2.0 + seed * 2)) if rows > 9 else 0.0
        grid.append(path[1] + out * (r[1] + math.cos(x) * thick + 0.002 + 0.25 * ripple + fold)[:, None] + axis * (math.sin(x) * wide / 2 + ripple)[:, None])
    grid = np.array(grid)
    w = limb.nearest(grid.reshape(-1, 3))[2]
    ring = lambda x: np.concatenate([x, x[:, :1]], 1)
    return sheet(p, ring(grid), ring(w.reshape(rows, columns, -1)).reshape(rows * (columns + 1), -1), ("from", lerp(a, b, t)), thick=0.003, front=looks)


class Over:
    """A body with pieces that already lie on it, to fit the next ones over them."""

    def __init__(self, body, *pieces):
        self.body = body
        self.more = [surface.Body(x.v, x.f, x.w) for x in pieces]

    def outer(self, center, direction, reach=0.6):
        found = [r for r in (x.outer(center, direction, reach) for x in (self.body, *self.more)) if r is not None]
        return max(found) if found else None

    def nearest(self, points):
        return self.body.nearest(points)


class Bodies:
    """Several parts of a body as one to lie on: the nearest place of all of them counts."""

    def __init__(self, *parts):
        self.parts = parts

    def nearest(self, points):
        points = np.atleast_2d(points)
        found = [x.nearest(points) for x in self.parts]
        far = np.stack([np.linalg.norm(points - f[0], axis=1) for f in found])
        best = far.argmin(0)
        return tuple(np.stack([f[k] for f in found])[best, np.arange(len(points))] for k in range(3))

    def outer(self, center, direction, reach=0.6):
        found = [r for r in (x.outer(center, direction, reach) for x in self.parts) if r is not None]
        return max(found) if found else None


def round_body(p, height, count=96, lift=0.0, body=None):
    """A line around the hips at a height that depends on the angle: places, directions away from the body, weights and the angles, from -180 to 180 with 0 in front."""
    body = body or p.limb_body("", "torso_legs")
    angles = np.linspace(-180, 180, count, endpoint=False)
    a = np.radians(angles)
    out = np.stack([np.sin(a), a * 0, np.cos(a)], 1)
    centers = np.array([p.spine(height(x) if callable(height) else height) for x in angles])
    r = np.array([body.outer(c, d, 0.4) or 0.12 for c, d in zip(centers, out)])
    # A cloth pulled around the body spans its hollows.
    for _ in range(12):
        r = np.maximum(r, (np.roll(r, 1) + np.roll(r, -1)) / 2)
    path = centers + out * (r + lift)[:, None]
    return path, out, body.nearest(path)[2], angles


def sash(p, height, wide=0.06, lift=0.012, thick=0.012, pleats=3, twist=2.0, rows=12, count=96, seed=0, body=None, **looks):
    """A soft cloth wound around the hips, with folds that run along it and rise and fall."""
    path, out, w, angles = round_body(p, height, count, lift, body)
    grid = []
    a = np.radians(angles)
    noise = surface.Noise(seed + 3)
    for v in np.linspace(0, 1, rows):
        bulge = math.sin(v * math.pi) ** 0.6
        crease = np.sin(v * pleats * 2 * math.pi + twist * np.sin(a + seed) + 1.2 * noise(np.stack([np.sin(a) * 2, np.cos(a) * 2, np.full(len(a), v * 2)], 1)))
        grid.append(path + out * (thick * bulge * (0.62 + 0.38 * crease) - 0.004 * (1 - bulge))[:, None] + np.array([0, 1.0, 0]) * ((0.5 - v) * wide * (1 + 0.12 * np.sin(a * 3 + seed)))[:, None])
    grid = np.array(grid)
    ring = lambda x: np.concatenate([x, x[:, :1]], 1)
    weights = np.tile(w, (rows, 1)).reshape(rows, count, -1)
    sheet(p, ring(grid), ring(weights).reshape(rows * (count + 1), -1), ("from", p.spine(path[:, 1].mean())), thick=0.003, front=looks)
    return path, out, w, angles


def wrap(p, height, angles, length, flare=0.05, folds=7, fold_depth=0.008, lift=0.006, rows=16, columns=96, legs=0.75, seed=0, front=None, back=None, thick=0.003, cling=False):
    """A short skirt wrapped around the hips from one angle to another, that goes along with the thighs. Length may be a function of the share of the way around. One that clings goes along with each thigh as much as the skin below it does, or a thigh this close to it would come through."""
    body = p.limb_body("", "torso_legs")
    path, out, w, at = round_body(p, height, 180, lift, body)
    turn = np.linspace(angles[0], angles[1], columns)
    pick = lambda v: np.stack([np.interp((turn + 180) % 360 - 180, at, v[:, k], period=360) for k in range(v.shape[1])], 1)
    top, away, w = pick(path), unit(pick(out)), pick(w)
    u = np.linspace(0, 1, columns)
    long = length(u) if callable(length) else np.full(columns, float(length))
    grid = np.zeros((rows, columns, 3))
    radius = np.linalg.norm((top - np.array([p.spine(y) for y in top[:, 1]])) * (1, 0, 1), axis=1)
    last = radius.copy()
    for i, v in enumerate(np.linspace(0, 1, rows)):
        y = top[:, 1] - long * v
        ripple = np.sin(np.radians(turn) * folds + seed + 0.8 * np.sin(np.radians(turn) * 2.3)) * fold_depth * smoothstep(0, 0.5, v)
        r = radius + flare * v ** 1.2
        for c in range(columns):
            middle = p.spine(max(y[c], p.y("hip")))
            hit = body.outer(np.array([middle[0], y[c], middle[2]]), away[c], 0.4)
            if hit is not None:
                r[c] = max(r[c], hit + lift + 0.004 * v)
        for _ in range(int(6 * v) + 1):
            r = np.maximum(r, (np.concatenate([r[:1], r[:-1]]) + np.concatenate([r[1:], r[-1:]])) / 2)
        r = np.maximum(r, last - 0.002)
        last = r
        base = np.array([p.spine(max(q, p.y("hip"))) for q in y]) * (1, 0, 1)
        grid[i] = base + away * (r + ripple + fold_depth * smoothstep(0, 0.5, v))[:, None] + np.stack([np.zeros(columns), y, np.zeros(columns)], 1)
    flat = grid.reshape(-1, 3)
    share = np.repeat(smoothstep(0.05, 0.9, np.linspace(0, 1, rows)), columns) * legs
    left = smoothstep(-0.13, 0.13, flat[:, 0])
    if cling:
        skin = body.nearest(flat)[2]
        carried = sum(skin[:, p.sk.names.index(f"{s}UpperLeg")] for s in ("Left", "Right")).reshape(rows, columns)
        for _ in range(3):
            carried[1:-1] = (carried[:-2] + carried[2:] + 2 * carried[1:-1]) / 4
            carried[:, 1:-1] = (carried[:, :-2] + carried[:, 2:] + 2 * carried[:, 1:-1]) / 4
        share = np.maximum(share, np.clip(carried.reshape(-1), 0, 1))
    weights = p.only("Hips") * (1 - share)[:, None] + (p.only("LeftUpperLeg") * left[:, None] + p.only("RightUpperLeg") * (1 - left)[:, None]) * share[:, None]
    fit = np.stack([np.tile(u, rows), 1 - ((np.tile(top[:, 1], rows) - flat[:, 1]) / long.max())], 1)
    return sheet(p, grid, weights, ("from", p.spine(p.y("hip"))), thick=thick, front=front, back=back, fit=fit)


def plait(h, path, width=0.013, lump=0.013, taper=0.55, sides=5, shade=1.0, end=0.05, flat=0.42):
    """One thin braid along a path, drawn as a row of lumps that lie to the left and right in turn. Costs little, so that a head can carry many."""
    size = np.linalg.norm(np.diff(path, axis=0), axis=1).sum()
    count = max(int(size / lump), 6)
    c = catmull(np.asarray(path, float), count * 2 + 1)
    s = np.linspace(0, 1, len(c))
    t = unit(np.gradient(c, axis=0))
    outward = (c - h.center) * (1, 0.2, 1) + (0, 0.02, 0)
    side = unit(np.cross(t, outward))
    up = np.cross(side, t)
    k = np.arange(len(c))
    lumps = k % 2 == 1
    wide = width * lerp(1, taper, s) * np.minimum(1, (1 - s) / end * 0.8 + 0.2)
    c = c + side * (np.where(lumps, np.where(k % 4 == 1, 1, -1), 0) * wide * 0.12)[:, None]
    piece = sweep(c, surface.circle(sides, 0.5, flat), up, scale=wide * np.where(lumps, 1.06, 0.74), caps=True, material="plain", surface="Hair")
    own = 1 + h.random.normal() * h.vary
    base = lerp(h.color, h.tip, smoothstep(0.3, 1.0, s)[:, None]) * np.where(lumps, 1.12, 0.45)[:, None] * own * shade
    around = np.tile(0.85 + 0.3 * np.maximum(np.sin(np.arange(sides) / sides * 2 * math.pi), 0), len(c))
    colors = np.concatenate([np.repeat(base, sides, 0) * around[:, None], base[:1], base[-1:]])
    piece.looks["colors"] = np.clip(colors, 0, 1)
    piece.path = c
    h.pieces.append(piece)
    return c, wide


def coin(radius=0.018, height=0.0032, **looks):
    """A gold coin with a raised rim and a mark in its middle."""
    import garments
    return garments.disc(radius, height, ((1.0, 0.7), (0.93, 1.0), (0.82, 1.0), (0.78, 0.55), (0.42, 0.55), (0.36, 0.95), (0.0, 1.0)), 16, **{**dict(material="gold", color="#d8a238"), **looks})


def anchor(size=0.055, **looks):
    """A little anchor that hangs from its ring, looking along Z."""
    look = {**dict(material="gold", color="#d8a238"), **looks}
    r = size * 0.055
    parts = [surface.tube(np.array([(0, -0.16, 0), (0, -0.5, 0), (0, -0.96, 0)]) * size, r * 1.1, 6, (0, 0, 1), **look),
             surface.tube(np.array([(-0.26, -0.30, 0), (0, -0.30, 0), (0.26, -0.30, 0)]) * size, r, 6, (0, 0, 1), **look)]
    a = np.radians(np.linspace(0, 360, 9)[:-1])
    parts.append(sweep(np.stack([np.sin(a) * 0.10, -0.08 + np.cos(a) * 0.10, a * 0], 1) * size, surface.circle(5, r * 0.8), (0, 0, 1), closed=True, **look))
    arms = catmull(np.array([(-0.42, -0.62, 0), (-0.30, -0.86, 0), (0, -0.98, 0), (0.30, -0.86, 0), (0.42, -0.62, 0)]) * size, 11)
    parts.append(sweep(arms, surface.circle(6, r * 1.15), (0, 0, 1), scale=np.interp(np.linspace(-1, 1, 11), [-1, 0, 1], [0.8, 1.3, 0.8]), **look))
    for s in (1, -1):
        fluke = np.array([(0.42, -0.50), (0.54, -0.70), (0.30, -0.66)]) * (s, 1)
        parts.append(surface.blade(fluke * size, r * 2.4, size * 0.03, **look))
    return parts


def line_between(p, start, end, first, second, radius=0.004, count=24, sag=0.0, down=(0, 0, -1), **looks):
    """A rope from one bone to another that stretches when they part: every place of it follows both, the nearer one more."""
    s = np.linspace(0, 1, count)
    path = np.asarray(start, float) + (np.asarray(end, float) - start) * s[:, None] + np.asarray(down, float) * (sag * 4 * s * (1 - s))[:, None]
    w = p.only(first) * (1 - s)[:, None] + p.only(second) * s[:, None]
    return p.add(surface.tube(path, radius, 6, (0.3, 0.9, 0.2), weights=w, **{**dict(material="rope", color="#b08a58"), **looks}))


def head_cloth(p, h, edge, offset, rows=20, columns=100, thick=0.003, **looks):
    """A cloth bound over the head: from an edge, given as the elevation for each azimuth from -180 to 180, up to the crown. Offset tells for places how far they stand off the skull."""
    turn = np.linspace(-180, 180, columns, endpoint=False)
    low = np.array([edge(a) for a in turn])
    grid = []
    for v in np.linspace(0, 1, rows):
        line = []
        for a, e in zip(turn, low):
            x, y = math.radians(a), math.radians(lerp(e, 89.0, v))
            line.append((math.sin(x) * math.cos(y), math.sin(y), math.cos(x) * math.cos(y)))
        grid.append(line)
    d = np.array(grid)
    r = np.array([[h.head.outer(h.center, q, 0.4) or 0.1 for q in line] for line in d])
    for _ in range(3):
        r[1:-1] = (r[:-2] + r[2:] + 2 * r[1:-1]) / 4
        r = (np.roll(r, 1, 1) + np.roll(r, -1, 1) + 2 * r) / 4
    q = h.center + d * r[..., None]
    q = q + d * offset(q.reshape(-1, 3), np.repeat(np.linspace(0, 1, rows), columns)).reshape(rows, columns, 1)
    ring = lambda x: np.concatenate([x, x[:, :1]], 1)
    q = ring(q)
    return sheet(p, q, np.tile(p.only("Head"), (q.shape[0] * q.shape[1], 1)), ("from", h.center), thick=thick, front=looks)


def long_skirt(p, name, ring, angles, length, flare=0.16, folds=5.0, fold_depth=0.03, chains=7, joints=5, rows=22, columns=90, thick=0.0035, legs=0.02, front=None, back=None, rim=None, rim_size=0.005, seed=0, aside=0.0, yoke=0.0):
    """The skirt of a coat, open in front, with a lining of its own and bones that let it swing. Ring is a line around the waist as round_body gives it; length and flare may be functions of the share of the way around. Aside is how many degrees its front edges draw back toward the sides, yoke the share of the length that lies still on the hips."""
    path, out, _, at = ring
    body = p.limb_body("", "torso_legs")
    turn = np.linspace(angles[0], angles[1], columns)
    pick = lambda v: np.stack([np.interp((turn + 180) % 360 - 180, at, v[:, k], period=360) for k in range(3)], 1)
    top, away = pick(path), unit(pick(out))
    u = np.linspace(0, 1, columns)
    long = length(u) if callable(length) else np.full(columns, float(length))
    wide = flare(u) if callable(flare) else np.full(columns, float(flare))
    middle = np.array([p.spine(y) for y in top[:, 1]]) * (1, 0, 1)
    radius = np.linalg.norm(top * (1, 0, 1) - middle, axis=1)
    noise = surface.Noise(seed + 2)
    grid, last = np.zeros((rows, columns, 3)), radius.copy()
    for i, v in enumerate(np.linspace(0, 1, rows)):
        y = top[:, 1] - long * v
        ripple = np.sin(u * folds * 2 * math.pi + seed + 0.9 * noise(np.stack([u * 3, u * 0 + v, u * 0], 1))) * fold_depth * smoothstep(0, 0.6, v) * (0.5 + 0.7 * v)
        r = radius + wide * (0.75 * v + 0.25 * v ** 2)
        if aside:
            a = np.radians(turn + aside * smoothstep(0, max(yoke * 1.5, 0.3), v) * (1 - 2 * u))
            away = lerp(unit(pick(out)), np.stack([np.sin(a), a * 0, np.cos(a)], 1), smoothstep(0, 0.12, v))
        for c in range(columns):
            hit = body.outer(np.array([middle[c, 0], y[c], middle[c, 2]]), away[c], 0.5)
            if hit is not None:
                r[c] = max(r[c], hit + legs)
        for _ in range(int(10 * v)):
            r = np.maximum(r, (np.concatenate([r[:1], r[:-1]]) + np.concatenate([r[1:], r[-1:]])) / 2)
        r = np.maximum(r, last)
        last = r
        grid[i] = middle + away * (r + ripple)[:, None] + np.stack([y * 0, y, y * 0], 1)
    # The bones.
    names = []
    for c in range(chains):
        column = (c + 0.5) / chains * (columns - 1)
        bone = "Hips"
        for j in range(joints):
            i = (yoke + (1 - yoke) * j / joints) * (rows - 1)
            q = lerp(grid[int(i), int(column)], grid[min(int(i) + 1, rows - 1), int(column)], i - int(i))
            p.sk.add(f"Cloth_{name}_{c}_{j}", bone, q)
            bone = f"Cloth_{name}_{c}_{j}"
            names.append(p.sk.names.index(bone))
    U, V = np.tile(u, rows), np.repeat(np.linspace(0, 1, rows), columns)
    w = np.zeros((rows * columns, len(p.sk.names)))
    cs = np.clip(U * chains - 0.5, 0, chains - 1)
    c0 = np.floor(cs).astype(int)
    near = smoothstep(0, 1, cs - c0)
    js = np.maximum((V - yoke) / (1 - yoke) * joints - 0.5, -1.0)
    j0 = np.floor(js).astype(int)
    for c, share_c in ((c0, 1 - near), (np.minimum(c0 + 1, chains - 1), near)):
        for j, share in ((j0, 1 - (js - j0)), (j0 + 1, js - j0)):
            j = np.minimum(j, joints - 1)
            bone = np.where(j < 0, p.sk.names.index("Hips"), np.array(names)[np.clip(c * joints + j, 0, len(names) - 1)])
            np.add.at(w, (np.arange(len(U)), bone), share_c * share)
    fit = np.stack([U, 1 - V], 1)
    one, other = sheet(p, grid, w, ("from", p.spine(p.y("hip"))), thick=thick, front=front, back=back, rim=rim, rim_size=rim_size, fit=fit)
    return grid, one, w.reshape(rows, columns, -1)


def ruffle(p, side, bone, start, end, flare=0.045, waves=9, depth=0.016, offset=0.012, rows=7, columns=72, seed=0, **looks):
    """A frill around a wrist: cloth that spreads and folds in waves toward the hand."""
    limb = p.limb_body(side, "arm")
    a, b = p.joint[side + bone], p.joint[rig.aims[side + bone]]
    axis = unit(b - a)
    path, ahead_, across, angle, r = p.rings(limb, np.array([lerp(a, b, start + d) for d in (-0.01, 0.0, 0.01)]), (0, 0, 1), columns, offset)
    out = ahead_[1] * np.cos(angle)[:, None] + across[1] * np.sin(angle)[:, None]
    long = np.linalg.norm(b - a) * (end - start)
    turn = angle * waves + seed + 0.8 * np.sin(angle * 2 + seed)
    grid = []
    for v in np.linspace(0, 1, rows):
        ripple = np.sin(turn + 0.7 * v) * depth * v ** 0.8
        reach = long * v * (1 + 0.18 * np.cos(turn * 1.0 + 1.2) * v)
        grid.append(path[1] + out * (r[1] + flare * v ** 1.3 + ripple)[:, None] + axis * reach[:, None])
    grid = np.array(grid)
    w = np.tile(p.only(side + bone) * 0.65 + p.only(side + "Hand") * 0.35, (rows * (columns + 1), 1))
    ring = lambda x: np.concatenate([x, x[:, :1]], 1)
    return sheet(p, ring(grid), w, ("from", lerp(a, b, start)), thick=0.0018, front=looks)


def only_front(p, pieces, angle):
    """Leaves out what of these pieces lies further around the body than an angle, because something covers it there."""
    for piece in pieces:
        c = np.stack([piece.v[np.where(face < 0, face[0], face)].mean(0) for face in piece.f])
        middle = np.array([p.spine(y)[2] for y in c[:, 1]])
        keep = np.abs(np.degrees(np.arctan2(c[:, 0], c[:, 2] - middle))) < angle
        piece.f = piece.f[keep]
        if piece.uv is not None:
            piece.uv = piece.uv[keep]
    kept = [x for x in p.pieces if len(x.f)]
    p.pieces[:] = kept


def belt_fit(piece, picture, times):
    """Lays a picture along a belt, repeated around it."""
    count = len(piece.path)
    columns = len(piece.v) // count
    u = np.repeat(np.arange(count) / count * times * 2, columns)
    # The picture runs forth and back, so that it has no seam.
    u = 1 - np.abs(u % 2 - 1)
    profile = np.array([0.02, 0.98, 0.98, 0.92, 0.08, 0.02])
    piece.fit = np.stack([u, np.tile(profile, count)], 1)
    piece.looks["decal"] = picture


def ring(p, side, t, lift, bone="LowerArm", columns=40):
    """A line around a limb at a share of the length of its bone, with the directions away from it and up along it, and the weights there."""
    body = p.limb_body(side, "arm" if "Arm" in bone else "leg")
    a, b = p.joint[side + bone], p.joint[rig.aims[side + bone]]
    path, front, across, angle, r = p.rings(body, np.stack([lerp(a, b, t - 0.02), lerp(a, b, t), lerp(a, b, t + 0.02)]), (0, 0, 1), columns, lift)
    out = front[1] * np.cos(angle)[:, None] + across[1] * np.sin(angle)[:, None]
    line = path[1] + out * r[1][:, None]
    return line, out, np.tile(unit(a - b), (columns, 1)), body.nearest(line)[2]


def scrolls(p, path, out, up, weights, size=0.019, count=12, thick=0.0034, rise=0.001, skip=0.0, **looks):
    """Wrought scrolls that run around a belt or a bracer along a closed line, each an S whose ends curl up. Size is half of how high one is, skip how much room is left around the middle of the front (in meters)."""
    path, out, up, w = (np.concatenate([x, x[:1]]) for x in (path, out, up, weights))
    along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    ahead = along[np.argmax(path[:, 2])]
    a = np.linspace(0, 2 * math.pi * 1.4, 18)
    far = size * (1 - 0.72 * a / a[-1])
    half = np.stack([far * np.cos(a) - size, far * np.sin(a)], 1)
    curve = np.concatenate([half[::-1], -half[1:]])
    thin = np.interp(np.linspace(-1, 1, len(curve)), (-1, -0.8, 0, 0.8, 1), (1.15, 0.65, 1.0, 0.65, 1.15))
    made, room = [], (along[-1] - 2 * skip) / count
    for k in range(count):
        # Those on both sides of the middle are each other's mirror.
        middle = skip + (k + 0.5) * room
        way = 1 if middle < along[-1] / 2 else -1
        place = np.mod(ahead + middle + way * curve[:, 0] * room / (4 * size) * 0.96, along[-1])
        pick = lambda x: np.stack([np.interp(place, along, x[:, i]) for i in range(x.shape[1])], 1)
        normal = unit(pick(out))
        made.append(surface.sweep(pick(path) + pick(up) * curve[:, 1:] + normal * rise, surface.circle(5, thick), normal, scale=thin, weights=pick(w), **looks))
    return p.add(surface.join(made))
