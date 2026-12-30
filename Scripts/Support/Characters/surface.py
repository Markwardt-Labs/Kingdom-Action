"""Geometry tools: cutting clothes out of a body, lofting them around limbs, straps, tubes, turned parts and hanging cloth.

Supports build.py and is not run directly. Runs inside Blender for its ray casting. Same axes as human.py: Y up, the face looks along +Z.
"""
import math

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


class Noise:
    """Smooth random numbers over space, from -1 to 1."""

    def __init__(self, seed=0):
        self.table = np.random.default_rng(seed).random((64, 64, 64)).astype(np.float32) * 2 - 1

    def __call__(self, p, scale=1.0):
        p = np.asarray(p, np.float32) * np.float32(scale) if np.ndim(scale) == 0 else np.asarray(p, float) * scale
        if p.ndim == 1:
            p = np.stack([p, p * 0, p * 0], -1)
        i = np.floor(p).astype(np.int32)
        f = p - i
        f = f * f * (3 - 2 * f)
        x, y, z = i[..., 0] & 63, i[..., 1] & 63, i[..., 2] & 63
        X, Y, Z = (x + 1) & 63, (y + 1) & 63, (z + 1) & 63
        fx, fy, fz = f[..., 0], f[..., 1], f[..., 2]
        t = self.table
        near = lerp(lerp(t[x, y, z], t[X, y, z], fx), lerp(t[x, Y, z], t[X, Y, z], fx), fy)
        far = lerp(lerp(t[x, y, Z], t[X, y, Z], fx), lerp(t[x, Y, Z], t[X, Y, Z], fx), fy)
        return lerp(near, far, fz)

    def rough(self, p, scale=1.0, octaves=3):
        return sum(self(p, scale * 2 ** o) * 0.5 ** o for o in range(octaves))


