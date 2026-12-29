"""The stonemason's kit: chunky beveled blocks, walls in courses, arches, moldings, columns, rubble, chains, rock.

Walls and moldings are built in a local frame (X along, Y up, +Z out of the wall) and put in place with `place`.
Blocks take their picture from single painted blocks of the texture WallBlocks, so chips and highlights sit on the real edges.
"""
from vault_core import *

# Painted blocks in WallBlocks.jpg, in pixels: left, top, right, bottom. Coordinates over 1024 wrap around.
_BLOCKS = np.array([
    (220, 6, 564, 192), (570, 6, 894, 192), (898, 6, 1238, 192),
    (56, 194, 408, 380), (413, 194, 757, 380), (761, 194, 1076, 380),
    (196, 382, 547, 554), (551, 382, 907, 554), (911, 382, 1216, 554),
    (40, 556, 412, 739), (414, 556, 752, 739), (755, 556, 1062, 739),
    (256, 741, 609, 917), (613, 741, 920, 917), (923, 741, 1276, 917)], np.float32) / 1024.0
# Bands of Trim.jpg: top, bottom (v), and how long one repeat is per unit of height.
TRIM = {
    "chain": (0.0, 255 / 1024, 1024 / 255), "knot": (255 / 1024, 490 / 1024, 1024 / 235),
    "roll": (490 / 1024, 712 / 1024, 1024 / 222), "rosette": (714 / 1024, 957 / 1024, 1024 / 243), "plain": (668 / 1024, 712 / 1024, 1024 / 44),
    "fillet": (936 / 1024, 1020 / 1024, 1024 / 84), "links": (45 / 1024, 212 / 1024, 1024 / 167), "gold": (463 / 1024, 487 / 1024, 1024 / 24)}


def place(mesh, x=0.0, y=0.0, z=0.0, yaw=0.0):
    return mesh.rot(yaw).move(x, y, z) if yaw else mesh.move(x, y, z)


def _unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


# ------------------------------------------------------------------------------------------------- blocks

def _pick(r, n):
    return r.integers(0, len(_BLOCKS), n)


# Faces of a box with corners (x, y, z) bits: index = x + 2y + 4z, counter clockwise from outside.
_FACES = np.array([(4, 5, 7, 6), (1, 0, 2, 3), (5, 1, 3, 7), (0, 4, 6, 2), (6, 7, 3, 2), (0, 1, 5, 4)])  # +Z -Z +X -X +Y -Y
FRONT, BACK, RIGHT, LEFT, TOP, BOTTOM = range(6)


def hexas(corners, bevel=0.06, seed=0, tone=None, skip=(), wear=0.5, uv="block", scale=4.0):
    """Many six-sided blocks at once: corners (N, 8, 3). Every face is inset by the bevel, edges are smooth chamfers."""
    c = np.asarray(corners, np.float32).reshape(-1, 8, 3)
    n = len(c)
    if not n:
        return None
    r = rng(seed)
    bevel = np.broadcast_to(np.asarray(bevel, np.float32), (n,))[:, None, None]
    keep = [f for f in range(6) if f not in skip]
    v = np.zeros((n, 6, 4, 3), np.float32)
    nor = np.zeros((n, 6, 4, 3), np.float32)
    tex = np.zeros((n, 6, 4, 2), np.float32)
    pick = _BLOCKS[_pick(r, (n * 6))].reshape(n, 6, 4)
    flip = r.random((n, 6)) < 0.5
    shift = r.random((n, 6, 2))
    for f in range(6):
        q = c[:, _FACES[f]]
        after, before = np.roll(q, -1, axis=1) - q, np.roll(q, 1, axis=1) - q
        la, lb = np.linalg.norm(after, axis=2, keepdims=True), np.linalg.norm(before, axis=2, keepdims=True)
        b = np.minimum(bevel, 0.4 * np.minimum(la, lb))
        v[:, f] = q + after / np.maximum(la, 1e-6) * b + before / np.maximum(lb, 1e-6) * b
        nor[:, f] = _unit(np.cross(after, before))
        w = (la[:, 0, 0] + la[:, 2, 0]) / 2
        h = (la[:, 1, 0] + la[:, 3, 0]) / 2
        if uv == "block":
            p = pick[:, f]
            turned = h > w * 1.15
            wide = np.where(turned, h, w)
            high = np.where(turned, w, h)
            # A narrow face shows only a part of a painted block, so that the paint is never squeezed.
            u0, u1, v0, v1 = p[:, 0], p[:, 2], p[:, 1], p[:, 3]
            want = np.clip(wide / np.maximum(high, 1e-3) / 1.9, 0.12, 1.0)
            u1 = u0 + (u1 - u0) * want
            tall = np.clip(1.9 / np.maximum(wide / np.maximum(high, 1e-3), 1e-3), 0.12, 1.0)
            v1 = v0 + (v1 - v0) * np.minimum(tall, 1.0)
            a = np.where(flip[:, f], u1, u0)
            e = np.where(flip[:, f], u0, u1)
            inset = np.clip(bevel[:, 0, 0] / np.maximum(wide, 1e-3), 0, 0.3) * 0.5
            a, e = a + (e - a) * inset, e - (e - a) * inset
            normal = np.stack([np.stack([a, v1], -1), np.stack([e, v1], -1), np.stack([e, v0], -1), np.stack([a, v0], -1)], 1)
            turn = np.stack([np.stack([a, v0], -1), np.stack([a, v1], -1), np.stack([e, v1], -1), np.stack([e, v0], -1)], 1)
            turn = turn[:, [1, 2, 3, 0]]
            tex[:, f] = np.where(turned[:, None, None], turn, normal)
        else:
            o = shift[:, f]
            along, down, none = w / scale, h / scale, np.zeros_like(w)
            tex[:, f] = o[:, None] + np.stack([np.stack([none, down], -1), np.stack([along, down], -1), np.stack([along, none], -1), np.stack([none, none], -1)], 1)
    where = np.zeros((6, 8), int) - 1
    for f in range(6):
        for k, corner in enumerate(_FACES[f]):
            where[f, corner] = f * 4 + k
    tris = []
    for f in keep:
        o = f * 4
        tris += [(o, o + 1, o + 2), (o, o + 2, o + 3)]
    pairs = {}
    for f in range(6):
        for k in range(4):
            a, b = _FACES[f][k], _FACES[f][(k + 1) % 4]
            pairs.setdefault((min(a, b), max(a, b)), []).append((f, a, b))
    for (f, a, b), (g, _, _) in pairs.values():
        if f in skip or g in skip:
            continue
        # The edge runs a to b on face f; on the outside of f lies g.
        tris += [(where[f, b], where[f, a], where[g, a]), (where[f, b], where[g, a], where[g, b])]
    for corner in range(8):
        fs = [f for f in range(6) if where[f, corner] >= 0]
        if any(f in skip for f in fs):
            continue
        a, b, d = (where[f, corner] for f in fs)
        axis = np.array([1 if corner & 1 else -1, 1 if corner & 2 else -1, 1 if corner & 4 else -1])
        normals = {0: (0, 0, 1), 1: (0, 0, -1), 2: (1, 0, 0), 3: (-1, 0, 0), 4: (0, 1, 0), 5: (0, -1, 0)}
        n0, n1, n2 = (np.array(normals[f]) for f in fs)
        tris.append((a, b, d) if np.dot(np.cross(n1 - n0, n2 - n0), axis) > 0 else (a, d, b))
    tris = np.array(tris)
    base = (np.arange(n) * 24)[:, None, None]
    faces = (tris[None] + base).reshape(-1, 3)
    # Mirrored corner orders would look inward: test one block and turn all.
    color = np.zeros((n, 24, 4), np.float32)
    color[..., 0] = 1
    color[..., 1] = wear
    color[..., 3] = (r.random(n) if tone is None else np.broadcast_to(tone, (n,)))[:, None]
    m = Mesh(v.reshape(-1, 3), faces, nor.reshape(-1, 3), tex.reshape(-1, 2), color.reshape(-1, 4))
    return drop_unused(m) if skip else m


def drop_unused(m):
    used = np.zeros(len(m.v), bool)
    used[m.f.ravel()] = True
    index = np.cumsum(used) - 1
    return Mesh(m.v[used], index[m.f], m.n[used], m.uv[used], m.c[used])


def cut(m, axis, at):
    """Cuts a mesh by the plane where the coordinate axis (0 x, 1 y, 2 z) is at: returns what is below and what is above.
    None stands for a side with nothing on it."""
    d = m.v[:, axis] - at
    out = []
    for sign in (-1, 1):
        s = d * sign
        inside = s[m.f] >= 0
        count = inside.sum(1)
        data = np.concatenate([m.v, m.n, m.uv, m.c], 1)
        rows, faces = [data], [m.f[count == 3]]
        base = len(data)
        for k in (1, 2):
            f, i = m.f[count == k], inside[count == k]
            if not len(f):
                continue
            lone = np.argmax(i if k == 1 else ~i, 1)               # the corner that is alone on its side
            a, b, c = (f[np.arange(len(f)), (lone + j) % 3] for j in range(3))
            tb, tc = (s[a] / (s[a] - s[b]))[:, None], (s[a] / (s[a] - s[c]))[:, None]
            rows += [data[a] + (data[b] - data[a]) * tb, data[a] + (data[c] - data[a]) * tc]
            p, q = base + np.arange(len(f)), base + len(f) + np.arange(len(f))
            faces += [np.stack([a, p, q], 1)] if k == 1 else [np.stack([p, b, c], 1), np.stack([p, c, q], 1)]
            base += 2 * len(f)
        r, f = np.concatenate(rows), np.concatenate(faces)
        out.append(drop_unused(Mesh(r[:, :3], f, r[:, 3:6], r[:, 6:8], r[:, 8:])) if len(f) else None)
    return out


def corners_of(x0, x1, y0, y1, z0, z1, r=None, jitter=0.0):
    c = np.array([[x1 if i & 1 else x0, y1 if i & 2 else y0, z1 if i & 4 else z0] for i in range(8)], np.float32)
    if r is not None and jitter:
        c += r.uniform(-jitter, jitter, (8, 3)).astype(np.float32)
    return c


