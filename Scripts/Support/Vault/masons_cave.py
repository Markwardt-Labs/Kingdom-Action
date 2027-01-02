"""The hollow in the mountain that the masons cut: one field of distances to the open air, for rock without any joint or hole.

Distances are negative in the open. The rock that is seen is the surface of the field with crags added to it, the collision the same
field without them, a little narrower where timber stands along the walls. Floors are flat and exact.
"""
from masons_layout import *
from vault_kit import *

CELL, SOLID_CELL = 0.35, 0.8


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def facets(p, seed=0):
    """-1 to 1: every cell of the noise is one plane, each at its own height and with its own tilt."""
    i = np.floor(p).astype(np.int64)
    best, height = np.full(len(p), 1e9), np.zeros(len(p))
    for off in np.stack(np.meshgrid(*[[-1, 0, 1]] * 3, indexing="ij"), -1).reshape(-1, 3):
        c = i + off
        h = c[:, 0] * 374761393 + c[:, 1] * 668265263 + c[:, 2] * 1440662683 + seed * 1274126177
        h = (h ^ (h >> 13)) * 1274126177
        h = h ^ (h >> 16)
        bits = np.stack([(h >> k) & 0x3F for k in (0, 6, 12, 18, 24, 30, 36)], 1) / 63.0
        away = p - c - bits[:, :3]
        d = (away ** 2).sum(1)
        closer = d < best
        best = np.where(closer, d, best)
        height = np.where(closer, (bits[:, 3] - 0.5) * 0.7 + ((bits[:, 4:] - 0.5) * 1.7 * away).sum(1), height)
    return np.clip(height, -1, 1)


class Tunnel:
    """A way along points (x, floor, z), w wide and h high."""

    def __init__(self, points, w, h, corner=0.8, rough=1.0, inset=0.3, drop=0.0, floor=True, name=""):
        self.p = np.array(points, float)
        self.w, self.h, self.corner, self.rough, self.inset, self.drop, self.floor, self.name = w, h, corner, rough, inset, drop, floor, name

    def box(self):
        r = self.w / 2 + 1
        return self.p.min(0) - [r, 1.5, r], self.p.max(0) + [r, self.h + 1.5, r]

    def at(self, q, solid=False):
        best, above = np.full(len(q), 1e9), np.zeros(len(q))
        half, high = self.w / 2, self.h
        if solid:
            half, high = half - self.inset, high - self.inset * 0.5
        for a, b in zip(self.p[:-1], self.p[1:]):
            d = (b - a)[[0, 2]]
            t = np.clip(((q[:, [0, 2]] - a[[0, 2]]) @ d) / (d @ d), 0, 1)
            side = np.hypot(q[:, 0] - a[0] - t * d[0], q[:, 2] - a[2] - t * d[1])
            v = q[:, 1] - (a[1] + t * (b[1] - a[1])) + self.drop + (0.4 if solid else 0.0)
            e = _tube(side, v, half, high, self.corner)
            near = e < best
            best, above = np.where(near, e, best), np.where(near, v, above)
        return best, above

    def ground(self):
        """The floor as closed prisms, a little into the rock at both sides."""
        out = []
        p = self.p
        t = np.gradient(p[:, [0, 2]], axis=0) if len(p) > 2 else np.repeat((p[1:] - p[:1])[:, [0, 2]], 2, 0)
        for i in range(1, len(p) - 1):
            a, b = p[i, [0, 2]] - p[i - 1, [0, 2]], p[i + 1, [0, 2]] - p[i, [0, 2]]
            t[i] = a / np.linalg.norm(a) + b / np.linalg.norm(b)
        t /= np.linalg.norm(t, axis=1, keepdims=True)
        n = np.stack([t[:, 1], -t[:, 0]], 1) * (self.w / 2 + 0.7)
        for i in range(len(p) - 1):
            c = [p[i, [0, 2]] - n[i], p[i, [0, 2]] + n[i], p[i + 1, [0, 2]] + n[i + 1], p[i + 1, [0, 2]] - n[i + 1]]
            y = [p[i, 1], p[i, 1], p[i + 1, 1], p[i + 1, 1]]
            out.append(prism(c, y, [k - 1.2 for k in y]))
        return out