class Piece:
    """A part of a character: vertices, faces (four corners, the last one -1 for a triangle), weights to bones and what it is made of."""

    def __init__(self, v, f, w=None, uv=None, fit=None, material="leather", surface="Outfit", **looks):
        self.v = np.asarray(v, float).reshape(-1, 3)
        f = np.asarray(f, int)
        if f.size == 0:
            f = f.reshape(0, 4)
        if f.shape[1] == 3:
            f = np.concatenate([f, -np.ones((len(f), 1), int)], 1)
        self.f = f
        self.w = w
        self.uv = uv
        self.fit = np.zeros((len(self.v), 2)) if fit is None else np.asarray(fit, float)
        self.material, self.surface, self.looks = material, surface, looks
        self.loops = []
        self.sharp = looks.pop("sharp", None)
        # Which way strands of hair run at each vertex, for hair and fur.
        self.along = None
        # Where a lock of a beard grows, which it moves with.
        self.anchor = None

    def copy(self):
        p = Piece(self.v.copy(), self.f.copy(), None if self.w is None else self.w.copy(), None if self.uv is None else self.uv.copy(), self.fit.copy(), self.material, self.surface, **self.looks)
        p.sharp, p.along = self.sharp, self.along
        return p

    def moved(self, matrix=None, offset=(0, 0, 0), scale=1.0):
        p = self.copy()
        v = p.v * np.asarray(scale, float)
        p.v = (v @ np.asarray(matrix).T if matrix is not None else v) + np.asarray(offset, float)
        s = np.asarray(scale, float) * np.ones(3)
        if np.prod(s) * (np.linalg.det(matrix) if matrix is not None else 1) < 0:
            p.flip()
        return p

    def flip(self):
        quads = self.f[:, 3] >= 0
        new = self.f.copy()
        new[quads] = self.f[quads][:, ::-1]
        new[~quads, :3] = self.f[~quads][:, 2::-1]
        if self.uv is not None:
            uv = self.uv.copy()
            uv[quads] = self.uv[quads][:, ::-1]
            uv[~quads, :3] = self.uv[~quads][:, 2::-1]
            self.uv = uv
        self.f = new
        return self

    def mirrored(self):
        """The same on the other side of the body, weights included."""
        import rig
        p = self.copy()
        p.v[:, 0] *= -1
        p.flip()
        if p.w is not None:
            swap = list(range(p.w.shape[1]))
            for i, n in enumerate(rig.names):
                other = n.replace("Left", "Right") if n.startswith("Left") else n.replace("Right", "Left")
                swap[i] = rig.index[other]
            p.w = p.w[:, swap]
        return p

    def normals(self):
        a, b, c = self.v[self.f[:, 0]], self.v[self.f[:, 1]], self.v[self.f[:, 2]]
        d = np.where(self.f[:, 3:4] >= 0, self.v[self.f[:, 3]], a)
        n = np.cross(c - a, d - b) * 0.5
        tri = self.f[:, 3] < 0
        n[tri] = np.cross(b[tri] - a[tri], c[tri] - a[tri]) * 0.5
        out = np.zeros_like(self.v)
        for k in range(4):
            ok = self.f[:, k] >= 0
            np.add.at(out, self.f[ok, k], n[ok])
        return unit(out)

    def edges(self):
        f = self.f
        e = [f[:, [0, 1]], f[:, [1, 2]], np.where(f[:, 3:4] >= 0, f[:, [2, 3]], f[:, [2, 0]]), f[f[:, 3] >= 0][:, [3, 0]]]
        return np.concatenate(e)

    def smooth(self, rounds=1, amount=0.5, mask=None):
        """Evens the vertices out over their neighbors."""
        e = np.unique(np.sort(self.edges(), 1), axis=0)
        count = np.zeros(len(self.v))
        np.add.at(count, e[:, 0], 1)
        np.add.at(count, e[:, 1], 1)
        for _ in range(rounds):
            total = np.zeros_like(self.v)
            np.add.at(total, e[:, 0], self.v[e[:, 1]])
            np.add.at(total, e[:, 1], self.v[e[:, 0]])
            step = (total / np.maximum(count, 1)[:, None] - self.v) * amount
            self.v += step if mask is None else step * mask[:, None]
        return self


def join(pieces, **looks):
    """Pieces of one material as one."""
    v, f, w, uv, fit, n = [], [], [], [], [], 0
    for p in pieces:
        v.append(p.v)
        f.append(np.where(p.f >= 0, p.f + n, -1))
        w.append(p.w)
        uv.append(p.uv)
        fit.append(p.fit)
        n += len(p.v)
    first = pieces[0]
    out = Piece(np.concatenate(v), np.concatenate(f), np.concatenate(w) if w[0] is not None else None, np.concatenate(uv) if all(u is not None for u in uv) else None, np.concatenate(fit), first.material, first.surface, **{**first.looks, **looks})
    out.sharp = first.sharp
    if all(p.along is not None for p in pieces):
        out.along = np.concatenate([p.along for p in pieces])
    return out