def stone(x0, x1, y0, y1, z0, z1, bevel=0.07, jitter=0.0, seed=0, **kw):
    r = rng(seed)
    return hexas(corners_of(x0, x1, y0, y1, z0, z1, r, jitter)[None], bevel, seed, **kw)


def clip(poly, point, normal):
    """The part of a convex polygon on the side the normal points to."""
    out = []
    d = [(p[0] - point[0]) * normal[0] + (p[1] - point[1]) * normal[1] for p in poly]
    for i in range(len(poly)):
        j = (i + 1) % len(poly)
        if d[i] >= 0:
            out.append(poly[i])
        if (d[i] > 0) != (d[j] > 0) and abs(d[i] - d[j]) > 1e-9:
            t = d[i] / (d[i] - d[j])
            out.append((poly[i][0] + t * (poly[j][0] - poly[i][0]), poly[i][1] + t * (poly[j][1] - poly[i][1])))
    clean = []
    for p in out:
        if not clean or abs(p[0] - clean[-1][0]) + abs(p[1] - clean[-1][1]) > 1e-4:
            clean.append(p)
    if len(clean) > 1 and abs(clean[0][0] - clean[-1][0]) + abs(clean[0][1] - clean[-1][1]) < 1e-4:
        clean.pop()
    return clean if len(clean) > 2 else []


def area2(poly):
    return abs(signed_area(poly)) if len(poly) > 2 else 0.0


class Plates:
    """Collects flat convex stones that lie in the local XY plane and look along +Z (walls, floors, panels)."""

    def __init__(self, seed=0):
        self.r = rng(seed)
        self.v, self.n, self.uv, self.c, self.f = [], [], [], [], []
        self.count = 0

    def add(self, poly, z=0.0, depth=0.3, bevel=0.05, tone=None, wear=0.5, uv="block", scale=4.0, tilt=0.0):
        k = len(poly)
        if k < 3 or area2(poly) < 0.004:
            return
        p = np.array(poly, np.float32)
        if signed_area(poly) < 0:
            p = p[::-1]
        r = self.r
        nxt = np.roll(p, -1, 0) - p
        length = np.linalg.norm(nxt, axis=1)
        keep = length > 1e-4
        p, k = p[keep], int(keep.sum())
        if k < 3:
            return
        nxt = np.roll(p, -1, 0) - p
        nxt /= np.linalg.norm(nxt, axis=1, keepdims=True)
        inward = np.stack([-nxt[:, 1], nxt[:, 0]], 1)
        before = np.roll(inward, 1, 0)
        diagonal = (inward + before) / np.maximum(1 + (inward * before).sum(1, keepdims=True), 0.35)
        lo, hi = p.min(0), p.max(0)
        size = hi - lo
        b = min(bevel, 0.3 * float(size.min()))
        q = p + diagonal * b
        out = -_unit(inward + before)
        front = np.concatenate([q, np.full((k, 1), z)], 1)
        if tilt:
            front[:, 2] += ((p - (lo + hi) / 2) @ r.uniform(-tilt, tilt, 2)) / max(float(size.max()), 0.1)
        edge = np.concatenate([p, np.full((k, 1), z - b * 0.9)], 1)
        back = np.concatenate([p, np.full((k, 1), z - depth)], 1)
        nf = np.concatenate([out * 0.12, np.ones((k, 1))], 1)
        ne = np.concatenate([out, np.full((k, 1), 0.45)], 1)
        nb = np.concatenate([out, np.zeros((k, 1))], 1)
        if uv == "block":
            rect = _BLOCKS[r.integers(0, len(_BLOCKS))]
            turned = size[1] > size[0] * 1.15
            w, h = (size[1], size[0]) if turned else (size[0], size[1])
            du = (rect[2] - rect[0]) * min(max(w / h / 1.9, 0.15), 1.0)
            dv = (rect[3] - rect[1]) * min(max(1.9 * h / w, 0.15), 1.0)
            u0 = rect[0] + (rect[2] - rect[0] - du) * r.random()
            v0 = rect[1] + (rect[3] - rect[1] - dv) * r.random()
            s = (p - lo) / np.maximum(size, 1e-4)
            sq = (q - lo) / np.maximum(size, 1e-4)
            if turned:
                s, sq = s[:, ::-1], sq[:, ::-1]
            if r.random() < 0.5:
                s, sq = s * [-1, 1] + [1, 0], sq * [-1, 1] + [1, 0]
            uo = np.stack([u0 + s[:, 0] * du, v0 + (1 - s[:, 1]) * dv], 1)
            ui = np.stack([u0 + sq[:, 0] * du, v0 + (1 - sq[:, 1]) * dv], 1)
        else:
            o = r.random(2)
            uo = o + p * [1, -1] / scale
            ui = o + q * [1, -1] / scale
        color = np.zeros((3 * k, 4), np.float32)
        color[:, 0] = 1
        color[:k, 1] = wear * 0.5
        color[k:2 * k, 1] = wear
        color[:, 3] = r.random() if tone is None else tone
        o = self.count
        i = np.arange(k)
        j = (i + 1) % k
        fan = np.stack([np.zeros(k - 2, int), np.arange(1, k - 1), np.arange(2, k)], 1)
        ring = lambda a, b: np.concatenate([np.stack([a + i, b + i, b + j], 1), np.stack([a + i, b + j, a + j], 1)])
        self.f += [fan + o, ring(0, k) + o, ring(k, 2 * k) + o]
        self.v.append(np.concatenate([front, edge, back]))
        self.n.append(_unit(np.concatenate([nf, ne, nb])))
        self.uv.append(np.concatenate([ui, uo, uo + 0.01]))
        self.c.append(color)
        self.count += 3 * k

    def rect(self, x0, x1, y0, y1, **kw):
        self.add([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], **kw)

    def mesh(self):
        if not self.v:
            return None
        return Mesh(np.concatenate(self.v), np.concatenate(self.f), np.concatenate(self.n), np.concatenate(self.uv), np.concatenate(self.c))


class Hole:
    """Opening in a wall: from the base up to the spring line w wide, over it a half circle (arch) or nothing (rect)."""

    def __init__(self, x, w, spring, base=0.0, arch=True, margin=0.25, rise=None):
        self.x, self.w, self.spring, self.base, self.arch, self.margin = x, w, spring, base, arch, margin
        self.rise = (w / 2 if rise is None else rise) if arch else 0.0

    @property
    def top(self):
        return self.spring + self.rise


def _minus(poly, hole):
    """Convex pieces of a block that remain beside a hole."""
    r = hole.w / 2 + hole.margin
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    ry = hole.rise + hole.margin
    top = hole.spring + ry
    base = hole.base - (0 if hole.base <= 0.001 else hole.margin)
    if x1 <= hole.x - r or x0 >= hole.x + r or y0 >= top or y1 <= base:
        return [poly]
    out = []
    if y0 < base:
        out.append(clip(poly, (0, base), (0, -1)))
        poly = clip(poly, (0, base), (0, 1))
    if not hole.arch:
        if y1 > top:
            out.append(clip(poly, (0, top), (0, 1)))
            poly = clip(poly, (0, top), (0, -1))
        out += [clip(poly, (hole.x - r, 0), (-1, 0)), clip(poly, (hole.x + r, 0), (1, 0))]
        return [p for p in out if area2(p) > 0.01]
    for side in (-1, 1):
        half = clip(poly, (hole.x, 0), (side, 0))
        if not half:
            continue
        best = clip(half, (hole.x + side * r, 0), (side, 0))
        for a in np.linspace(5, 90, 18):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            piece = clip(half, (hole.x + side * r * c, hole.spring + ry * s), (side * c / r, s / ry))
            if area2(piece) > area2(best):
                best = piece
        if area2(best) > 0.01:
            out.append(best)
    return [p for p in out if p]


def wall(x0, x1, y0, y1, seed=0, course=0.86, width=(1.15, 2.1), holes=(), rough=0.035, bevel=0.055, depth=0.3, missing=0.0, broken=None, tone=(0.0, 1.0), back=True, inside=None, material="WallBlocks"):
    """Coursed masonry over a rectangle. Returns [("WallBlocks", mesh)] in the local frame of the wall.
    broken(x, y) -> 0..1 is the chance that a stone has fallen out there."""
    r = rng(seed)
    plates, scars = Plates(seed + 1), Plates(seed + 2)
    rows = max(1, int(round((y1 - y0) / course)))
    hs = r.uniform(0.86, 1.14, rows)
    ys = y0 + np.concatenate([[0], np.cumsum(hs / hs.sum())]) * (y1 - y0)
    last = []
    for i in range(rows):
        x = x0
        joints = []
        first = True
        while x < x1 - 1e-6:
            w = r.uniform(*width) * (r.uniform(0.35, 0.8) if first else 1.0)
            first = False
            for _ in range(6):
                if all(abs(x + w - j) > 0.22 for j in last):
                    break
                w += 0.17
            if x1 - (x + w) < width[0] * 0.45:
                w = x1 - x
            block = [(x, ys[i]), (x + w, ys[i]), (x + w, ys[i + 1]), (x, ys[i + 1])]
            joints.append(x + w)
            cx, cy = x + w / 2, (ys[i] + ys[i + 1]) / 2
            x += w
            if inside and not any(inside(*q) for q in block + [(cx, cy)]):
                continue
            chance = missing + (broken(cx, cy) if broken else 0.0)
            gone = r.random() < chance
            pieces = [block]
            for h in holes:
                pieces = [q for p in pieces for q in _minus(p, h)]
            for p in pieces:
                z = r.uniform(-rough, rough)
                t = r.uniform(*tone)
                if gone:
                    if r.random() < 0.5:
                        plates.add(p, z=-depth * 0.72, depth=0.05, bevel=bevel, tone=t * 0.6, wear=0.1)
                    continue
                if r.random() < 0.16:   # a corner has broken off
                    k = int(r.integers(0, len(p)))
                    size = r.uniform(0.12, 0.34)
                    a = r.uniform(0.5, 1.07)
                    mid = np.mean(p, 0)
                    d = np.array([math.copysign(math.cos(a), mid[0] - p[k][0]), math.copysign(math.sin(a), mid[1] - p[k][1])])
                    q = clip(p, (p[k][0] + d[0] * size, p[k][1] + d[1] * size), d)
                    if q:
                        scars.add(p, z=z - 0.09, depth=0.05, bevel=0.03, tone=t * 0.7, wear=0.2)
                        p = q
                plates.add(p, z=z, depth=depth, bevel=bevel, tone=t, tilt=0.03)
        last = joints
    out = [(material, plates.mesh())]
    out += [(material, m) for m in (scars.mesh(),) if m]
    if back:
        out.append((material, backing(x0, x1, y0, y1, -depth * 0.9, holes)))
    return out


