"""Sculpts beasts out of simple volumes that flow into each other, skins them to their bones, and lays painted strokes over them.

Supports build.py and is not run directly. Runs inside Blender for its meshing. Same axes as human.py: Y up, the face looks along +Z.
"""
import math

import numpy as np

import act
import glb
import surface
from surface import Piece, lerp, unit


class Clay:
    """Volumes joined softly, each fastened to a bone. What is made on the left side (x above zero) appears on the right as well."""

    def __init__(self):
        self.volumes = []

    def add(self, distance, bone, blend, carve, both):
        self.volumes.append(dict(distance=distance, bone=bone, blend=blend, carve=carve, both=both))
        return self

    def ball(self, center, radii, bone=None, blend=0.04, turn=None, carve=False):
        """An ellipsoid. Turn is a rotation matrix. Bone is a name, or a function from points to weights."""
        center, radii = np.asarray(center, float), np.asarray(radii, float) * np.ones(3)

        def distance(p):
            q = p - center
            if turn is not None:
                q = q @ turn
            a = np.linalg.norm(q / radii, axis=1)
            b = np.linalg.norm(q / radii ** 2, axis=1)
            return np.where(b < 1e-6, -radii.min(), a * (a - 1) / np.maximum(b, 1e-6))

        return self.add(distance, bone, blend, carve, abs(center[0]) > 1e-6)

    def limb(self, a, b, ra, rb, bone=None, blend=0.04, carve=False):
        """A round cone from one place to another."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        way = b - a
        l2, rr = way @ way, ra - rb
        a2 = l2 - rr * rr

        def distance(p):
            q = p - a
            y = q @ way
            z = y - l2
            x2 = ((q * l2 - y[:, None] * way) ** 2).sum(1)
            y2, z2 = y * y * l2, z * z * l2
            k = np.sign(rr) * rr * rr * x2
            side = (np.sqrt(x2 * a2 / l2) + y * rr) / l2 - ra
            low = np.sqrt(x2 + y2) / l2 - ra
            high = np.sqrt(x2 + z2) / l2 - rb
            return np.where(np.sign(z) * a2 * z2 > k, high, np.where(np.sign(y) * a2 * y2 < k, low, side))

        return self.add(distance, bone, blend, carve, abs(a[0]) + abs(b[0]) > 1e-6)

    def distance(self, p):
        """How far points are from the surface, below zero inside."""
        p = np.asarray(p, float)
        half = p * (1, 1, 1)
        half[:, 0] = np.abs(half[:, 0])
        d = np.full(len(p), 1e3)
        for q in self.volumes:
            e = q["distance"](half)
            k = q["blend"]
            if q["carve"]:
                h = np.maximum(k - np.abs(-e - d), 0) / k
                d = np.maximum(d, -e) + h * h * k / 4
            else:
                h = np.maximum(k - np.abs(e - d), 0) / k
                d = np.minimum(d, e) - h * h * k / 4
        return d

    def normals(self, p, step=0.002):
        n = np.stack([self.distance(p + e) - self.distance(p - e) for e in np.eye(3) * step], 1)
        return unit(n)

    def snapped(self, p, rounds=3):
        """The nearest places on the surface, more or less."""
        p = np.asarray(p, float).copy()
        for _ in range(rounds):
            p -= self.normals(p, 0.004) * self.distance(p)[:, None]
        return p

    def struck(self, origins, directions, reach=0.6, rounds=40):
        """Where rays toward an origin first meet the surface, coming from outside."""
        far = np.full(len(origins), reach)
        for _ in range(rounds):
            far = np.maximum(far - self.distance(origins + directions * far[:, None]) * 0.8, 0)
        return origins + directions * far[:, None]

    def mesh(self, cell, low, high):
        """The surface as a fine mesh of quads. Low and high bound the left half."""
        import pyopenvdb
        coarse = 4
        low = np.array([0, low[1], low[2]], float)
        count = (np.ceil((np.asarray(high) - low) / cell / coarse).astype(int)) * coarse
        blocks = count // coarse
        where = lambda i, size: low + (i + 0.5) * size
        grid = np.stack(np.meshgrid(*[np.arange(n) for n in blocks], indexing="ij"), -1).reshape(-1, 3)
        rough = self.distance(where(grid, cell * coarse))
        values = np.repeat(np.repeat(np.repeat(rough.reshape(blocks), coarse, 0), coarse, 1), coarse, 2).astype(np.float32)
        near = grid[np.abs(rough) < cell * coarse * 1.5]
        inside = np.stack(np.meshgrid(*[np.arange(coarse)] * 3, indexing="ij"), -1).reshape(-1, 3)
        fine = (near[:, None] * coarse + inside[None]).reshape(-1, 3)
        for part in np.array_split(fine, max(len(fine) // 400000, 1)):
            values[part[:, 0], part[:, 1], part[:, 2]] = self.distance(where(part, cell))
        values = np.concatenate([values[::-1], values])
        volume = pyopenvdb.FloatGrid(background=1.0)
        volume.copyFromArray(values)
        points, quads = volume.convertToQuads(0.0)
        points = (np.asarray(points, float) + 0.5) * cell + (low - (count[0] * cell, 0, 0))
        piece = Piece(points, np.asarray(quads, int))
        if (piece.normals() * self.normals(points)).sum() < 0:
            piece.flip()
        return piece

    def weights(self, p, names, soft=0.03):
        """To which bones points belong: to those of the volumes that make up the surface there, without steps between them."""
        p = np.asarray(p, float)
        w = np.zeros((len(p), len(names)))
        for q in self.volumes:
            if q["bone"] is None:
                continue
            for mirror in (False, True) if q["both"] else (False,):
                spots = p * (-1, 1, 1) if mirror else p
                share = np.exp(-np.maximum(q["distance"](spots), -0.05) / soft)
                bone = q["bone"]
                if callable(bone):
                    for name, part in bone(spots).items():
                        w[:, names.index(other(name) if mirror else name)] += share * part
                else:
                    w[:, names.index(other(bone) if mirror else bone)] += share
        return w / np.maximum(w.sum(1, keepdims=True), 1e-12)


def other(name):
    """The same bone on the other side."""
    return name.replace("Left", "Right") if name.startswith("Left") else name.replace("Right", "Left")


def along(stops, axis=2):
    """Weights that pass from bone to bone along an axis. Stops are (place, bone), where a bone alone holds."""
    stops = sorted(stops)
    places = np.array([s[0] for s in stops])

    def share(p):
        out = {}
        for i, (_, bone) in enumerate(stops):
            t = np.interp(p[:, axis], places, np.eye(len(stops))[i])
            out[bone] = out.get(bone, 0) + t * t * (3 - 2 * t)
        total = sum(out.values())
        return {bone: x / total for bone, x in out.items()}

    return share


def spread(piece, rounds=8, amount=0.5):
    """Smooths the weights of a mesh over its neighbors."""
    e = np.unique(np.sort(piece.edges(), 1), axis=0)
    count = np.bincount(e.reshape(-1), minlength=len(piece.v))[:, None]
    for _ in range(rounds):
        total = np.zeros_like(piece.w)
        for column in np.flatnonzero(piece.w.any(0)):
            x = piece.w[:, column]
            total[:, column] = np.bincount(e[:, 0], x[e[:, 1]], len(x)) + np.bincount(e[:, 1], x[e[:, 0]], len(x))
        piece.w += (total / np.maximum(count, 1) - piece.w) * amount
    return piece


def reduced(piece, count):
    """The same surface with fewer triangles, alike on both sides."""
    import bake
    import bpy
    old = surface.Body(piece.v, piece.f, piece.w)
    o = bake.add_object("Reduced", piece.v, piece.f)
    m = o.modifiers.new("Fewer", "DECIMATE")
    m.ratio = count / (2 * len(piece.f))
    m.use_symmetry, m.symmetry_axis = True, "X"
    done = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = done.to_mesh()
    mesh.calc_loop_triangles()
    v = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", v)
    f = np.empty(len(mesh.loop_triangles) * 3, np.int32)
    mesh.loop_triangles.foreach_get("vertices", f)
    done.to_mesh_clear()
    bpy.data.objects.remove(o)
    v = v.reshape(-1, 3).astype(float)
    new = Piece(np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1), f.reshape(-1, 3))
    new.w = old.nearest(new.v)[2]
    return new


class Strokes:
    """Brush strokes that lie on a surface. Each is a line with a breadth at its beginning, its middle and its end."""

    def __init__(self):
        self.lines = []

    def add(self, points, start, middle, end, steps=14):
        c = surface.catmull(np.asarray(points, float), steps)
        s = np.linspace(0, 1, steps)
        width = np.where(s < 0.5, lerp(start, middle, np.sin(s * math.pi)), lerp(end, middle, np.sin(s * math.pi)))
        self.lines.append((c, width))
        return self

    def distance(self, p, reach=0.03):
        """How far points are from the edge of the nearest stroke, below zero within one."""
        out = np.full(len(p), reach)
        order = np.argsort(p[:, 2])
        z = p[order, 2]
        for c, width in self.lines:
            margin = reach + width.max()
            a, b = np.searchsorted(z, [c[:, 2].min() - margin, c[:, 2].max() + margin])
            near = order[a:b]
            q = p[near]
            ok = ((q > c.min(0) - margin) & (q < c.max(0) + margin)).all(1)
            near, q = near[ok], q[ok]
            if not len(near):
                continue
            best = np.full(len(q), reach)
            for i in range(len(c) - 1):
                e = c[i + 1] - c[i]
                t = np.clip((q - c[i]) @ e / max(e @ e, 1e-12), 0, 1)
                best = np.minimum(best, np.linalg.norm(q - c[i] - t[:, None] * e, axis=1) - lerp(width[i], width[i + 1], t))
            out[near] = np.minimum(out[near], best)
        return out


class Bones:
    """A skeleton of its own. At rest every bone is upright, so a pose is only the turn of each bone from there."""

    def __init__(self, table):
        """Table holds (name, parent, place), parents first; for names that begin with Left the right side is added."""
        self.names, self.parents, places = [], [], []
        for left in (False, True):
            for name, parent, place in table:
                sided = name.startswith("Left")
                if left and not sided:
                    continue
                for flip in (False, True) if left else (False,):
                    self.names.append(other(name) if flip else name)
                    parent_name = other(parent) if flip and parent.startswith("Left") else parent
                    self.parents.append(self.names.index(parent_name) if parent else -1)
                    places.append(np.asarray(place, float) * ((-1, 1, 1) if flip else (1, 1, 1)))
        self.rest = np.array(places)
        self.index = {n: i for i, n in enumerate(self.names)}
        self.hip_height = self.rest[0][1]

    def __getitem__(self, name):
        return self.rest[self.index[name]]

    def local_rest(self):
        return [(self.rest[i] - (self.rest[p] if p >= 0 else 0), np.eye(3)) for i, p in enumerate(self.parents)]

    def inverse_binds(self):
        m = np.tile(np.eye(4), (len(self.names), 1, 1))
        m[:, :3, 3] = -self.rest
        return m

    def only(self, name):
        return np.eye(len(self.names))[self.index[name]]


class Reel:
    """Clips of a beast. A pose is solved into the turn of every bone and the place of the hips."""

    def __init__(self, bones, solve, rate=30):
        self.bones, self.solve, self.rate, self.made = bones, solve, rate, []

    def add(self, name, length, pose):
        frames = int(round(length * self.rate)) + 1
        times = np.arange(frames) / self.rate
        turns, roots = [], []
        for time in times:
            D, root = self.solve(pose(time))
            turns.append(np.stack([D[i] if p < 0 else D[p].T @ D[i] for i, p in enumerate(self.bones.parents)]))
            roots.append(root / self.bones.hip_height)
        self.made.append((name, times, glb.matrices_to_quats(np.stack(turns)), np.stack(roots), None))
        return self

    def write(self, out):
        for name, times, turns, roots, _ in self.made:
            out.clip(name, times, turns, roots)


def two_bones(start, goal, pole, a, b):
    """Where the joint between two bones lies that reach from start to goal, bending toward the pole; and the goal they really reach."""
    way = goal - start
    far = np.linalg.norm(way)
    reach = np.clip(far, abs(a - b) * 1.02, (a + b) * 0.998)
    way = way / max(far, 1e-9)
    side = pole - way * (pole @ way)
    side = side / max(np.linalg.norm(side), 1e-9)
    x = (a * a - b * b + reach * reach) / (2 * reach)
    return start + way * x + side * math.sqrt(max(a * a - x * x, 0)), start + way * reach


def aimed(old, new, axis_old, axis_new):
    """The turn that takes one direction to another and keeps the axis of the joint."""
    return act.frame_map(old, axis_old, new, axis_new)