def refine(v, quads, extra=None):
    """One step of Catmull-Clark subdivision of an all quad mesh. Extra values per vertex are carried along evenly."""
    quads = np.asarray(quads)
    edges = np.concatenate([quads[:, [0, 1]], quads[:, [1, 2]], quads[:, [2, 3]], quads[:, [3, 0]]])
    key, first, inverse, count = np.unique(np.sort(edges, 1), axis=0, return_index=True, return_inverse=True, return_counts=True)
    inverse = inverse.reshape(-1)
    m = len(quads)
    face_point = v[quads].mean(1)
    middle = v[key].mean(1)
    sums = np.zeros((len(key), 3))
    np.add.at(sums, inverse, np.tile(face_point, (4, 1)))
    inner = count == 2
    edge_point = np.where(inner[:, None], (middle * 2 + sums) / 4, middle)
    valence = np.zeros(len(v))
    np.add.at(valence, quads.reshape(-1), 1)
    f_sum = np.zeros_like(v)
    np.add.at(f_sum, quads.reshape(-1), np.repeat(face_point, 4, 0))
    e_sum, e_count = np.zeros_like(v), np.zeros(len(v))
    for k in (0, 1):
        np.add.at(e_sum, key[:, k], middle)
        np.add.at(e_count, key[:, k], 1)
    b_sum, b_count = np.zeros_like(v), np.zeros(len(v))
    for k in (0, 1):
        np.add.at(b_sum, key[~inner, k], middle[~inner])
        np.add.at(b_count, key[~inner, k], 1)
    n = np.maximum(valence, 1)[:, None]
    new = (f_sum / n + 2 * e_sum / np.maximum(e_count, 1)[:, None] + (n - 3) * v) / n
    rim = b_count > 0
    new[rim] = (b_sum[rim] / b_count[rim][:, None] + v[rim]) / 2
    a, b = len(v), len(v) + len(key)
    e = inverse.reshape(4, m).T + a
    f = np.arange(m) + b
    out = np.concatenate([np.stack([quads[:, i], e[:, i], f, e[:, (i + 3) % 4]], 1) for i in range(4)])
    carried = None if extra is None else np.concatenate([extra, extra[key].mean(1), extra[quads].mean(1)])
    return np.concatenate([new, edge_point, face_point]), out, carried


def quartered(corners):
    """Values at the corners of quads, at the corners of the quads that refine makes of them."""
    middle = corners.mean(1)
    return np.concatenate([np.stack([corners[:, i], (corners[:, i] + corners[:, (i + 1) % 4]) / 2, middle, (corners[:, (i + 3) % 4] + corners[:, i]) / 2], 1) for i in range(4)])


def clip(v, tris, field, carried):
    """Keeps where the field is below zero, cutting triangles exactly along its edge. All arrays in carried are cut along."""
    tris = np.asarray(tris)
    inside = field < 0
    count = inside[tris].sum(1)
    keep = [tris[count == 3]]
    new, new_from = {}, []

    def cut(a, b):
        k = (min(a, b), max(a, b))
        if k not in new:
            t = field[k[0]] / (field[k[0]] - field[k[1]])
            new[k] = len(v) + len(new_from)
            new_from.append((k[0], k[1], t))
        return new[k]

    more = []
    for t in tris[(count == 1) | (count == 2)]:
        s = inside[t]
        if s.sum() == 1:
            i = int(np.argmax(s))
            a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]
            more.append((a, cut(a, b), cut(a, c)))
        else:
            i = int(np.argmin(s))
            a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]
            p, q = cut(a, b), cut(a, c)
            more += [(p, b, c), (p, c, q)]
    if more:
        keep.append(np.array(more))
    faces = np.concatenate(keep)
    out = []
    pairs = np.array([(a, b) for a, b, _ in new_from], int).reshape(-1, 2)
    ts = np.array([t for _, _, t in new_from])
    used, inverse = np.unique(faces, return_inverse=True)
    for values in [v] + carried:
        if len(pairs):
            shape = (-1,) + (1,) * (values.ndim - 1)
            values = np.concatenate([values, values[pairs[:, 0]] * (1 - ts).reshape(shape) + values[pairs[:, 1]] * ts.reshape(shape)])
        out.append(values[used])
    return out[0], inverse.reshape(-1, 3), out[1:]


def rims(f):
    """The open edges of a mesh as loops of vertex numbers, in the direction that keeps the mesh on the left."""
    f = np.asarray(f)
    sides = [(f[:, 0], f[:, 1]), (f[:, 1], f[:, 2])]
    if f.shape[1] == 3:
        sides.append((f[:, 2], f[:, 0]))
    else:
        quad = f[:, 3] >= 0
        sides += [(f[quad, 2], f[quad, 3]), (f[quad, 3], f[quad, 0]), (f[~quad, 2], f[~quad, 0])]
    edges = {}
    for a, b in sides:
        for x, y in zip(a.tolist(), b.tolist()):
            edges[(x, y)] = True
    following = {a: b for a, b in edges if (b, a) not in edges}
    loops = []
    while following:
        start, now = next(iter(following.items()))
        del following[start]
        loop = [start]
        while now != start and now in following:
            loop.append(now)
            now = following.pop(now)
        loops.append((np.array(loop), now == start))
    return [l for l in loops if len(l[0]) > 3]


