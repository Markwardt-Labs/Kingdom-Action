"""What grows close on the ground: the cards every kind is made of, and where each single plant stands.

The plants are written as points (see Area.sow in vault_core.py), and the game draws them as multimeshes of the kinds."""
import math

import numpy as np

from vault_core import Mesh, rng

# The cells of Plants.png: columns, rows, and which cells (column, row) belong to what.
GRID = (3, 2)
TURF, OTHER_TURF, ARCH, PLUME, HEATHER, FERN = (0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)


def fan(cells, count, wide, high, own, lean=0.0, spread=0.0, bends=1):
    """Cards that stand crossed on the origin. Vertex color: R how far up, G how much of its color it takes from the ground, B how freely it moves."""
    v, uv, c, n, f = [], [], [], [], []
    for k in range(count):
        yaw = k * math.pi / count + 0.4
        along = np.array([math.cos(yaw), 0, math.sin(yaw)])
        off = np.array([-along[2], 0, along[0]])
        side = 1 if k % 2 == 0 else -1
        column, row = cells[k % len(cells)]
        flip = k // len(cells) % 2
        first = len(v)
        for s in range(bends + 1):
            t = s / bends
            middle = off * (spread * (k - (count - 1) / 2) + side * lean * t * t) + [0, high * t * (1 - 0.18 * lean * t), 0]
            for e in (0, 1):
                v.append(middle + along * wide * (e - 0.5))
                uv.append(((column + (1 - e if flip else e)) / GRID[0], (row + 1 - t) / GRID[1]))
                c.append((t, own, t ** 1.4, 1))
                n.append(off * 0.3 * side + [0, 1, 0])
        for s in range(bends):
            q = first + s * 2
            f += [(q, q + 3, q + 1), (q, q + 2, q + 3)]
    n = np.array(n)
    return Mesh(np.array(v), np.array(f), n / np.linalg.norm(n, axis=1, keepdims=True), np.array(uv), np.array(c))


KINDS = {
    "Turf": fan([TURF, OTHER_TURF], 3, 0.52, 0.29, 1.0, spread=0.10),
    "Arch": fan([ARCH], 3, 0.86, 0.58, 0.55, lean=0.10, bends=2),
    "Plume": fan([PLUME], 3, 0.66, 0.80, 0.30, lean=0.08, bends=2),
    "Heather": fan([HEATHER], 3, 0.56, 0.50, 0.0, bends=1),
    "Fern": fan([FERN], 3, 0.84, 0.56, 0.0, lean=0.12, bends=2),
}


class Sheet:
    """A height field on an even grid, read the way its triangles lie."""

    def __init__(self, xs, zs, height):
        self.x, self.z, self.step = xs[0], zs[0], xs[1] - xs[0]
        self.h = height(*np.meshgrid(xs, zs))

    def read(self, x, z, values=None):
        """The value at places, and how it rises along X and Z."""
        h = self.h if values is None else values
        u, w = (np.asarray(x) - self.x) / self.step, (np.asarray(z) - self.z) / self.step
        i = np.clip(u.astype(int), 0, h.shape[1] - 2)
        k = np.clip(w.astype(int), 0, h.shape[0] - 2)
        u, w = u - i, w - k
        a, b, c, d = h[k, i], h[k, i + 1], h[k + 1, i], h[k + 1, i + 1]
        east = np.where(w >= u, d - c, b - a)
        south = np.where(w >= u, c - a, d - b)
        return a + u * east + w * south, east / self.step, south / self.step


class Stones:
    """Everything solid that stands on the ground, asked from above."""

    def __init__(self, meshes, height, lowest, highest):
        from mathutils.bvhtree import BVHTree
        vs, fs, o = [], [], 0
        for m in meshes:
            middle = m.v[m.f].mean(1)
            y = height(middle[:, 0], middle[:, 2])
            f = m.f[(middle[:, 0] > lowest[0]) & (middle[:, 0] < highest[0]) & (middle[:, 2] > lowest[1]) & (middle[:, 2] < highest[1]) & (np.abs(middle[:, 1] - y) < 3)]
            if len(f):
                used, index = np.unique(f, return_inverse=True)
                vs.append(m.v[used])
                fs.append(index.reshape(-1, 3) + o)
                o += len(used)
        self.tree = BVHTree.FromPolygons(np.concatenate(vs).tolist(), np.concatenate(fs).tolist(), all_triangles=True)

    def over(self, x, y, z, reach=1.7):
        """How high something stands out of the ground at a place, zero where nothing does."""
        found = self.tree.ray_cast((x, y + reach, z), (0, -1, 0), reach + 0.01)
        return 0.0 if found[0] is None else max(found[0].y - y, 0.005)

    def around(self, x, y, z, far):
        """The highest of what stands around a place."""
        return max(self.over(x + far * math.cos(t), y, z + far * math.sin(t)) for t in np.arange(8) * math.pi / 4)


def scatter(x0, x1, z0, z1, cell, seed):
    """One place in each cell of a grid, which leaves no bare patches as plain chance would, in no order."""
    r = rng(seed)
    x, z = np.meshgrid(np.arange(x0, x1, cell), np.arange(z0, z1, cell))
    p = np.stack([x.ravel(), z.ravel()], 1) + r.random((x.size, 2)) * cell
    r.shuffle(p)
    return p[:, 0], p[:, 1]