def backing(x0, x1, y0, y1, z, holes=()):
    """The dark mortar behind the stones."""
    cells = [[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]
    for h in holes:
        cut = Hole(h.x, h.w, h.spring, h.base, h.arch, 0.02, h.rise if h.arch else None)
        parts = []
        for c in cells:
            if h.arch:   # split in bands so that the round top is followed closely
                ys = [p[1] for p in c]
                marks = [min(ys)] + [y for y in [h.base, h.spring] + [h.spring + h.rise * math.sin(a) for a in np.linspace(0.2, 1.5, 9)] + [h.top] if min(ys) < y < max(ys)] + [max(ys)]
                for a, b in zip(sorted(marks)[:-1], sorted(marks)[1:]):
                    band = clip(clip(c, (0, a), (0, 1)), (0, b), (0, -1))
                    if band:
                        parts += _minus(band, cut)
            else:
                parts += _minus(c, cut)
        cells = parts
    v, f = [], []
    for c in cells:
        if signed_area(c) < 0:
            c = c[::-1]
        o = len(v)
        v += [(p[0], p[1], z) for p in c]
        f += [(o, o + i, o + i + 1) for i in range(1, len(c) - 1)]
    m = Mesh(v, f, np.tile([0, 0, 1], (len(v), 1)), np.tile([0.549, 0.09], (len(v), 1)))
    m.c[:, 0] = 0.3
    m.c[:, 3] = 0.2
    return m


# ------------------------------------------------------------------------------------------------- profiles and sweeps

def arc(cx, cy, r, a0, a1, n=5):
    """Points on a circle (out, up), angles in degrees."""
    return [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]


def _profile(points, hard=38.0):
    p = np.array(points, np.float32)
    keep = np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-5]
    p = p[keep]
    d = np.diff(p, axis=0)
    l = np.linalg.norm(d, axis=1)
    nn = np.stack([-d[:, 1], d[:, 0]], 1) / l[:, None]
    s = np.r_[0, np.cumsum(l)]
    pos, nor, at, seg = [p[0]], [nn[0]], [0.0], []
    limit = math.cos(math.radians(hard))
    for i in range(1, len(p)):
        seg.append((len(pos) - 1, len(pos)))
        if i < len(p) - 1:
            if nn[i - 1] @ nn[i] > limit:
                pos.append(p[i])
                nor.append(_unit(nn[i - 1] + nn[i]))
                at.append(s[i])
            else:
                pos += [p[i], p[i]]
                nor += [nn[i - 1], nn[i]]
                at += [s[i], s[i]]
        else:
            pos.append(p[i])
            nor.append(nn[i - 1])
            at.append(s[i])
    # a hard corner made two points: the next segment has to begin at the second of them
    seg, k = [], 0
    for i in range(1, len(p)):
        seg.append((k, k + 1))
        k += 1
        if i < len(p) - 1 and not nn[i - 1] @ nn[i] > limit:
            k += 1
    return np.array(pos), np.array(nor), np.array(at) / s[-1], seg, float(s[-1])


def sweep(points, path, outs, ups=None, v=(0.0, 1.0), repeat=4.0, closed=False, hard=38.0, caps=False, tone=0.5, wear=0.5, start=0.0, vscale=None):
    """Runs a profile (out, up), listed from top to bottom, along a path. Out x is at the right hand: along × up = out."""
    pos, nor, at, seg, length = _profile(points, hard)
    path = np.asarray(path, np.float32)
    outs = np.broadcast_to(np.asarray(outs, np.float32), path.shape)
    ups = np.broadcast_to(np.asarray((0, 1, 0) if ups is None else ups, np.float32), path.shape)
    if closed:
        path, outs, ups = (np.concatenate([a, a[:1]]) for a in (path, outs, ups))
    m, k = len(path), len(pos)
    dist = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    if closed:   # whole repeats, so that the ring has no seam
        whole = max(1, round(dist[-1] / repeat))
        repeat = dist[-1] / whole
    vert = path[:, None] + pos[None, :, 0:1] * outs[:, None] + pos[None, :, 1:2] * ups[:, None]
    normal = _unit(nor[None, :, 0:1] * _unit(outs)[:, None] + nor[None, :, 1:2] * ups[:, None])
    uv = np.zeros((m, k, 2), np.float32)
    uv[..., 0] = (dist / repeat + start)[:, None]
    uv[..., 1] = v[0] + at[None] * ((v[1] - v[0]) if vscale is None else length / vscale)
    f = []
    a = np.arange(m - 1)
    for s0, s1 in seg:
        p0, p1, q1, q0 = a * k + s0, a * k + s1, (a + 1) * k + s1, (a + 1) * k + s0
        f += [np.stack([p0, p1, q1], 1), np.stack([p0, q1, q0], 1)]
    c = np.zeros((m * k, 4), np.float32)
    c[:, 0], c[:, 1], c[:, 3] = 1, wear, tone
    out = Mesh(vert.reshape(-1, 3), np.concatenate(f), normal.reshape(-1, 3), uv.reshape(-1, 2), c)
    if caps and not closed:
        out = merge([out] + [_cap(points, path[i], outs[i], ups[i], sign, v, tone, wear, repeat) for i, sign in ((0, -1), (-1, 1))])
    return out


def _cap(points, at, out, up, sign, v, tone, wear, repeat):
    p = np.array(points, np.float32)
    vert = at + p[:, :1] * out + p[:, 1:2] * up
    n = np.cross(up, out) * -sign * -1
    k = len(p)
    f = np.array([(0, i, i + 1) for i in range(1, k - 1)])
    if sign < 0:
        f = f[:, ::-1]
    span = np.ptp(p[:, 1]) or 1.0
    uv = np.stack([p[:, 0] / repeat, v[0] + (p[:, 1].max() - p[:, 1]) / span * (v[1] - v[0])], 1)
    c = np.tile(np.array([1, wear, 0, tone], np.float32), (k, 1))
    m = Mesh(vert, f, np.tile(np.cross(out, up) * -sign, (k, 1)), uv, c)
    t = m.v[m.f[0]]
    if len(t) and np.dot(np.cross(t[1] - t[0], t[2] - t[0]), m.n[0]) < 0:
        m.f = m.f[:, ::-1]
    return m


def mitre(points, closed=False):
    """Path and out vectors (with the length a mitred corner needs) for a polyline of (x, z) seen from above; out is to the left of the walk... see `ring`."""
    p = np.array(points, np.float32)
    k = len(p)
    out = np.zeros((k, 2), np.float32)
    for i in range(k):
        a = p[i] - p[i - 1] if (closed or i > 0) else p[i + 1] - p[i]
        b = p[(i + 1) % k] - p[i] if (closed or i < k - 1) else p[i] - p[i - 1]
        a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
        na, nb = np.array([-a[1], a[0]]), np.array([-b[1], b[0]])
        out[i] = (na + nb) / max(1 + na @ nb, 0.2)
    return p, out


def run(points, y, profile, band=None, height=None, closed=False, seed=0, **kw):
    """A molding along a line of (x, z) points at height y. Walking along the line, the wall is on the left hand side seen from
    above with -Z up... that is: along +X the molding looks to +Z."""
    p, o = mitre(points, closed)
    path = np.stack([p[:, 0], np.full(len(p), y), p[:, 1]], 1)
    outs = np.stack([o[:, 0], np.zeros(len(p)), o[:, 1]], 1)
    path, outs = _divide(path, outs, closed)
    if band:
        v0, v1, aspect = TRIM[band]
        length = sum(math.dist(a, b) for a, b in zip(profile[:-1], profile[1:]))
        kw.setdefault("repeat", length * aspect if height is None else height * aspect)
        kw["v"] = (v0, v1)
    return sweep(profile, path, outs, closed=closed, start=rng(seed).random() if not closed else 0.0, **kw)


def _divide(path, outs, closed, step=1.4):
    """More points on long straight pieces, so that baked shading has something to hold on to."""
    p, o = [], []
    k = len(path)
    for i in range(k if closed else k - 1):
        a, b = path[i], path[(i + 1) % k]
        n = max(1, int(np.linalg.norm(b - a) / step))
        for t in range(n):
            f = t / n
            p.append(a + (b - a) * f)
            if t == 0:
                o.append(outs[i])
            else:     # between the corners the out vector is the plain normal of the piece
                d = b - a
                d = d / np.linalg.norm(d)
                o.append(np.array([-d[2], 0, d[0]]))
    if not closed:
        p.append(path[-1])
        o.append(outs[-1])
    # The first and last points keep their mitred vector; next to them the profile runs straight.
    return np.array(p, np.float32), np.array(o, np.float32)


# Profiles, all (out, up) from top to bottom, starting and ending in the wall (out 0).
def p_cornice(s=1.0):
    return [(0, 0.62 * s), (0.62 * s, 0.62 * s), (0.64 * s, 0.56 * s), (0.64 * s, 0.42 * s), (0.56 * s, 0.38 * s)] + arc(0.56 * s, 0.10 * s, 0.28 * s, 90, 178, 6)[1:] + [(0.24 * s, 0.10 * s), (0.24 * s, 0.03 * s), (0.10 * s, -0.04 * s), (0, -0.06 * s)]


def p_base(s=1.0):
    return [(0, 0.95 * s), (0.10 * s, 0.93 * s), (0.10 * s, 0.86 * s)] + arc(0.13 * s, 0.75 * s, 0.10 * s, 80, -70, 6) + [(0.24 * s, 0.60 * s), (0.27 * s, 0.54 * s), (0.27 * s, 0.0), (0.0, 0.0)]