class Room:
    """A cave with an upright wall all around: middle, half sizes, height."""

    def __init__(self, x, y, z, hx, hz, h, corner=2.2, top=1.6, rough=1.0, inset=0.3, drop=0.0, floor=True, name=""):
        self.x, self.y, self.z, self.hx, self.hz, self.h = x, y, z, hx, hz, h
        self.corner, self.top, self.rough, self.inset, self.drop, self.floor, self.name = corner, top, rough, inset, drop, floor, name

    def box(self):
        return np.array([self.x - self.hx - 1.5, self.y - 1.5, self.z - self.hz - 1.5]), np.array([self.x + self.hx + 1.5, self.y + self.h + 1.5, self.z + self.hz + 1.5])

    def at(self, q, solid=False):
        i = self.inset if solid else 0.0
        a, b = np.abs(q[:, 0] - self.x) - self.hx + i + self.corner, np.abs(q[:, 2] - self.z) - self.hz + i + self.corner
        side = np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - self.corner
        v = q[:, 1] - self.y + self.drop + (0.4 if solid else 0.0)
        return _tube(side + 50.0, v, 50.0, self.h - i * 0.5, self.top), v

    def ground(self):
        return [box(self.x - self.hx - 0.4, self.x + self.hx + 0.4, self.y - 1.2, self.y, self.z - self.hz - 0.4, self.z + self.hz + 0.4)]


def _tube(side, v, half, high, r):
    """Distance to an upright cross section with rounded upper corners and a flat floor at v 0."""
    a, b = side - half + r, v - high + r
    body = np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r
    return np.maximum(body, -v)