class Body:
    """A mesh that clothes are fitted to: ray casting, nearest points and the weights there."""

    def __init__(self, v, f, w):
        self.v, self.f, self.w = v, np.asarray(f), w
        piece = Piece(v, f)
        self.n = piece.normals()
        polygons = [[i for i in face if i >= 0] for face in piece.f.tolist()]
        self.polygons = polygons
        self.tree = BVHTree.FromPolygons([Vector(p) for p in v], polygons)

    def nearest(self, p):
        """Nearest points on the body, the normals there and the weights there."""
        p = np.atleast_2d(p)
        spots, normals, weights = np.zeros_like(p), np.zeros_like(p), np.zeros((len(p), self.w.shape[1]))
        for i, q in enumerate(p):
            spot, normal, face, _ = self.tree.find_nearest(Vector(q))
            corners = self.polygons[face]
            d = 1 / np.maximum(np.linalg.norm(self.v[corners] - np.array(spot), axis=1), 1e-5) ** 2
            d /= d.sum()
            spots[i], weights[i] = spot, d @ self.w[corners]
            n = d @ self.n[corners]
            normals[i] = n / max(np.linalg.norm(n), 1e-9)
        return spots, normals, weights

    def outer(self, center, direction, reach=0.6):
        """How far the surface lies from a center in a direction, seen from outside, or None."""
        d = Vector(direction).normalized()
        hit = self.tree.ray_cast(Vector(center) + d * reach, -d, reach)
        return None if hit[0] is None else reach - hit[3]


def grid_faces(rows, columns, closed=False):
    """Quads between rows of vertices."""
    last = columns if closed else columns - 1
    r, c = np.meshgrid(np.arange(rows - 1), np.arange(last), indexing="ij")
    r, c = r.reshape(-1), c.reshape(-1)
    d = (c + 1) % columns
    return np.stack([r * columns + c, r * columns + d, (r + 1) * columns + d, (r + 1) * columns + c], 1)


def grid_uv(rows, columns, closed=False):
    last = columns if closed else columns - 1
    r, c = np.meshgrid(np.arange(rows - 1), np.arange(last), indexing="ij")
    r, c = r.reshape(-1).astype(float), c.reshape(-1).astype(float)
    u = lambda x: x / last
    w = lambda x: x / (rows - 1)
    return np.stack([np.stack([u(c), w(r)], 1), np.stack([u(c + 1), w(r)], 1), np.stack([u(c + 1), w(r + 1)], 1), np.stack([u(c), w(r + 1)], 1)], 1)


def catmull(points, count, closed=False):
    """A smooth curve through points, evenly spaced along its length."""
    p = np.asarray(points, float)
    if closed:
        q = np.concatenate([p[-1:], p, p[:2]])
    else:
        q = np.concatenate([2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]])
    fine = []
    for i in range(1, len(q) - 2):
        t = np.linspace(0, 1, 24, endpoint=False)[:, None]
        a, b, c, d = q[i - 1], q[i], q[i + 1], q[i + 2]
        fine.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    fine = np.concatenate(fine + ([p[:1]] if closed else [p[-1:]]))
    length = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))])
    want = np.linspace(0, length[-1], count + 1)[:-1] if closed else np.linspace(0, length[-1], count)
    return np.stack([np.interp(want, length, fine[:, k]) for k in range(p.shape[1])], 1)