def p_band(h, out=0.10, lip=0.06):
    """A flat ornament band between two lips."""
    return [(0, h), (out + lip, h), (out + lip, h - 0.06), (out, h - 0.09), (out, 0.09), (out + lip, 0.06), (out + lip, 0), (0, 0)]


def p_flat(h, out=0.08):
    return [(0, h), (out * 0.7, h), (out, h - out * 0.4), (out, out * 0.4), (out * 0.7, 0), (0, 0)]


def p_plain(h, out=0.0):
    """A flat strip with rows inside of it, so that the baked shading of its hidden rims does not fill it."""
    return [(out, h * t) for t in (1.0, 0.86, 0.5, 0.14, 0.0)]


def p_roll(r):
    return arc(0, 0, r, 90, -90, 9)


def cornice(points, y, s=1.0, closed=False, seed=0):
    return run(points, y, p_cornice(s), "roll", closed=closed, seed=seed)


def band(points, y, h=0.6, ornament="chain", closed=False, seed=0, out=0.10):
    """Ornament band: the picture goes on the flat part, the lips are plain."""
    lip = 0.05
    v0, v1, aspect = TRIM[ornament]
    flat = run(points, y, p_plain(h, out), ornament, height=h, closed=closed, seed=seed)
    top = run(points, y, [(0, h + 0.10), (out + lip, h + 0.10), (out + lip, h + 0.02), (out, h - 0.01)], "fillet", closed=closed, seed=seed + 1)
    low = run(points, y, [(out, 0.01), (out + lip, -0.02), (out + lip, -0.10), (0, -0.10)], "fillet", closed=closed, seed=seed + 2)
    return merge([flat, top, low])


def lathe(profile, n=24, v=(0.0, 1.0), repeat=4.0, x=0.0, z=0.0, y=0.0, turn=0.0, flat=False, tone=0.5, wear=0.5, vscale=None):
    """Turned stone: profile (radius, height) from top to bottom. flat makes an n sided prism."""
    a = np.linspace(0, 2 * np.pi, n + 1)[:-1] + turn
    # along x up = out: walking counter clockwise seen from above
    if flat:
        out = []
        for i in range(n):
            a0, a1 = a[i], a[i] + 2 * np.pi / n
            mid = (a0 + a1) / 2
            r = 1 / math.cos(math.pi / n)
            pts = np.array([[math.cos(t), 0, -math.sin(t)] for t in (a0, a1)]) * r
            pos, nor, at, seg, length = _profile(profile)
            k = len(pos)
            vert = np.concatenate([pos[:, :1] * p + np.array([0, 1, 0]) * pos[:, 1:2] for p in pts])
            normal = _unit(nor[:, :1] * np.array([math.cos(mid), 0, -math.sin(mid)]) + nor[:, 1:2] * np.array([0, 1, 0]))
            w = 2 * math.tan(math.pi / n) * pos[:, 0]
            u0 = i * 0.37
            uv = np.concatenate([np.stack([u0 - w / 2 / repeat, v[0] + at * ((v[1] - v[0]) if vscale is None else length / vscale)], 1),
                                 np.stack([u0 + w / 2 / repeat, v[0] + at * ((v[1] - v[0]) if vscale is None else length / vscale)], 1)])
            f = []
            for s0, s1 in seg:
                f += [(s0, s1, k + s1), (s0, k + s1, k + s0)]
            c = np.tile(np.array([1, wear, 0, tone], np.float32), (2 * k, 1))
            out.append(Mesh(vert, f, np.concatenate([normal, normal]), uv, c))
        return merge(out).move(x, y, z)
    path = np.zeros((n, 3), np.float32)
    outs = np.stack([np.cos(a), np.zeros(n), -np.sin(a)], 1)
    pos, nor, at, seg, length = _profile(profile)
    radius = max(p[0] for p in profile)
    circumference = 2 * math.pi * radius
    whole = max(1, round(circumference / repeat))
    outs = np.concatenate([outs, outs[:1]])
    k, m = len(pos), n + 1
    vert = pos[None, :, 0:1] * outs[:, None] + pos[None, :, 1:2] * np.array([0, 1, 0])
    normal = _unit(nor[None, :, 0:1] * outs[:, None] + nor[None, :, 1:2] * np.array([0, 1, 0]))
    uv = np.zeros((m, k, 2), np.float32)
    uv[..., 0] = (np.linspace(0, whole, m))[:, None]
    uv[..., 1] = v[0] + at[None] * ((v[1] - v[0]) if vscale is None else length / vscale)
    i = np.arange(n)
    f = []
    for s0, s1 in seg:
        f += [np.stack([i * k + s0, i * k + s1, (i + 1) * k + s1], 1), np.stack([i * k + s0, (i + 1) * k + s1, (i + 1) * k + s0], 1)]
    c = np.tile(np.array([1, wear, 0, tone], np.float32), (m * k, 1))
    del path
    return Mesh(vert.reshape(-1, 3), np.concatenate(f), normal.reshape(-1, 3), uv.reshape(-1, 2), c).move(x, y, z)


def lathe_trim(profile, ornament, n=32, height=None, **kw):
    v0, v1, aspect = TRIM[ornament]
    length = sum(math.dist(a, b) for a, b in zip(profile[:-1], profile[1:]))
    return lathe(profile, n, v=(v0, v1), repeat=(height or length) * aspect, **kw)


# ------------------------------------------------------------------------------------------------- architecture

def square(x, z, h):
    """Corner points of a square for `run`, closed, molding looks outwards."""
    return [(x - h, z + h), (x + h, z + h), (x + h, z - h), (x - h, z - h)]


def room_line(x0, x1, z0, z1):
    """Corner points of a room for `run`, closed, molding looks into the room."""
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def quad_plane(p, du, dv, nu, nv, normal, scale=5.0, offset=(0, 0), tone=0.5, material_uv=None):
    """Subdivided parallelogram; p + du*s + dv*t, texture in world scale."""
    p, du, dv = (np.asarray(a, np.float32) for a in (p, du, dv))
    s, t = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1))
    v = p + s[..., None] * du + t[..., None] * dv
    uv = np.stack([s * np.linalg.norm(du), t * np.linalg.norm(dv)], -1) / scale + np.asarray(offset)
    i = (np.arange(nv)[:, None] * (nu + 1) + np.arange(nu)[None]).reshape(-1)
    f = np.concatenate([np.stack([i, i + 1, i + nu + 2], 1), np.stack([i, i + nu + 2, i + nu + 1], 1)])
    n = np.asarray(normal, np.float32)
    if np.dot(np.cross(du, dv), n) < 0:
        f = f[:, ::-1]
    c = np.tile(np.array([1, 0, 0, tone], np.float32), ((nu + 1) * (nv + 1), 1))
    return Mesh(v.reshape(-1, 3), f, np.tile(n, ((nu + 1) * (nv + 1), 1)), uv.reshape(-1, 2), c)


def floor(x0, x1, z0, z1, y, scale=5.2, step=0.9, tone=0.5):
    """Flat floor with the texture in world coordinates, so that neighbours match."""
    nu, nv = max(1, round(abs(x1 - x0) / step)), max(1, round(abs(z1 - z0) / step))
    m = quad_plane((x0, y, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0), nu, nv, (0, 1, 0), 1.0, tone=tone)
    m.uv = m.v[:, [0, 2]] / scale
    return m


def border(x0, x1, z0, z1, y, w=0.55, ornament="chain", inset=0.0, up=0.012):
    """Flat ornament strip along the inside edge of a rectangle on the floor."""
    a, b, c, d = x0 + inset, x1 - inset, z0 + inset, z1 - inset
    v0, v1, aspect = TRIM[ornament]
    out = []
    for p, q, r in (((a, d), (b, d), (0, -1)), ((b, d), (b, c), (-1, 0)), ((b, c), (a, c), (0, 1)), ((a, c), (a, d), (1, 0))):
        length = math.dist(p, q)
        n = max(1, round(length / 1.2))
        t = np.linspace(0, 1, n + 1)
        along = np.array(q) - np.array(p)
        e = along / length
        outer = np.array(p) + t[:, None] * along
        inner = np.array(p) + e * w + t[:, None] * (along - 2 * e * w) + np.array(r) * w
        whole = max(1, round(length / (w * aspect)))
        vert = np.concatenate([np.stack([outer[:, 0], np.full(n + 1, y + up), outer[:, 1]], 1), np.stack([inner[:, 0], np.full(n + 1, y + up), inner[:, 1]], 1)])
        ui = ((inner - np.array(p)) @ e) / length * whole
        uv = np.concatenate([np.stack([t * whole, np.full(n + 1, v1)], 1), np.stack([ui, np.full(n + 1, v0)], 1)])
        i = np.arange(n)
        f = np.concatenate([np.stack([i, i + 1, i + n + 2], 1), np.stack([i, i + n + 2, i + n + 1], 1)])
        m = Mesh(vert, f, np.tile([0, 1, 0], (2 * n + 2, 1)), uv)
        t0 = m.v[m.f[0]]
        if np.cross(t0[1] - t0[0], t0[2] - t0[0])[1] < 0:
            m.f = m.f[:, ::-1]
        out.append(m)
    return merge(out)