class Cave:
    def __init__(self, seed=1, amp=0.62):
        self.open, self.pillars, self.blocks, self.seed, self.amp = [], [], [], seed, amp
        self.extra = None           # (points, distance) -> distance: what else is open or solid, such as the face of the mountain

    def tunnel(self, *a, **k):
        self.open.append(Tunnel(*a, **k))
        return self.open[-1]

    def room(self, *a, **k):
        self.open.append(Room(*a, **k))
        return self.open[-1]

    def pillar(self, x, z, half, y0, y1, whole=True):
        """Rock left standing: whole up to the roof, or ending at y1."""
        self.pillars.append((x, z, half, y0, y1, whole))

    def block(self, x0, x1, y0, y1, z0, z1):
        """A bench of rock with sharp edges."""
        self.blocks.append((x0, x1, y0, y1, z0, z1))

    def field(self, q, solid=False):
        """Distance to the rock, height over the floor and how rough the rock is there."""
        d, above, rough = np.full(len(q), 1e3), np.zeros(len(q)), np.zeros(len(q))
        for o in self.open:
            lo, hi = o.box()
            use = np.flatnonzero(np.all((q > lo - 1.0) & (q < hi + 1.0), axis=1))
            if not len(use):
                continue
            e, v = o.at(q[use], solid)
            near = e < d[use]
            i = use[near]
            d[i], above[i], rough[i] = e[near], v[near], o.rough
        for x, z, half, y0, y1, whole in self.pillars:
            grow = 0.15 if solid else 0.0
            r = 0.5
            a, b = np.abs(q[:, 0] - x) - half - grow + r, np.abs(q[:, 2] - z) - half - grow + r
            e = np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r
            if whole:
                e = e - 0.55 * np.clip((q[:, 1] - (y1 - 1.6)) / 1.6, 0, 1) ** 2
            else:
                e = np.maximum(e, q[:, 1] - y1)
            e = np.where((q[:, 1] > y0 - 2) & (q[:, 1] < y1 + 2), e, 1e3)
            d = np.maximum(d, -e)
        for x0, x1, y0, y1, z0, z1 in self.blocks:
            y, front = y1 - (0.4 if solid else 0.0), z0 + (0.4 if solid else 0.0)
            e = np.stack([x0 - q[:, 0], q[:, 0] - x1, y0 - q[:, 1], q[:, 1] - y, front - q[:, 2], q[:, 2] - z1], 1).max(1)
            face = -e > d
            d = np.where(face, -e, d)
            above = np.where((q[:, 0] > x0) & (q[:, 0] < x1) & (q[:, 2] > z0 - 0.7) & (q[:, 2] < z1) & (q[:, 1] < y1 + 1.2), np.maximum(q[:, 1] - y1, 0) * (q[:, 2] > z0), above)
        if self.extra:
            d, above, rough = self.extra(q, d, above, rough, solid)
        return d, above, rough

    def crags(self, q):
        """-0.35 (into the way) to 1 (into the rock): planes of split stone, large ones with smaller ones broken out of them."""
        p = q / 2.3
        w = p + fbm(p * 0.9, 2, self.seed + 3)[:, None] * 0.25
        h = 0.60 * facets(w * [1.0, 1.25, 1.0], self.seed) + 0.13 * facets(q / 1.05 + 5.1, self.seed + 11) + 0.45 * fbm(q / 6.5, 3, self.seed + 7)
        return np.clip(h * 0.85 + 0.33, -0.35, 1.0)

    def seen(self, q):
        d, above, rough = self.field(q)
        near = np.flatnonzero((np.abs(d) < 1.3) & (rough > 0))
        d[near] -= self.amp * rough[near] * smooth(0.05, 1.1, above[near]) * self.crags(q[near])
        return d

    def surface(self, cell=CELL, solid=False, where=None):
        """Triangles of the border between open and rock (dual contouring by the plain mean): vertices, faces looking into the open."""
        big = cell * 4
        value = (lambda q: self.field(q, True)[0]) if solid else self.seen
        margin = big * 0.87 * 1.35 + (0.0 if solid else self.amp + 0.1)
        keys = set()
        found = []
        for lo, hi in [o.box() for o in self.open] + ([self.window] if getattr(self, "window", None) else []):
            a, b = np.floor(lo / big).astype(int) - 1, np.ceil(hi / big).astype(int) + 1
            g = np.stack(np.meshgrid(*[np.arange(a[k], b[k]) for k in range(3)], indexing="ij"), -1).reshape(-1, 3)
            d = self.field((g + 0.5) * big, solid)[0]
            found.append(g[np.abs(d) < margin])
        coarse = np.unique(np.concatenate(found), axis=0)
        if where is not None:
            coarse = coarse[where((coarse + 0.5) * big, big)]
        off = np.stack(np.meshgrid(*[np.arange(4)] * 3, indexing="ij"), -1).reshape(-1, 3)
        cells_ = (coarse[:, None] * 4 + off[None]).reshape(-1, 3)
        S = 1 << 20
        code = lambda i: ((i[..., 0] + 200000) * S + (i[..., 1] + 200000)) * S + (i[..., 2] + 200000)
        cells_ = cells_[np.argsort(code(cells_))]
        ck = code(cells_)
        corner = np.stack(np.meshgrid([0, 1], [0, 1], [0, 1], indexing="ij"), -1).reshape(-1, 3)
        pts, inverse = np.unique(code(cells_[:, None] + corner[None]).reshape(-1), return_inverse=True)
        lattice = np.stack([pts // S // S, pts // S % S, pts % S], 1) - 200000
        val = np.concatenate([value(part * cell) for part in np.array_split(lattice, max(1, len(lattice) // 200000))])
        val = np.where(np.abs(val) < 1e-6, 1e-6, val)
        v8 = val[inverse.reshape(-1, 8)]
        active = (v8.min(1) < 0) & (v8.max(1) > 0)
        cells_, ck, v8 = cells_[active], ck[active], v8[active]
        total, count = np.zeros((len(cells_), 3)), np.zeros(len(cells_))
        for i in range(8):
            for k in range(3):
                if corner[i, k]:
                    continue
                j = i + (4, 2, 1)[k]
                cut = (v8[:, i] < 0) != (v8[:, j] < 0)
                t = v8[cut, i] / (v8[cut, i] - v8[cut, j])
                total[cut] += corner[i] + (corner[j] - corner[i]) * t[:, None]
                count[cut] += 1
        vert = (cells_ + total / count[:, None]) * cell
        faces = []
        lost = 0
        look = lambda i: np.searchsorted(ck, code(i))
        for k in range(3):
            a = np.zeros(3, int)
            a[k] = 1
            m = np.searchsorted(pts, code(lattice + a))
            has = (m < len(pts)) & (pts[np.minimum(m, len(pts) - 1)] == code(lattice + a))
            cut = has & ((val < 0) != (val[np.minimum(m, len(pts) - 1)] < 0))
            e = lattice[cut]
            inside = val[cut] < 0
            u, w = np.zeros(3, int), np.zeros(3, int)
            u[(k + 1) % 3], w[(k + 2) % 3] = 1, 1
            quad = np.stack([look(e - u - w), look(e - w), look(e), look(e - u)], 1)
            ok = quad.max(1) < len(ck)
            want = np.stack([code(e - u - w), code(e - w), code(e), code(e - u)], 1)
            ok &= (ck[np.minimum(quad, len(ck) - 1)] == want).all(1)
            lost += int((~ok).sum())
            quad, inside = quad[ok], inside[ok]
            quad = np.where(inside[:, None], quad[:, ::-1], quad)      # open on the lower side: look that way
            # the shorter diagonal
            p = vert[quad]
            short = np.linalg.norm(p[:, 0] - p[:, 2], axis=1) <= np.linalg.norm(p[:, 1] - p[:, 3], axis=1)
            faces += [np.where(short[:, None], quad[:, [0, 1, 2]], quad[:, [0, 1, 3]]), np.where(short[:, None], quad[:, [0, 2, 3]], quad[:, [1, 2, 3]])]
        del keys
        if lost and where is None:
            print("  field:", lost, "faces lost at the rim")
        return vert, np.concatenate(faces)


def tiles(m, size=12.0):
    """Cuts a large mesh into blocks, so that what is not seen is not drawn."""
    if not len(m.f):
        return []
    c = m.v[m.f].mean(1)
    _, which = np.unique(np.floor(c / size).astype(int), axis=0, return_inverse=True)
    which = which.reshape(-1)
    out = []
    for k in range(which.max() + 1):
        part = Mesh(m.v, m.f[which == k], m.n, m.uv, m.c)
        out.append(drop_unused(part))
    return out


def painted(cave, v, f, smooth_angle=33.0):
    """Turns the bare surface into rock: hard edges, wear on what stands out, a tone per crag. Returns floors and walls."""
    m = harden(Mesh(v, f), smooth_angle)
    q = m.v.astype(float)
    value, d1, d2 = cells((q / 1.9 + fbm(q / 1.9 * 0.9, 2, cave.seed + 3)[:, None] * 0.35) * [1.0, 1.3, 1.0], cave.seed)
    m.c[:, 3] = np.clip(0.5 + 0.42 * value, 0, 1)
    d, above, _ = cave.field(q)
    m.c[:, 1] = np.clip(0.45 + d * 1.1, 0, 1)
    t = m.v[m.f]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    level = (n[:, 1] > 0.80) & (above[m.f].max(1) < 0.14)
    out = []
    for name, use in (("MasonFloor", level), ("Hewn", ~level)):
        part = Mesh(m.v, m.f[use], m.n, m.uv, m.c)
        out.append((name, drop_unused(part)))
    return out


def solid_rock(cave, where):
    """The collision of the rock: coarse, with flat parts joined."""
    import bmesh
    import bpy
    v, f = cave.surface(SOLID_CELL, True)
    f = f[where(v[f].mean(1))]
    m = drop_unused(Mesh(v, f, np.zeros_like(v)))
    data = bpy.data.meshes.new("Solid")
    data.from_pydata(m.v.astype(float).tolist(), [], m.f.tolist())
    b = bmesh.new()
    b.from_mesh(data)
    bmesh.ops.dissolve_limit(b, angle_limit=math.radians(4.0), verts=b.verts, edges=b.edges)
    bmesh.ops.triangulate(b, faces=b.faces)
    b.to_mesh(data)
    b.free()
    v = np.array([p.co[:] for p in data.vertices], np.float32)
    f = np.array([p.vertices[:] for p in data.polygons], np.int64)
    bpy.data.meshes.remove(data)
    return Mesh(v, f)