def frames(path, up, closed=False):
    """Tangent, side and normal along a path. Up is one direction or one for each point."""
    path = np.asarray(path, float)
    if closed:
        t = unit(np.roll(path, -1, 0) - np.roll(path, 1, 0))
    else:
        t = np.gradient(path, axis=0)
        t = unit(t)
    up = np.broadcast_to(np.asarray(up, float), path.shape)
    side = unit(np.cross(t, up))
    return t, side, np.cross(side, t)


def carried_frames(path, up):
    """Frames that never flip, handed on from point to point."""
    path = np.asarray(path, float)
    t = unit(np.gradient(path, axis=0))
    n = np.asarray(up, float) - t[0] * (np.asarray(up, float) @ t[0])
    n = unit(n)
    normals = [n]
    for i in range(1, len(path)):
        n = normals[-1] - t[i] * (normals[-1] @ t[i])
        normals.append(unit(n))
    normals = np.stack(normals)
    return t, np.cross(t, normals), normals


def sweep(path, profile, up=(0, 1, 0), scale=None, closed=False, twist=None, caps=True, weights=None, carried=False, turns=None, **looks):
    """A profile (points in side and normal direction) drawn along a path."""
    path, profile = np.asarray(path, float), np.asarray(profile, float)
    rows, columns = len(path), len(profile)
    t, side, normal = carried_frames(path, up) if carried and not closed else frames(path, up, closed)
    scale = np.ones((rows, 2)) if scale is None else np.asarray(scale, float).reshape(rows, -1) * np.ones((1, 2))
    if twist is not None:
        c, s = np.cos(twist)[:, None], np.sin(twist)[:, None]
        side, normal = side * c + normal * s, normal * c - side * s
    v = path[:, None] + side[:, None] * profile[None, :, :1] * scale[:, None, :1] + normal[:, None] * profile[None, :, 1:2] * scale[:, None, 1:2]
    v = v.reshape(-1, 3)
    loop = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    around = np.linalg.norm(np.roll(profile, -1, 0) - profile, axis=1).sum()
    fit = np.stack([np.tile(np.arange(columns) / columns, rows), np.repeat(loop / max(loop[-1], 1e-9), columns)], 1)
    if closed:
        f = np.concatenate([grid_faces(rows, columns, True), np.stack([np.arange(columns) + (rows - 1) * columns, (np.arange(columns) + 1) % columns + (rows - 1) * columns, (np.arange(columns) + 1) % columns, np.arange(columns)], 1)])
        uv = np.concatenate([grid_uv(rows, columns, True), grid_uv(2, columns, True)])
    else:
        f, uv = grid_faces(rows, columns, True), grid_uv(rows, columns, True)
    uv = uv * (around, loop[-1])
    w = None if weights is None else np.repeat(weights, columns, 0)
    if caps and not closed:
        n = len(v)
        ends = np.stack([v[:columns].mean(0), v[-columns:].mean(0)])
        v = np.concatenate([v, ends])
        fit = np.concatenate([fit, [[0.5, 0], [0.5, 1]]])
        a = np.arange(columns)
        b = (a + 1) % columns
        f = np.concatenate([f, np.stack([np.full(columns, n), b, a, -np.ones(columns, int)], 1), np.stack([np.full(columns, n + 1), a + (rows - 1) * columns, b + (rows - 1) * columns, -np.ones(columns, int)], 1)])
        uv = np.concatenate([uv, np.zeros((2 * columns, 4, 2))])
        if w is not None:
            w = np.concatenate([w, w[:1], w[-1:]])
    piece = Piece(v, f, w, uv, fit, **looks)
    piece.along = np.repeat(t, columns, 0)
    if caps and not closed:
        piece.along = np.concatenate([piece.along, t[:1], t[-1:]])
    # The profile may run either way round, so the faces are turned outward here.
    ring = v[columns:2 * columns] if rows > 1 else v[:columns]
    normals = piece.normals()[columns:2 * columns]
    if ((ring - ring.mean(0)) * normals).sum() < 0:
        piece.flip()
    return piece