def arch(w, spring, ring=0.6, depth=1.2, base=0.0, seed=0, out=0.12, n=None, jambs=True, bevel=0.06, broken=(), rise=None, skip=(), proud=0.09, teeth=(1.0, 0.72)):
    """Voussoirs over jamb stones around an opening w wide. The front lies at z = out, the back at out - depth.
    teeth: how far the long and the short jamb stones reach into the wall, as parts of the ring."""
    r = rng(seed)
    R = w / 2
    Y = R if rise is None else rise
    n = n or max(5, int(math.pi * math.sqrt((R * R + Y * Y) / 2) / 0.62) | 1)
    cs = []
    for i in range(n):
        if i in broken:
            continue
        a0, a1 = math.pi * i / n + 0.006, math.pi * (i + 1) / n - 0.006
        key = i == n // 2
        far = R + ring * (1.22 if key else 1.0) + r.uniform(-0.03, 0.03)
        near = R - (0.05 if key else 0.0)
        front = out + (proud if key else r.uniform(-0.02, 0.03) if proud else 0.0)
        pts = {}
        for bit_x, a in ((1, a0), (0, a1)):
            nx, ny = math.cos(a) / R, math.sin(a) / Y
            k = math.hypot(nx, ny)
            for bit_y, q in ((0, near - R), (1, far - R)):
                for bit_z, z in ((0, out - depth), (1, front)):
                    pts[bit_x + 2 * bit_y + 4 * bit_z] = (R * math.cos(a) + q * nx / k, spring + Y * math.sin(a) + q * ny / k, z)
        cs.append([pts[k] for k in range(8)])
    if jambs:
        for side in (-1, 1):
            y = base
            k = 0
            while y < spring - 0.02:
                h = min(r.uniform(0.62, 0.95), spring - y)
                if spring - (y + h) < 0.4:
                    h = spring - y
                far = R + ring * (teeth[0] if k % 2 else teeth[1])
                x0, x1 = sorted((side * R, side * far))
                cs.append(corners_of(x0, x1, y + 0.006, y + h - 0.006, out - depth, out + r.uniform(-0.02, 0.03)))
                y += h
                k += 1
    return hexas(np.array(cs), bevel, seed, skip=skip)


def reveal(w, spring, rise, z0, z1, seed=0, base=0.0, recess=0.12, ring=0.4):
    """Lining of a passage between two rings, from local z0 back to z1. It stands back behind the rings, so that no two
    stones share a face."""
    n = max(1, round((z0 - z1) / 1.1))
    d = (z0 - z1) / n
    return merge([arch(w + 2 * recess, spring, ring, d + 0.004, base, seed + i, out=z0 - i * d, rise=rise + recess, proud=0, teeth=(1.0, 1.0)) for i in range(n)])


def sill(w, z0, z1, seed=0, up=0.014, size=1.5, thick=0.3):
    """Slabs of a threshold, from local z0 back to z1. Where the floors of two rooms meet, this is the only surface."""
    r = rng(seed)
    n = max(2, round(w / size))
    cut = np.linspace(-w / 2, w / 2, n + 1)
    cut[1:-1] += r.uniform(-0.2, 0.2, n - 1)
    return hexas(np.array([corners_of(p + 0.005, q - 0.005, -thick, up, z1, z0) for p, q in zip(cut[:-1], cut[1:])]), 0.03, seed, skip=(BOTTOM,), uv="plain", scale=3.0, wear=0.8)


def lintel(w, h, ring=0.8, depth=1.2, base=0.0, seed=0, out=0.12, bevel=0.08, teeth=(1.0, 0.7), drop=0.10):
    """Square opening: quoins at both sides and a lintel of wedge stones, the middle one hangs down by drop."""
    r = rng(seed)
    cs = []
    for side in (-1, 1):
        y, k = base, 0
        while y < h - 0.02:
            t = min(r.uniform(0.8, 1.15), h - y)
            if h - (y + t) < 0.5:
                t = h - y
            x0, x1 = sorted((side * w / 2, side * (w / 2 + ring * (teeth[0] if k % 2 else teeth[1]))))
            cs.append(corners_of(x0, x1, y + 0.006, y + t - 0.006, out - depth, out + r.uniform(-0.02, 0.03)))
            y += t
            k += 1
    n = max(5, int(w / 0.95) | 1)
    e = w / 2 + ring
    for i in range(n):
        x0, x1 = -e + 2 * e * i / n, -e + 2 * e * (i + 1) / n
        lean = 0.16
        key = i == n // 2
        c = corners_of(x0 + 0.006, x1 - 0.006, h - (drop if key else 0), h + ring * (1.35 if key else 1.12), out - depth, out + (0.12 if key else r.uniform(0.0, 0.04)))
        c[:, 0] += np.where(c[:, 1] > h + 0.1, 1, -1) * np.sign(c[:, 0] * 1.0) * lean * np.abs(c[:, 0]) / e * 0.9
        cs.append(c)
    return hexas(np.array(cs), bevel, seed)


def diaphragm(x0, x1, y0, y1, holes, thick=1.0, seed=0, ring=0.45, course=0.8):
    """Wall standing on columns, seen from both sides, with arches in it. Centered on local z 0."""
    out = []
    for side in (0, 180):
        hs = [Hole(h.x if side == 0 else -h.x, h.w, h.spring, h.base, h.arch, h.margin, h.rise) for h in holes]
        a, b = (x0, x1) if side == 0 else (-x1, -x0)
        out += [(m, place(g, 0, 0, 0).move(0, 0, thick / 2).rot(side)) for m, g in wall(a, b, y0, y1, seed + side, course, holes=hs, depth=0.22)]
    for i, h in enumerate(holes):
        out.append(("WallBlocks", arch(h.w, h.spring, ring, thick + 0.2, h.base, seed + 7 * i, out=thick / 2 + 0.1, jambs=False, rise=h.rise).move(h.x, 0, 0)))
    return out


def barrel(w, length, spring, rise, seed=0, ring=0.45, step=0.0, bay=1.0, ribs=0):
    """Vault of stone rings over a corridor that runs along -Z from the origin. step lowers every ring (over stairs)."""
    n = max(1, round(length / bay))
    d = length / n
    out = []
    for i in range(n):
        rib = ribs and i % ribs == 0
        drop = 0.10 if rib else 0.0
        m = arch(w - 2 * drop, spring - i * step, ring, d + 0.03, seed=seed + i, out=0.0, jambs=False, rise=rise - drop, bevel=0.05, proud=0)
        out.append(("WallBlocks", m.move(0, 0, -i * d)))
    return out


def coffer(x0, x1, z0, z1, y, seed=0, deep=0.55, frame=0.55):
    """Ceiling panel seen from below: a stone frame, a step of molding and a sunk field with a boss."""
    out = []
    a, b, c, d = x0 + frame, x1 - frame, z0 + frame, z1 - frame
    r = rng(seed)
    cs = []
    for p, q, u, v in ((x0, x1, z0, c), (x0, x1, d, z1), (x0, a, c, d), (b, x1, c, d)):
        long = max(q - p, v - u)
        n = max(1, round(long / 1.7))
        for i in range(n):
            if q - p >= v - u:
                cs.append(corners_of(p + (q - p) * i / n + 0.006, p + (q - p) * (i + 1) / n - 0.006, y + r.uniform(-0.015, 0.02), y + deep + 0.1, u, v))
            else:
                cs.append(corners_of(p, q, y + r.uniform(-0.015, 0.02), y + deep + 0.1, u + (v - u) * i / n + 0.006, u + (v - u) * (i + 1) / n - 0.006))
    out.append(("WallBlocks", hexas(np.array(cs), 0.05, seed, skip=(TOP,))))
    out.append(("Trim", run(room_line(a, b, c, d), y + deep, [(0.22, 0.0), (0.22, -0.05), (0.16, -0.10), (0.16, -0.18), (0.05, -0.28), (0.05, -0.36), (0.0, -0.40)], "roll", closed=True)))
    nx, nz = max(2, round((b - a) / 0.9)), max(2, round((d - c) / 0.9))
    out.append(("Stone", quad_plane((a, y + deep, c), (b - a, 0, 0), (0, 0, d - c), nx, nz, (0, -1, 0), 4.0, offset=r.random(2), tone=0.35)))
    s = min(b - a, d - c)
    if s > 1.2:
        k = min(0.55, s * 0.22)
        x, z = (a + b) / 2, (c + d) / 2
        out.append(("Trim", rosette(x, y + deep - 0.05, z, k * 1.5)))
    return out


def rosette(x, y, z, s, down=True):
    """Square flower tile from the trim sheet, looking down (or up)."""
    v0, v1, _ = TRIM["rosette"]
    m = stone(-s / 2, s / 2, -0.06, 0.06, -s / 2, s / 2, 0.03, skip=(TOP,) if down else (BOTTOM,))
    u0 = 0.0
    t = (m.v[:, [0, 2]] / s + 0.5) * [1 / 6.0, v1 - v0] + [u0, v0]
    m.uv = t.astype(np.float32)
    return m.move(x, y, z)


def archivolt(w, spring, h=0.45, ornament="chain", z=0.12, out=0.08, base=None, legs=True, n=28, rise=None):
    """Ornament band that follows the outside of an arch (and its jambs down to the base)."""
    R = w / 2
    pts, ns = [], []
    if legs and base is not None and base < spring:
        for y in np.linspace(base, spring, max(2, int((spring - base) / 0.9)))[:-1]:
            pts.append((-R, y))
            ns.append((-1, 0))
    Y = R if rise is None else rise
    for a in np.linspace(math.pi, 0, n):
        pts.append((R * math.cos(a), spring + Y * math.sin(a)))
        k = math.hypot(math.cos(a) / R, math.sin(a) / Y)
        ns.append((math.cos(a) / R / k, math.sin(a) / Y / k))
    if legs and base is not None and base < spring:
        for y in np.linspace(spring, base, max(2, int((spring - base) / 0.9)))[1:]:
            pts.append((R, y))
            ns.append((1, 0))
    path = np.array([(p[0], p[1], z) for p in pts])
    ups = np.array([(q[0], q[1], 0) for q in ns])
    v0, v1, aspect = TRIM[ornament]
    lip = 0.05
    parts = [sweep(p_plain(h, out), path, (0, 0, 1), ups, v=(v0, v1), repeat=h * aspect)]
    f0, f1, fa = TRIM["fillet"]
    parts.append(sweep([(-0.1, h + 0.08), (out + lip, h + 0.08), (out + lip, h + 0.01), (out, h - 0.01)], path, (0, 0, 1), ups, v=(f0, f1), repeat=2.5))
    parts.append(sweep([(out, 0.01), (out + lip, -0.01), (out + lip, -0.08), (-0.1, -0.08)], path, (0, 0, 1), ups, v=(f0, f1), repeat=2.5))
    return merge(parts)


def column(x, z, y0, y1, r=0.72, seed=0, ornament="chain", plinth=None, broken=None, capital=True, flutes=12):
    """Heavy column: square plinth, rolled base, fluted drums, ornament ring, capital of steps with corner blocks.
    broken: height at which the shaft ends in a torn edge. Returns [(material, mesh)]."""
    rn = rng(seed)
    out = []
    p = plinth or r * 1.32
    top = y1 if broken is None else broken
    out.append(("WallBlocks", hexas(corners_of(x - p, x + p, y0 - 0.05, y0 + 0.42, z - p, z + p)[None], 0.07, seed, skip=(BOTTOM,), tone=0.45)))
    out.append(("Trim", run(square(x, z, p * 0.9), y0 + 0.42, [(0, 0.16), (0.02, 0.16), (0.05, 0.10), (0.05, 0), (0, 0)], "fillet", closed=True)))
    b = y0 + 0.5
    base = [(r * 0.98, 0.62), (r * 1.05, 0.60), (r * 1.05, 0.54)] + arc(r * 1.06, 0.44, 0.10, 85, -85, 6) + [(r * 1.08, 0.31), (r * 1.10, 0.27)] + arc(r * 1.12, 0.14, 0.13, 85, -85, 7) + [(r * 1.0, 0.0)]
    out.append(("Trim", lathe_trim(base, "roll", 32, x=x, z=z, y=b)))
    s0 = b + 0.6
    cap_h = 1.25 if capital else 0.0
    s1 = (top - cap_h) if broken is None else top
    out.append(("Stone", shaft(x, z, s0, s1, r, seed, flutes, torn=broken is not None)))
    mid = y0 + 2.35
    if s1 > mid + 1.2:
        ring = [(r * 1.0, 0.62), (r * 1.09, 0.60), (r * 1.09, 0.54), (r * 1.05, 0.52), (r * 1.05, 0.08), (r * 1.09, 0.06), (r * 1.09, 0.0), (r * 1.0, -0.02)]
        out.append(("Trim", lathe_trim([(r * 1.05, 0.08 + 0.44 * t) for t in (1.0, 0.85, 0.5, 0.15, 0.0)], ornament, 32, x=x, z=z, y=mid)))
        out.append(("Trim", lathe_trim(ring[:4], "fillet", 32, x=x, z=z, y=mid)))
        out.append(("Trim", lathe_trim(ring[4:], "fillet", 32, x=x, z=z, y=mid)))
    if capital and broken is None:
        out += capital_block(x, z, s1, y1, r, p, seed)
    return out


def shaft(x, z, y0, y1, r, seed=0, flutes=12, torn=False, tilt=None):
    """Fluted drums with worn joints. Stone texture, 4 m per repeat."""
    rn = rng(seed + 5)
    count = max(1, round((y1 - y0) / 1.5))
    ys = np.linspace(y0, y1, count + 1)
    per = 4
    n = flutes * per
    a = np.linspace(0, 2 * np.pi, n + 1)
    groove = np.tile([0.0, -0.045, -0.062, -0.045], flutes)
    groove = np.r_[groove, groove[0]]
    out = []
    for i in range(count):
        h0, h1 = ys[i], ys[i + 1]
        last = torn and i == count - 1
        rows = [(h0, -0.035), (h0 + 0.05, 0.0), ((h0 + h1) / 2, 0.0), (h1 - 0.05, 0.0), (h1, -0.035)]
        turn = rn.uniform(-0.03, 0.03)
        vs, ns, us = [], [], []
        jag = ndimage_smooth(rn.uniform(-1, 1, n), 2) * 0.55
        jag = np.r_[jag, jag[0]]
        for k, (y, d) in enumerate(rows):
            rr = (r + groove * (r / 0.72) + d)
            yy = np.full(n + 1, y)
            if last and k >= 2:
                yy = yy + jag * (0.4 if k == 2 else 1.0)
            vs.append(np.stack([x + rr * np.cos(a + turn), yy, z - rr * np.sin(a + turn)], 1))
            slope = np.gradient(np.r_[groove[-2], groove, groove[1]])[1:-1] / (2 * np.pi / n * r) * 1.1
            nn = np.stack([np.cos(a + turn) + slope * np.sin(a + turn), np.full(n + 1, -0.55 if k == 0 else (0.55 if k == 4 else 0.0)), -np.sin(a + turn) + slope * np.cos(a + turn)], 1)
            ns.append(_unit(nn))
            us.append(np.stack([a / (2 * np.pi) + 0.13 * i, (y1 - yy) / 4.4 + 0.31 * i], 1))
        m = n + 1
        f = []
        j = np.arange(n)
        for k in range(len(rows) - 1):
            f += [np.stack([k * m + j, k * m + j + 1, (k + 1) * m + j + 1], 1), np.stack([k * m + j, (k + 1) * m + j + 1, (k + 1) * m + j], 1)]
        c = np.zeros((m * len(rows), 4), np.float32)
        c[:, 0] = 1
        c[:, 3] = rn.uniform(0.25, 0.8)
        c[:, 1] = np.concatenate([np.full(m, 0.9), np.full(m, 0.5), np.full(m, 0.2), np.full(m, 0.5), np.full(m, 0.9)])
        # flutes: the ridges between them are worn
        c[:, 1] += np.tile((groove > -0.01) * 0.35, len(rows))
        part = Mesh(np.concatenate(vs), np.concatenate(f), np.concatenate(ns), np.concatenate(us), c)
        out.append(part)
        if last:
            ring = vs[-1][:-1]
            mid = ring.mean(0) - [0, 0.25, 0]
            half = (ring + mid) / 2 + np.stack([np.zeros(n), rn.uniform(-0.2, 0.2, n), np.zeros(n)], 1)
            v = np.concatenate([ring, half, mid[None]])
            q = (j + 1) % n
            f = np.concatenate([np.stack([j, q, n + q], 1), np.stack([j, n + q, n + j], 1), np.stack([n + j, n + q, np.full(n, 2 * n)], 1)])
            cap = Mesh(v, f, uv=v[:, [0, 2]] / 3.0)
            cap.c[:, 3] = 0.75
            cap.c[:, 1] = 0.6
            out.append(harden(cap, 30))
    return merge(out)


def ndimage_smooth(a, k):
    for _ in range(k):
        a = (np.roll(a, 1) + a * 2 + np.roll(a, -1)) / 4
    return a


def capital_block(x, z, y0, y1, r, p, seed=0):
    """Capital: neck ring, a swelling bell with leaf blocks at the corners, two square slabs."""
    h = y1 - y0
    out = []
    neck = [(r * 1.0, 0.20)] + arc(r * 1.02, 0.10, 0.09, 80, -80, 6) + [(r * 0.99, 0.0)]
    out.append(("Trim", lathe_trim(neck, "roll", 32, x=x, z=z, y=y0)))
    bell = [(p * 1.02, h * 0.62), (p * 0.98, h * 0.55)] + [(r * 1.0 + (p - r) * t ** 2.2, h * (0.16 + 0.39 * t)) for t in np.linspace(1, 0, 6)]
    out.append(("Trim", lathe(bell, 32, v=(TRIM["knot"][0] + 0.02, TRIM["knot"][1] - 0.02), repeat=3.0, x=x, z=z, y=y0)))
    q = p * 1.12
    out.append(("WallBlocks", hexas(np.stack([corners_of(x - q, x + q, y0 + h * 0.60, y0 + h * 0.80, z - q, z + q)]), 0.05, seed + 2, skip=(), tone=0.55)))
    q = p * 1.28
    out.append(("Trim", run(square(x, z, q - 0.1), y0 + h * 0.80, [(-0.4, h * 0.20), (0.08, h * 0.20), (0.10, h * 0.17), (0.10, h * 0.04), (0.03, 0.0), (-0.3, 0.0)], "rosette", height=h * 0.2, closed=True)))
    # corner volutes
    cs = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            cx, cz = x + sx * p * 0.86, z + sz * p * 0.86
            s = 0.17 * p / 0.95
            cs.append(corners_of(cx - s, cx + s, y0 + h * 0.30, y0 + h * 0.62, cz - s, cz + s))
            cs.append(corners_of(cx - s * 0.7, cx + s * 0.7, y0 + h * 0.18, y0 + h * 0.34, cz - s * 0.7, cz + s * 0.7))
    out.append(("Stone", hexas(np.array(cs), 0.06, seed + 3, uv="plain", scale=3.0)))
    return out


def pilaster(x, y0, y1, w=0.9, d=0.35, seed=0, ornament="knot"):
    """Flat pillar on a wall, local frame: x along, +Z out. Blocks between a base and a capital."""
    r = rng(seed)
    cs = []
    y = y0 + 0.55
    top = y1 - 0.55
    while y < top - 0.05:
        h = min(r.uniform(0.7, 1.05), top - y)
        if top - (y + h) < 0.4:
            h = top - y
        j = r.uniform(-0.012, 0.012)
        cs.append(corners_of(x - w / 2 + j, x + w / 2 + j, y + 0.006, y + h - 0.006, -0.2, d + r.uniform(-0.015, 0.015)))
        y += h
    out = [("WallBlocks", hexas(np.array(cs), 0.06, seed, skip=(BACK,)))]
    line = [(x - w / 2, -0.1), (x - w / 2, d), (x + w / 2, d), (x + w / 2, -0.1)]
    out.append(("Trim", run(line, y0, [(0, 0.60), (0.05, 0.58)] + arc(0.05, 0.47, 0.08, 80, -80, 5) + [(0.14, 0.36), (0.16, 0.32), (0.16, 0.0), (0, 0)], "roll", seed=seed)))
    out.append(("Trim", run(line, y1 - 0.6, [(0, 0.6), (0.20, 0.6), (0.20, 0.44), (0.12, 0.38), (0.06, 0.10), (0.09, 0.05), (0.0, 0.0)], ornament, height=0.6, seed=seed)))
    return out


def steps(width, count, run_len, rise, seed=0, overhang=0.05, split=2, side=0.0):
    """Stair of worn slabs going down along +Z from (0, 0, 0). The tread lies half a rise above the ramp line at most."""
    r = rng(seed)
    cs, tone = [], []
    for i in range(count):
        z0, z1 = i * run_len, (i + 1) * run_len
        y = -i * rise - rise * 0.5
        parts = sorted(r.uniform(-0.18, 0.18, split - 1) * width + np.linspace(-width / 2, width / 2, split + 1)[1:-1]) if split > 1 else []
        xs = [-width / 2 - side, *parts, width / 2 + side]
        if i % 2 and split > 1:
            xs = [-x for x in xs[::-1]]
        for a, b in zip(xs[:-1], xs[1:]):
            c = corners_of(a + 0.006, b - 0.006, y - rise - 0.12, y, z0 - 0.02, z1 + overhang)
            c[:, 1] += np.where(c[:, 1] > y - 0.01, r.uniform(-0.012, 0.012), 0)
            cs.append(c)
            tone.append(r.uniform(0.3, 0.8))
    return hexas(np.array(cs), 0.045, seed, skip=(BACK, BOTTOM), tone=np.array(tone), wear=0.9)