def circle(count=8, radius=1.0, flat=1.0, power=2.0):
    """A round profile; a power above two makes it boxier."""
    a = np.linspace(0, 2 * math.pi, count, endpoint=False)
    c, s = np.cos(a), np.sin(a)
    return np.stack([np.sign(c) * np.abs(c) ** (2 / power) * radius, np.sign(s) * np.abs(s) ** (2 / power) * radius * flat], 1)


def strap_profile(width, thickness, bevel=0.3):
    """The cut through a strap, lying on its underside."""
    w, b = width / 2, thickness * bevel
    return np.array([(-w, 0), (w, 0), (w, thickness - b), (w - b, thickness), (-w + b, thickness), (-w, thickness - b)])


def tube(path, radius, sides=8, up=(0, 1, 0), **more):
    radius = np.asarray(radius, float)
    scale = None
    base = radius
    if radius.ndim:
        base, scale = 1.0, radius
    return sweep(path, circle(sides, base), up, scale, carried=not more.get("closed", False), **more)


def lathe(profile, sides=16, axis=1, start=0.0, **looks):
    """A profile of (radius, height) turned around the Y axis (or another)."""
    p = np.asarray(profile, float)
    a = np.linspace(0, 2 * math.pi, sides, endpoint=False) + start
    v = np.stack([p[:, None, 0] * np.sin(a), np.broadcast_to(p[:, None, 1], (len(p), sides)), p[:, None, 0] * np.cos(a)], -1).reshape(-1, 3)
    f = grid_faces(len(p), sides, True)
    length = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    uv = grid_uv(len(p), sides, True)
    uv[..., 1] = np.interp(uv[..., 1] * (len(p) - 1), np.arange(len(p)), length)
    uv[..., 0] *= max(p[:, 0].max(), 1e-3) * 2 * math.pi
    fit = np.stack([np.tile(np.arange(sides) / sides, len(p)), np.repeat(length / max(length[-1], 1e-9), sides)], 1)
    piece = Piece(v, f, None, uv, fit, **looks)
    n = piece.normals()
    if (n * (v * (1, 0, 1))).sum() + (n[:, 1] * (v[:, 1] - v[:, 1].mean())).sum() < 0:
        piece.flip()
    if axis == 2:
        piece.v = piece.v[:, [0, 2, 1]] * (1, 1, 1)
        piece.flip()
    if axis == 0:
        piece.v = piece.v[:, [1, 0, 2]]
        piece.flip()
    return piece


def box(size, bevel=0.12, **looks):
    """A box with rounded edges, centered."""
    s = np.asarray(size, float) / 2
    b = min(s) * bevel * 2
    grid = [np.array([-x, -x + b, x - b, x]) for x in s]
    points, faces, lookup = [], [], {}

    def vertex(i, j, k):
        key = (i, j, k)
        if key not in lookup:
            p = np.array([grid[0][i], grid[1][j], grid[2][k]])
            inner = np.clip(p, -s + b, s - b)
            d = p - inner
            n = np.linalg.norm(d)
            if n > 1e-9:
                p = inner + d / n * b
            lookup[key] = len(points)
            points.append(p)
        return lookup[key]

    for axis in range(3):
        for end in (0, 3):
            for a in range(3):
                for c in range(3):
                    corners = []
                    for da, dc in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        ijk = [0, 0, 0]
                        ijk[axis] = end
                        ijk[(axis + 1) % 3] = a + da
                        ijk[(axis + 2) % 3] = c + dc
                        corners.append(vertex(*ijk))
                    faces.append(corners if end else corners[::-1])
    return Piece(points, faces, **looks)


def ball(radius=1.0, rings=6, sides=10, **looks):
    a = np.linspace(-math.pi / 2, math.pi / 2, rings + 1)
    return lathe(np.stack([np.cos(a) * radius, np.sin(a) * radius], 1), sides, **looks)