def polyhedron(planes, size=20.0):
    """Convex body out of half spaces [(normal, distance)]: returns its polygons."""
    s = size
    polys = []
    b = corners_of(-s, s, -s, s, -s, s)
    polys = [[b[i].astype(float) for i in face] for face in _FACES]
    for n, d in planes:
        n = np.asarray(n, float)
        n = n / np.linalg.norm(n)
        cut, new = [], []
        for p in polys:
            q = []
            dist = [v @ n - d for v in p]
            for i in range(len(p)):
                j = (i + 1) % len(p)
                if dist[i] <= 1e-9:
                    q.append(p[i])
                if (dist[i] < -1e-9 and dist[j] > 1e-9) or (dist[i] > 1e-9 and dist[j] < -1e-9):
                    t = dist[i] / (dist[i] - dist[j])
                    x = p[i] + t * (p[j] - p[i])
                    q.append(x)
                    cut.append(x)
                elif abs(dist[i]) <= 1e-9:
                    cut.append(p[i])
            if len(q) > 2:
                new.append(q)
        if len(cut) > 2:
            c = np.array(cut)
            mid = c.mean(0)
            x = np.cross(n, [0.0, 0, 1]) if abs(n[2]) < 0.9 else np.cross(n, [0.0, 1, 0])
            x /= np.linalg.norm(x)
            y = np.cross(n, x)
            ang = np.arctan2((c - mid) @ y, (c - mid) @ x)
            order = np.argsort(ang)
            ring = []
            for k in order:
                if not ring or np.linalg.norm(c[k] - ring[-1]) > 1e-5:
                    ring.append(c[k])
            if len(ring) > 1 and np.linalg.norm(ring[0] - ring[-1]) < 1e-5:
                ring.pop()
            if len(ring) > 2:
                new.append(ring)
        polys = new
    return polys


def project(m, scale=4.0, offset=None, seed=0):
    """Box projected UVs: every triangle takes the axis it looks along most."""
    t = m.v[m.f]
    fn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    axis = np.argmax(np.abs(fn), 1)
    key = m.f + np.repeat(axis[:, None], 3, 1) * len(m.v)
    used, inverse = np.unique(key.reshape(-1), return_inverse=True)
    src, ax = used % len(m.v), used // len(m.v)
    v = m.v[src]
    o = rng(seed).random(2) if offset is None else np.asarray(offset)
    uv = np.where((ax == 0)[:, None], v[:, [2, 1]], np.where((ax == 1)[:, None], v[:, [0, 2]], v[:, [0, 1]])) * [1, -1] / scale + o
    return Mesh(v, inverse.reshape(-1, 3), m.n[src], uv, m.c[src])


def fragment(sx, sy, sz, seed=0, cuts=2, chamfer=0.06, scale=3.2, smooth=46.0):
    """A piece of broken masonry: a chamfered block with some rough cuts, centered."""
    r = rng(seed)
    planes = []
    h = np.array([sx, sy, sz]) / 2
    for i in range(3):
        for s in (-1, 1):
            n = np.zeros(3)
            n[i] = s
            planes.append((n + r.uniform(-0.03, 0.03, 3), h[i]))
    for i in range(3):
        for j in range(i + 1, 3):
            for s in (-1, 1):
                for t in (-1, 1):
                    n = np.zeros(3)
                    n[i], n[j] = s, t
                    planes.append((n, (h[i] + h[j]) / math.sqrt(2) - chamfer * r.uniform(0.7, 1.5)))
    for _ in range(cuts):
        n = r.normal(size=3)
        n /= np.linalg.norm(n)
        reach = np.abs(n) @ h
        planes.append((n, reach * r.uniform(0.5, 0.78)))
    m = soup(polyhedron(planes, 10))
    m.c[:, 3] = r.random()
    m.c[:, 1] = 0.5
    return project(harden(m, smooth), scale, seed=seed)


def boulder(sx, sy, sz, seed=0, cuts=16, smooth=30.0, scale=4.0):
    """A chiseled rock, centered: a rounded body cut by many planes."""
    r = rng(seed)
    n = r.normal(size=(cuts, 3))
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    planes = [(k, r.uniform(0.72, 1.0)) for k in n]
    planes += [(np.eye(3)[i] * s, r.uniform(0.75, 1.0)) for i in range(3) for s in (-1, 1)]
    m = soup(polyhedron(planes, 3))
    m.c[:, 3] = r.random()
    m.c[:, 1] = 0.55
    m = harden(m, smooth)
    m.scale(sx / 2, sy / 2, sz / 2)
    return project(m, scale, seed=seed)


def rubble(x0, x1, z0, z1, y, top, seed=0, count=14, big=(0.5, 1.3), slope=None):
    """A heap of fragments over a rectangle; top is its height in the middle (or slope(x, z) -> height)."""
    r = rng(seed)
    out = []
    for i in range(count):
        s = r.uniform(*big)
        a = (s * r.uniform(0.9, 1.5), s * r.uniform(0.5, 0.9), s * r.uniform(0.7, 1.1))
        x = r.uniform(x0 + s * 0.35, max(x1 - s * 0.35, x0 + s * 0.36))
        z = r.uniform(z0 + s * 0.35, max(z1 - s * 0.35, z0 + s * 0.36))
        u = 1 - max(abs(x - (x0 + x1) / 2) / (x1 - x0), abs(z - (z0 + z1) / 2) / (z1 - z0)) * 1.1
        h = (slope(x, z) if slope else (top - y) * u)
        m = fragment(*a, seed=seed * 131 + i, cuts=int(r.integers(1, 4)))
        m.rot(r.uniform(0, 360), r.uniform(-28, 28), r.uniform(-28, 28))
        lift = r.uniform(0.0, 1.0) * max(h - a[1] * 0.45, 0) + a[1] * 0.3
        out.append(m.move(x, y + lift, z))
    return out


def mound(x0, x1, z0, z1, y, top, seed=0, n=12, scale=3.0):
    """Low heap of small rubble that carries the big fragments; fades into the floor at its edge."""
    s, t = np.meshgrid(np.linspace(-1, 1, n + 1), np.linspace(-1, 1, n + 1))
    r = np.clip(1 - np.maximum(np.abs(s), np.abs(t)) ** 1.5 * 0.55 - (s * s + t * t) * 0.45, 0, 1)
    x, z = (x0 + x1) / 2 + s * (x1 - x0) / 2, (z0 + z1) / 2 + t * (z1 - z0) / 2
    p = np.stack([x, np.zeros_like(x), z], -1).reshape(-1, 3)
    wob = 1 + 0.55 * fbm(p * 1.1 + seed, 3, seed).reshape(x.shape)
    h = y - 0.04 + top * np.clip(r * wob, 0, None)
    v = np.stack([x, h, z], -1).reshape(-1, 3)
    i = (np.arange(n)[:, None] * (n + 1) + np.arange(n)[None]).reshape(-1)
    f = np.concatenate([np.stack([i, i + n + 1, i + n + 2], 1), np.stack([i, i + n + 2, i + 1], 1)])
    return Mesh(v, f, uv=v[:, [0, 2]] / scale + rng(seed).random(2))


def scatter(points, seed=0, size=(0.12, 0.35)):
    """Small debris lying at (x, y, z)."""
    r = rng(seed)
    out = []
    for i, p in enumerate(points):
        s = r.uniform(*size)
        m = boulder(s * r.uniform(0.9, 1.6), s * r.uniform(0.5, 0.9), s, seed=seed * 77 + i, cuts=7, smooth=20)
        out.append(m.rot(r.uniform(0, 360)).move(p[0], p[1] + s * 0.18, p[2]))
    return out


def tube(path, radius, n=8, scale=1.0, closed=False, tone=0.5, caps=True, wear=0.4):
    """Round bar along a 3D path; radius one for all or one per point."""
    p = np.asarray(path, np.float32)
    k = len(p)
    radius = np.broadcast_to(np.asarray(radius, np.float32), (k,))
    t = np.zeros_like(p)
    if closed:
        t = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    else:
        t[1:-1] = p[2:] - p[:-2]
        t[0], t[-1] = p[1] - p[0], p[-1] - p[-2]
    t = _unit(t)
    x = np.zeros_like(p)
    ref = np.array([0, 1, 0]) if abs(t[0][1]) < 0.9 else np.array([1.0, 0, 0])
    x[0] = _unit(np.cross(ref, t[0]))
    for i in range(1, k):
        x[i] = _unit(x[i - 1] - t[i] * (x[i - 1] @ t[i]))
    y = np.cross(t, x)
    a = np.linspace(0, 2 * np.pi, n + 1)
    ring = np.cos(a)[None, :, None] * x[:, None] + np.sin(a)[None, :, None] * y[:, None]
    v = p[:, None] + ring * radius[:, None, None]
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    uv = np.stack(np.broadcast_arrays(np.linspace(0, 1, n + 1)[None] * max(1, round(2 * math.pi * float(radius.mean()) / scale)), (d / scale)[:, None]), -1)
    m = k
    if closed:
        v, ring = np.concatenate([v, v[:1]]), np.concatenate([ring, ring[:1]])
        uv = np.concatenate([uv, uv[:1] + [0, (np.linalg.norm(p[0] - p[-1]) + d[-1]) / scale]])
        m = k + 1
    i = (np.arange(m - 1)[:, None] * (n + 1) + np.arange(n)[None]).reshape(-1)
    f = np.concatenate([np.stack([i, i + 1, i + n + 2], 1), np.stack([i, i + n + 2, i + n + 1], 1)])
    out = [Mesh(v.reshape(-1, 3), f, ring.reshape(-1, 3), uv.reshape(-1, 2))]
    if caps and not closed:
        for e, s in ((0, -1), (-1, 1)):
            vv = np.concatenate([v[e][:-1], p[e][None]])
            j = np.arange(n)
            ff = np.stack([j, (j + 1) % n, np.full(n, n)], 1)
            out.append(Mesh(vv, ff if s > 0 else ff[:, ::-1], np.tile(t[e] * s, (n + 1, 1)), vv[:, [0, 2]] / scale))
    out = merge(out)
    out.c[:, 3] = tone
    out.c[:, 1] = wear
    return out