def blade(outline, thickness, edge, **looks):
    """A flat shape (points in x and y, either way round) with a ground edge: thick in its middle, thin all around."""
    o = np.asarray(outline, float)
    area = np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1])
    if area < 0:
        o = o[::-1]
    d = unit(np.roll(o, -1, 0) - o)
    n = np.stack([d[:, 1], -d[:, 0]], 1)
    corner = unit(n + np.roll(n, 1, 0))
    miter = edge / np.maximum((corner * n).sum(1), 0.35)
    inner = o - corner * miter[:, None]
    count = len(o)
    t = thickness / 2
    v = np.concatenate([np.c_[o, np.zeros(count)], np.c_[inner, np.full(count, t)], np.c_[inner, np.full(count, -t)]])
    a = np.arange(count)
    b = (a + 1) % count
    f = [np.stack([a, b, b + count, a + count], 1), np.stack([b, a, a + 2 * count, b + 2 * count], 1)]
    caps = [(int(i), int(j), int(k), -1) for i, j, k in triangulate(inner)]
    c = np.array(caps)
    front, back = c.copy(), c[:, [2, 1, 0, 3]].copy()
    front[:, :3] += count
    back[:, :3] += 2 * count
    piece = Piece(v, np.concatenate(f + [front, back]), **looks)
    piece.sharp = math.radians(12)
    return piece


def triangulate(polygon):
    from mathutils.geometry import tessellate_polygon
    tris = np.array(tessellate_polygon([[Vector((x, y, 0)) for x, y in polygon]]))
    p = np.asarray(polygon)
    a, b, c = p[tris[:, 0]], p[tris[:, 1]], p[tris[:, 2]]
    turned = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]) < 0
    tris[turned] = tris[turned][:, ::-1]
    return tris


def extrude(outline, depth, bevel=0.0, **looks):
    """A flat shape made thick, with straight sides and a small bevel in front and behind."""
    o = np.asarray(outline, float)
    if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
        o = o[::-1]
    d = unit(np.roll(o, -1, 0) - o)
    n = np.stack([d[:, 1], -d[:, 0]], 1)
    corner = unit(n + np.roll(n, 1, 0))
    miter = bevel / np.maximum((corner * n).sum(1), 0.35)
    inner = o - corner * miter[:, None]
    count, t = len(o), depth / 2
    rows = [np.c_[inner, np.full(count, t)], np.c_[o, np.full(count, t - bevel)], np.c_[o, np.full(count, -t + bevel)], np.c_[inner, np.full(count, -t)]]
    a = np.arange(count)
    b = (a + 1) % count
    f = [np.stack([a + r * count, a + (r + 1) * count, b + (r + 1) * count, b + r * count], 1) for r in range(3)]
    tris = triangulate(inner)
    tris = np.c_[tris, -np.ones(len(tris), int)]
    back = tris[:, [2, 1, 0, 3]].copy()
    back[:, :3] += 3 * count
    piece = Piece(np.concatenate(rows), np.concatenate(f + [tris, back]), **looks)
    piece.sharp = math.radians(35)
    return piece


def polygon_field(points, x, y):
    """Signed distance to a polygon in the plane, negative inside."""
    p = np.asarray(points, float)
    q = np.stack([x, y], 1)
    best = np.full(len(q), 1e9)
    inside = np.zeros(len(q), bool)
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        e, w = b - a, q - a
        t = np.clip((w @ e) / max(e @ e, 1e-12), 0, 1)
        best = np.minimum(best, np.linalg.norm(w - t[:, None] * e, axis=1))
        crosses = (a[1] > q[:, 1]) != (b[1] > q[:, 1])
        with np.errstate(divide="ignore", invalid="ignore"):
            inside ^= crosses & (q[:, 0] < (b[0] - a[0]) * (q[:, 1] - a[1]) / (b[1] - a[1]) + a[0])
    return np.where(inside, -best, best)