def link(length, width, bar, n=6, seg=5):
    """One chain link lying in the local XY plane, long side along X, centered."""
    r = width / 2 - bar
    s = length / 2 - bar - r
    pts = [(s + r * math.cos(a), r * math.sin(a), 0) for a in np.linspace(-math.pi / 2, math.pi / 2, seg)]
    pts += [(-s + r * math.cos(a), r * math.sin(a), 0) for a in np.linspace(math.pi / 2, 3 * math.pi / 2, seg)]
    return tube(pts, bar, n, closed=True)


def chain(path, length=0.5, width=0.32, bar=0.055, n=6, seg=5, twist=0.0):
    """Links along a 3D path, every second one turned by 90 degrees."""
    p = np.asarray(path, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    pitch = length - 2 * bar
    count = max(1, int(d[-1] / pitch))
    out = []
    for i in range(count):
        s = (i + 0.5) * d[-1] / count
        at = np.array([np.interp(s, d, p[:, k]) for k in range(3)])
        ahead = np.array([np.interp(min(s + 0.05, d[-1]), d, p[:, k]) for k in range(3)])
        behind = np.array([np.interp(max(s - 0.05, 0), d, p[:, k]) for k in range(3)])
        x = ahead - behind
        x /= np.linalg.norm(x)
        ref = np.array([0, 1.0, 0]) if abs(x[1]) < 0.9 else np.array([0, 0, 1.0])
        y = np.cross(ref, x)
        y /= np.linalg.norm(y)
        z = np.cross(x, y)
        if i % 2:
            y, z = z, -y
        if twist:
            c, s_ = math.cos(twist), math.sin(twist)
            y, z = y * c + z * s_, z * c - y * s_
        out.append(link(length, width, bar, n, seg).rotate(np.stack([x, y, z], 1)).move(*at))
    return merge(out)


def catenary(a, b, sag, n=14):
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.linspace(0, 1, n)[:, None]
    p = a + (b - a) * t
    p[:, 1] -= sag * (1 - (2 * t[:, 0] - 1) ** 2)
    return p


# ------------------------------------------------------------------------------------------------- noise and rock

def value_noise(p, seed=0):
    """Smooth 3D noise in -1..1 at points (N, 3)."""
    i = np.floor(p).astype(np.int64)
    f = p - i
    f = f * f * f * (f * (f * 6 - 15) + 10)
    out = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = (i[:, 0] + dx) * 374761393 + (i[:, 1] + dy) * 668265263 + (i[:, 2] + dz) * 2147483647 + seed * 1274126177
                h = (h ^ (h >> 13)) * 1274126177
                h = (h ^ (h >> 16)) & 0xFFFF
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out = out + w * (h / 32767.5 - 1)
    return out


def fbm(p, octaves=4, seed=0, gain=0.5):
    out, a = 0.0, 1.0
    for o in range(octaves):
        out = out + a * value_noise(p * 2.0 ** o + 17.3 * o, seed + o)
        a *= gain
    return out


def cells(p, seed=0):
    """Distance based blocks: returns (value of the nearest cell -1..1, distance to it, distance to the second)."""
    i = np.floor(p).astype(np.int64)
    best = np.full(len(p), 1e9)
    second = np.full(len(p), 1e9)
    value = np.zeros(len(p))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = i + [dx, dy, dz]
                h = c[:, 0] * 374761393 + c[:, 1] * 668265263 + c[:, 2] * 1440662683 + seed * 1274126177
                h = (h ^ (h >> 13)) * 1274126177
                h = h ^ (h >> 16)
                q = c + np.stack([(h & 0x3FF), ((h >> 10) & 0x3FF), ((h >> 20) & 0x3FF)], 1) / 1023.0
                d = ((p - q) ** 2).sum(1)
                closer = d < best
                second = np.where(closer, best, np.minimum(second, d))
                value = np.where(closer, ((h >> 5) & 0x3FF) / 511.5 - 1, value)
                best = np.where(closer, d, best)
    return value, np.sqrt(best), np.sqrt(second)


def rock_sheet(point, nu, nv, normal, depth=1.6, size=4.0, seed=0, closed_u=False, smooth=32.0, keep=None, fine=0.35, scale=6.0):
    """Rock face over a parametric surface: point(s, t) -> positions and normal(s, t) -> directions into the open space.
    Blocky crags out of cell noise, softened by smooth noise. keep(positions) -> 0..1 scales the relief."""
    s, t = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1))
    p = point(s.ravel(), t.ravel())
    n = normal(s.ravel(), t.ravel())
    q = p / size + fbm(p / size * 0.9, 2, seed + 3)[:, None] * 0.35
    value, d1, d2 = cells(q * [1.0, 1.35, 1.0], seed)
    small, e1, e2 = cells(p / size * 2.6 + 5.1, seed + 11)
    crack = np.clip((d2 - d1) / 0.22, 0, 1)
    h = 0.62 * value * crack + 0.55 * fbm(p / (size * 2.4), 3, seed + 7) + fine * 0.6 * small * np.clip((e2 - e1) / 0.2, 0, 1) - 0.22 * (1 - crack)
    k = keep(p) if keep else 1.0
    v = p + n * (h * depth * k)[:, None]
    i = (np.arange(nv)[:, None] * (nu + 1) + np.arange(nu)[None]).reshape(-1)
    f = np.concatenate([np.stack([i, i + 1, i + nu + 2], 1), np.stack([i, i + nu + 2, i + nu + 1], 1)])
    tri = p[f]
    look = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    flip = (look * n[f[:, 0]]).sum(1) < 0
    f[flip] = f[flip][:, ::-1]
    m = Mesh(v, f)
    m.c[:, 3] = np.clip(0.5 + 0.5 * value, 0, 1)
    m.c[:, 1] = np.clip(h * 0.8 + 0.2, 0, 1)
    return project(harden(m, smooth), scale, offset=(0, 0))


# ------------------------------------------------------------------------------------------------- behind the walls

def holed_plane(p, u, v, us, vs, holes=()):
    """Plane from p along u and v (it looks along u x v) with rectangular holes (u0, u1, v0, v1)."""
    p, u, v = (np.array(q, np.float64) for q in (p, u, v))
    a = sorted({*us, *[c for h in holes for c in h[:2] if us[0] < c < us[1]]})
    b = sorted({*vs, *[c for h in holes for c in h[2:] if vs[0] < c < vs[1]]})
    polys, uv = [], []
    for a0, a1 in zip(a[:-1], a[1:]):
        for b0, b1 in zip(b[:-1], b[1:]):
            m, n = (a0 + a1) / 2, (b0 + b1) / 2
            if any(h[0] < m < h[1] and h[2] < n < h[3] for h in holes):
                continue
            q = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
            polys.append([p + u * s + v * t for s, t in q])
            uv += [(s / 4, t / 4) for s, t in q]
    if not polys:
        return None
    m = soup(polys)
    m.uv = np.array(uv, np.float32)
    return m


def dark_box(x0, x1, y0, y1, z0, z1, **holes):
    """A plain dark box behind the stones of a room, so that no joint lets the sky in. It looks inward only.
    holes: N (-Z), S, W (-X), E, T, B = list of (from, to, from, to) in world x or z, then y (T and B: x, then z);
    an empty list leaves the whole side open."""
    sides = {"N": ((0, 0, z0), (1, 0, 0), (0, 1, 0), (x0, x1), (y0, y1)),
             "S": ((0, 0, z1), (0, 1, 0), (1, 0, 0), (y0, y1), (x0, x1)),
             "W": ((x0, 0, 0), (0, 1, 0), (0, 0, 1), (y0, y1), (z0, z1)),
             "E": ((x1, 0, 0), (0, 0, 1), (0, 1, 0), (z0, z1), (y0, y1)),
             "B": ((0, y0, 0), (0, 0, 1), (1, 0, 0), (z0, z1), (x0, x1)),
             "T": ((0, y1, 0), (1, 0, 0), (0, 0, 1), (x0, x1), (z0, z1))}
    out = []
    for k, (p, u, v, us, vs) in sides.items():
        h = holes.get(k)
        if h is not None and not len(h):
            continue
        h = [(c, d, a, b) if k in "SWB" else (a, b, c, d) for a, b, c, d in h or []]
        out.append(holed_plane(p, u, v, us, vs, h))
    return [("Rock", m) for m in out]


def dark_tube(x0, x1, sections):
    """The same around a stair: sections (z, y0, y1), open at both ends."""
    polys = []
    for (za, a0, a1), (zb, b0, b1) in zip(sections[:-1], sections[1:]):
        if za < zb:
            (za, a0, a1), (zb, b0, b1) = (zb, b0, b1), (za, a0, a1)
        polys += [[(x0, a0, za), (x0, a1, za), (x0, b1, zb), (x0, b0, zb)], [(x1, a0, za), (x1, b0, zb), (x1, b1, zb), (x1, a1, za)],
                  [(x0, a1, za), (x1, a1, za), (x1, b1, zb), (x0, b1, zb)], [(x0, a0, za), (x0, b0, zb), (x1, b0, zb), (x1, a0, za)]]
    m = soup(polys)
    for i, p in enumerate(polys):
        c = np.mean(p, 0)
        want = np.array([[1, 0, 0], [-1, 0, 0], [0, -1, 0], [0, 1, 0]][i % 4])
        if m.n[i * 4] @ want < 0:
            f = m.f[i * 2:i * 2 + 2]
            m.f[i * 2:i * 2 + 2] = f[:, ::-1]
            m.n[i * 4:i * 4 + 4] *= -1
    m.uv = np.stack([m.v[:, 0] + m.v[:, 2], m.v[:, 1]], 1) / 4
    return [("Rock", m)]
