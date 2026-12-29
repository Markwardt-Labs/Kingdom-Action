"""Pieces of rooms that several areas share: framed panels, pits, hanging columns, holes in vaults, fires at their markers."""
from vault_things import *


def on(put, x, y, z=0.0, yaw=0.0):
    """Place (x, y, z, yaw) for something at a local point of a wall that itself stands at (x, y, z, yaw)."""
    p = basis(put[3]) @ np.array([x, y, z])
    return put[0] + p[0], put[1] + p[1], put[2] + p[2], put[3] + yaw


def frame_rect(x0, x1, y0, y1, h=0.45, ornament="chain", z=0.06, out=0.08, step=0.9):
    """Ornament frame around a rectangle on a wall (local XY plane, looking along +Z)."""
    corners = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
    normal = [(-1, 0), (0, 1), (1, 0), (0, -1)]
    pts, ups = [], []
    for i in range(4):
        a, b = np.array(corners[i], float), np.array(corners[(i + 1) % 4], float)
        n = max(2, int(np.linalg.norm(b - a) / step))
        for k in range(n):
            pts.append((*(a + (b - a) * k / n), z))
            m = np.array(normal[i], float) if k else np.array(normal[i], float) + np.array(normal[i - 1], float)
            ups.append((m[0], m[1], 0))
    v0, v1, aspect = TRIM[ornament]
    f0, f1, _ = TRIM["fillet"]
    kw = dict(closed=True)
    return merge([sweep(p_plain(h, out), pts, (0, 0, 1), ups, v=(v0, v1), repeat=h * aspect, **kw),
                  sweep([(-0.15, h + 0.09), (out + 0.05, h + 0.09), (out + 0.05, h + 0.01), (out, h - 0.01)], pts, (0, 0, 1), ups, v=(f0, f1), repeat=2.5, **kw),
                  sweep([(out, 0.01), (out + 0.05, -0.01), (out + 0.05, -0.08), (-0.3, -0.08)], pts, (0, 0, 1), ups, v=(f0, f1), repeat=2.5, **kw)])


def hanging(x, z, y0, y1, r=0.72, seed=0):
    """The upper end of a broken column that still sticks to the arches; torn at y0."""
    s1 = y1 - 1.25
    m = shaft(0, 0, 0, s1 - y0, r, seed, torn=True).scale(1, -1, 1).move(x, s1, z)
    return [("Stone", m)] + capital_block(x, z, s1, y1, r, r * 1.32, seed)


def curb(p, q, y, seed=0, depth=0.55, high=0.5, over=0.22, up=0.012):
    """Broken edge stones along a line of (x, z); the pit is on the right hand of the walk from p to q."""
    r = rng(seed)
    p, q = np.array(p, float), np.array(q, float)
    length = float(np.linalg.norm(q - p))
    cs, x = [], 0.0
    while x < length - 0.01:
        w = min(r.uniform(0.7, 1.4), length - x)
        if length - (x + w) < 0.45:
            w = length - x
        c = corners_of(x + 0.006, x + w - 0.006, -high + r.uniform(-0.1, 0.05), up + r.uniform(-0.006, 0.006), -depth, r.uniform(-0.05, over))
        c[4:, 0] += r.uniform(-0.06, 0.06)
        c[4:, 2] += r.uniform(-0.08, 0.08, 4)
        cs.append(c)
        x += w
    d = (q - p) / length
    yaw = math.degrees(math.atan2(-d[1], d[0]))
    return hexas(np.array(cs), 0.05, seed).rot(yaw).move(p[0], y, p[1])


def pit(x0, x1, z0, z1, y, bottom, seed=0, spiked=None, sides=True):
    """Fallen floor: masonry down to the bottom, torn edge stones, rubble, spikes. z0 is the edge deeper in the temple."""
    out = []
    d = y - bottom
    out += [(m, g.move(0, bottom, z0)) for m, g in wall(x0, x1, 0, d - 0.4, seed, 0.75)]
    out += [(m, g.rot(180).move(0, bottom, z1)) for m, g in wall(-x1, -x0, 0, d - 0.4, seed + 1, 0.75)]
    if sides:
        out += [(m, g.rot(90).move(x0, bottom, z1)) for m, g in wall(0, z1 - z0, 0, d, seed + 2, 0.75)]
        out += [(m, g.rot(-90).move(x1, bottom, z0)) for m, g in wall(0, z1 - z0, 0, d, seed + 3, 0.75)]
    out.append(("WallBlocks", curb((x0, z0), (x1, z0), y, seed + 4)))
    out.append(("WallBlocks", curb((x1, z1), (x0, z1), y, seed + 5)))
    out.append(("Rubble", mound(x0 - 0.4, x1 + 0.4, z0 - 0.4, z1 + 0.4, bottom, 0.55, seed + 6, 10)))
    if spiked is not None:
        out.append(("Iron", spikes(x0 + 0.3, x1 - 0.3, z0 + 0.35, z1 - 0.35, bottom, spiked, seed + 7)))
    r = rng(seed + 8)
    for i in range(int((x1 - x0) / 2.2)):
        s = r.uniform(0.6, 1.2)
        m = fragment(s * 1.3, s * 0.6, s, seed * 31 + i, 2).rot(r.uniform(0, 360), r.uniform(-35, 35), r.uniform(-35, 35))
        out.append(("WallBlocks", m.move(r.uniform(x0 + 0.8, x1 - 0.8), bottom + 0.35, r.uniform(z0 + 0.8, z1 - 0.8))))
    return out


def chimney(x, y, z, r=1.6, h=2.6, seed=0, foot=None):
    """What is seen through a hole in a vault: a torn shaft of rock and the burning sky over it. In a curved vault, foot(x, z) gives the height the shaft begins at."""
    def p(s, t):
        a = s * 2 * math.pi
        k = r * (1.15 + 0.35 * t) * (1 + 0.16 * np.sin(3 * a + seed) + 0.10 * np.sin(5 * a + 2.0 * seed))
        px, pz = x + k * np.cos(a), z + k * np.sin(a)
        low = y if foot is None else foot(px, pz)
        return np.stack([px, low + t * (y + h - low), pz], 1)

    def n(s, t):
        a = s * 2 * math.pi
        return np.stack([-np.cos(a), np.zeros_like(a), -np.sin(a)], 1)

    rock = rock_sheet(p, 26, 5, n, 0.5, 1.6, seed)
    a = np.linspace(0, 2 * math.pi, 13)[:-1]
    ring = np.stack([x + r * 2.2 * np.cos(a), np.full(12, y + h), z + r * 2.2 * np.sin(a)], 1)
    glow = soup([ring.tolist()])
    return [("Rock", rock), ("SkyGlow", glow)]


def fires(a, facing, reach=0.55, state=None):
    """Bodies of the torches and braziers at the markers of the state that is being built. facing(p) -> yaw or (yaw, reach)."""
    for where, name, p, _ in list(a.markers):
        if where != a.state:
            continue
        if name.startswith("Torch"):
            f = facing(p)
            yaw, far = f if isinstance(f, tuple) else (f, reach)
            a.put(torch(far), *p, yaw)
        elif name.startswith("Brazier"):
            if facing(p) is None:
                continue
            a.put(fire_stand(int(abs(p[0] + p[2]) * 10)), p[0], p[1] - 1.45, p[2])




def debris(x0, x1, z0, z1, y, count, seed=0, size=(0.07, 0.24), free=None):
    """Small stones on a floor; free(x, z) keeps places clear."""
    r = rng(seed)
    pts = [(r.uniform(x0, x1), y, r.uniform(z0, z1)) for _ in range(count)]
    return ("WallBlocks", merge(scatter([p for p in pts if free is None or not free(p[0], p[2])], seed + 1, size)))


def rosette_wall(x, y, z, s, side=1):
    """Square flower tile from the trim sheet on a face that looks along +Z (side 1) or -Z."""
    v0, v1, _ = TRIM["rosette"]
    m = stone(-s / 2, s / 2, -s / 2, s / 2, -0.03, 0.05, 0.025)
    m.uv = ((m.v[:, [0, 1]] * [1, -1] / s + 0.5) * [1 / 6.0, v1 - v0] + [0, v0]).astype(np.float32)
    return place(m, 0, 0, 0, 0 if side > 0 else 180).rot(0 if side > 0 else 180).move(x, y, z)


def ring_border(x, z, r, y, w=0.5, ornament="chain", n=48, up=0.012):
    """Flat ornament ring on a floor, r is the outer radius."""
    v0, v1, aspect = TRIM[ornament]
    a = np.linspace(0, 2 * np.pi, n + 1)
    whole = max(1, round(2 * math.pi * (r - w / 2) / (w * aspect)))
    v, uv = [], []
    for q, t in ((r, v1), (r - w, v0)):
        v.append(np.stack([x + q * np.cos(a), np.full(n + 1, y + up), z + q * np.sin(a)], 1))
        uv.append(np.stack([-a / (2 * np.pi) * whole, np.full(n + 1, t)], 1))
    i = np.arange(n)
    f = np.concatenate([np.stack([i, i + n + 1, i + n + 2], 1), np.stack([i, i + n + 2, i + 1], 1)])
    m = Mesh(np.concatenate(v), f, np.tile([0, 1, 0], (2 * n + 2, 1)), np.concatenate(uv))
    t = m.v[m.f[0]]
    if np.cross(t[1] - t[0], t[2] - t[0])[1] < 0:
        m.f = m.f[:, ::-1]
    return m


def blocks_along(length, y0, y1, z0, z1, rise=0.0, size=1.5, seed=0, bevel=0.06, jitter=0.02, skip=(), across=1):
    """Row of stones along +X from the origin; rise is how much the row climbs over its length."""
    r = rng(seed)
    n = max(1, round(length / size))
    cs = []
    for c in range(across):
        za, zb = z0 + (z1 - z0) * c / across, z0 + (z1 - z0) * (c + 1) / across
        cut = np.linspace(0, length, n + 1)
        cut[1:-1] += r.uniform(-0.18, 0.18, n - 1) * size + (0.25 * size if c % 2 else 0)
        cut = np.clip(cut, 0, length)
        for p, q in zip(cut[:-1], cut[1:]):
            if q - p < 0.1:
                continue
            k = corners_of(p + 0.006, q - 0.006, y0, y1, za + (0.004 if c else 0), zb)
            k[:, 1] += k[:, 0] / length * rise + np.where(np.arange(8) & 2, r.uniform(-jitter, jitter) * 0.3, r.uniform(-jitter, jitter))
            k[:, 2] += np.where(np.arange(8) & 4, r.uniform(-jitter, jitter), 0)
            cs.append(k)
    return hexas(np.array(cs), bevel, seed, skip=skip)


def between(parts, p, q, y):
    """Turns local X onto the line from p to q, both (x, z). Local +Z is on the right hand of the walk."""
    d = np.array([q[0] - p[0], q[1] - p[1]], float)
    yaw = math.degrees(math.atan2(-d[1], d[0]))
    return [(m, g.rot(yaw).move(p[0], y, p[1])) for m, g in parts]


def parapet(p, q, y0, y1, seed=0, high=0.95, w=0.4, posts=True):
    """Low broken wall from p to q, (x, z); it stands on the left hand of the walk, as `rail` in the collision does."""
    length = math.dist(p, q)
    rise = y1 - y0
    out = [("WallBlocks", blocks_along(length, -0.25, high - 0.2, -w, 0.0, rise, 1.25, seed, 0.05)),
           ("WallBlocks", blocks_along(length, high - 0.21, high, -w - 0.07, 0.07, rise, 1.6, seed + 1, 0.05))]
    v0, v1, aspect = TRIM["chain"]
    n = max(2, int(length / 1.2))
    t = np.linspace(0, 1, n + 1)
    for s in (1, -1):
        path = np.stack([t * length, 0.22 + t * rise, np.full(n + 1, 0.012 if s > 0 else -w - 0.012)], 1)
        out.append(("Trim", sweep(p_plain(0.4), path if s > 0 else path[::-1], (0, 0, s), v=(v0, v1), repeat=0.4 * aspect)))
    if posts:
        ends = [0.0, length] if length < 9 else [0.0, length / 2, length]
        cs = []
        for x in ends:
            x = min(max(x, 0.18), length - 0.18)
            y = x / length * rise
            cs.append(corners_of(x - 0.26, x + 0.26, y - 0.2, y + high + 0.06, -w - 0.07, 0.07))
        out.append(("WallBlocks", hexas(np.array(cs), 0.06, seed + 2)))
        out.append(("Stone", hexas(np.array([corners_of(c[0][0] + 0.08, c[1][0] - 0.08, c[2][1] - 0.01, c[2][1] + 0.12, -w + 0.02, -0.02) for c in cs]), 0.05, seed + 3, uv="plain")))
    return between(out, p, q, y0)


def flight(width, length, drop, seed=0, thick=1.15, band_sides=(1, -1), rough=False):
    """Stair on a carriage of stone, going down along +Z from (0, 0, 0), centered on x. Ornament along its open sides."""
    count = max(2, round(drop / 0.185))
    out = [("Stone", steps(width, count, length / count, drop / count, seed, side=0.0))]
    # the carriage: big stones that follow the slope
    r = rng(seed + 3)
    n = max(1, round(length / 1.7))
    cs = []
    for i in range(n):
        for k in range(2):
            z0, z1 = length * i / n + 0.006, length * (i + 1) / n - 0.006
            x0, x1 = (-width / 2, 0.0) if k == 0 else (0.004, width / 2)
            c = corners_of(x0, x1, -thick, -0.22, z0, z1)
            low = r.uniform(-0.05, 0.05) * (3 if rough else 1)
            c[:, 1] -= c[:, 2] / length * drop - np.where(c[:, 1] < -0.5, low, 0)
            cs.append(c)
    out.append(("WallBlocks", hexas(np.array(cs), 0.06, seed + 4)))
    v0, v1, aspect = TRIM["knot"]
    for s in band_sides:
        m = max(2, int(length / 1.2))
        t = np.linspace(0, 1, m + 1)
        path = np.stack([np.full(m + 1, s * (width / 2 + 0.012)), -0.72 - t * drop, t * length], 1)
        if s > 0:
            path = path[::-1]
        out.append(("Trim", sweep(p_plain(0.42), path, (s, 0, 0), v=(v0, v1), repeat=0.42 * aspect)))
    return out


def corbel(x, y, z, yaw, reach=1.6, w=0.8, high=1.4, seed=0, count=3):
    """Bracket of stepped stones that carries something: its top at y, the wall behind it at local z 0."""
    cs = []
    for i in range(count):
        t0, t1 = i / count, (i + 1) / count
        cs.append(corners_of(-w / 2 + 0.04 * i, w / 2 - 0.04 * i, -high * t1 + 0.006, -high * t0 - 0.006, -0.3, reach * (1 - t0 * 0.85)))
    return [("WallBlocks", hexas(np.array(cs), 0.08, seed).rot(yaw).move(x, y, z))]


def platform(x, y, z, hx, hz, low, seed=0, taper=0.0, rows=None, trim=None, sink=0.0):
    """Broken masonry with a flat top at y: courses of big stones down to `low`, ragged at the sides."""
    r = rng(seed)
    d = y - low
    rows = rows or max(1, round(d / 0.95))
    ys = y - np.concatenate([[0], np.cumsum(r.uniform(0.8, 1.2, rows))]) * 1.0
    ys = y - (y - ys) * d / (y - ys[-1])
    cs, chips = [], []
    for i in range(rows):
        grow = taper * (y - ys[i]) + (0.0 if i == 0 else r.uniform(-0.10, 0.06))
        a, b = hx + grow, hz + grow
        cut = r.uniform(-0.25, 0.25) * a
        cut2 = r.uniform(-0.25, 0.25) * b
        if i % 2 == 0:
            boxes = [(-a, cut, -b, cut2), (cut, a, -b, cut2 + 0.2), (-a, cut, cut2, b), (cut, a, cut2 + 0.2, b)]
        else:
            boxes = [(-a, cut, -b, b), (cut, a, -b, b)]
        for x0, x1, z0, z1 in boxes:
            c = corners_of(x0 + 0.006, x1 - 0.006, ys[i + 1] - y + 0.004, ys[i] - y - 0.004, z0 + 0.006, z1 - 0.006)
            c[:, 1] += np.where((np.arange(8) & 2) > 0, r.uniform(-0.012, 0.004) if i == 0 else 0, 0)
            side = 0.05 if i == 0 else 0.10
            c[:, 0] += r.uniform(-side, side, 8) * (np.abs(np.abs(c[:, 0]) - a) < 0.02)
            c[:, 2] += r.uniform(-side, side, 8) * (np.abs(np.abs(c[:, 2]) - b) < 0.02)
            cs.append(c)
    out = [("WallBlocks", hexas(np.array(cs), 0.07, seed).move(x, y, z))]
    if trim:
        h = min(0.42, (ys[0] - ys[1]) * 0.6)
        out.append(("Trim", band([(x - hx, z + hz), (x + hx, z + hz), (x + hx, z - hz), (x - hx, z - hz)], y - h - 0.22, h, trim, closed=True, seed=seed, out=0.05)))
    return out


def slab_block(x, y, z, hx, hz, thick, seed=0, across=2):
    """Edge stones and underside of a landing: big blocks, their top 1.5 cm under y (the floor lies on them)."""
    r = rng(seed)
    nx, nz = max(1, round(hx / 0.95)), max(1, round(hz / 0.95))
    xs, zs = np.linspace(-hx, hx, nx + 1), np.linspace(-hz, hz, nz + 1)
    cs = []
    for i in range(nx):
        for j in range(nz):
            low = -thick + r.uniform(-0.05, 0.05)
            cs.append(corners_of(xs[i] + 0.006, xs[i + 1] - 0.006, low, -0.014, zs[j] + 0.006, zs[j + 1] - 0.006))
    return [("WallBlocks", hexas(np.array(cs), 0.06, seed).move(x, y, z))]


def landing(x0, x1, z0, z1, y, thick=1.2, seed=0, ornament="chain"):
    """Floor plate with its body and an ornament frame."""
    out = [("TempleFloor", floor(x0, x1, z0, z1, y))]
    out += slab_block((x0 + x1) / 2, y, (z0 + z1) / 2, (x1 - x0) / 2, (z1 - z0) / 2, thick, seed)
    out.append(("Trim", border(x0, x1, z0, z1, y, 0.42, ornament, 0.5)))
    return out


def blade_slot(seed=0, top=0.92):
    """The heavy block with an iron slot out of which a pendulum blade comes. The pivot lies at (0, -0.3, 0), the blade swings along X."""
    out = [("WallBlocks", stone(-0.72, 0.72, -0.40, top, -0.62, 0.62, 0.09, 0.0, seed))]
    for s in (-1, 1):
        out.append(("Iron", stone(-0.60, 0.60, -0.47, -0.38, s * 0.24 - 0.07, s * 0.24 + 0.07, 0.02, uv="plain", scale=1.2)))
        out.append(("Iron", stone(s * 0.60 - 0.06, s * 0.60 + 0.06, -0.47, -0.38, -0.31, 0.31, 0.02, uv="plain", scale=1.2)))
        out.append(("Trim", rosette_wall(0.0, 0.26, s * 0.63, 0.62, s)))
    return out


# ------------------------------------------------------------------------------------------------- whole rooms

def frames(x0, x1, z0, z1, y):
    """The four walls of a room: place, length range, and how a world coordinate becomes the local x of the wall."""
    return {"N": ((0, y, z0, 0), (x0, x1), lambda x: x), "S": ((0, y, z1, 180), (-x1, -x0), lambda x: -x),
            "W": ((x0, y, z1, 90), (0, z1 - z0), lambda z: z1 - z), "E": ((x1, y, z0, -90), (0, z1 - z0), lambda z: z - z0)}


TRIM_GAP = 0.05                # between a ring of voussoirs and the ornament around it
TEETH = (1.0, 0.88)            # jamb stones of the doorways: they reach far enough to leave no hole beside the wall


def door_hole(x, w, spring, rise, ring=0.6, base=0.0):
    """Opening in the wall of a doorway: the wall ends behind its ring of stones."""
    return Hole(x, w, spring, base, True, ring * 0.78, rise)


def door_reach(w, ring=0.6, trim=0.36):
    """Half the width of a doorway with its ornament. Trims and bases of the wall end there."""
    return w / 2 + ring + TRIM_GAP + trim + (0.09 if trim else 0)


def doorway(w, spring, rise, depth, seed, ring=0.6, front=0.14, ornament="knot", trim=0.36, out=0.09, base=0.0, foot=None, lift=0.02):
    """Voussoirs and jambs around a doorway with an ornament band, in the frame of the wall. foot: how deep the jambs go when
    a stair begins between them."""
    low = base if foot is None else foot
    parts = [("WallBlocks", arch(w, spring, ring, depth, low, seed, out=front, rise=rise, teeth=TEETH))]
    if trim:
        parts.append(("Trim", archivolt(w + 2 * (ring + TRIM_GAP), spring, trim, ornament, lift, out, base=base, rise=rise + ring + TRIM_GAP)))
    return parts


def door_arch(put, x, w, spring, rise, depth, seed, ring=0.6, ornament="knot"):
    """The doorway of a wall as [(material, mesh, place)]."""
    return [(m, g, on(put, x, 0, 0)) for m, g in doorway(w, spring, rise, depth, seed, ring, ornament=ornament)]


def corridor(a, start, yaw, w, length, spring, rise, seed, ribs=3, low=0.0, course=0.8, recess=0.0):
    """Walls and a ribbed barrel vault over a corridor that runs along local -Z from the start (x, y, z).
    recess: how far its walls stand back behind the jambs of the doorways at its ends."""
    base = (*start, yaw)
    wide = w / 2 + recess
    for side in (-1, 1):
        at = on(base, side * wide, 0, 0.0 if side < 0 else -length, 90 if side < 0 else -90)
        a.put(wall(0, length, low, spring + 0.15, seed + side, course=course), *at)
        a.put([("Trim", run([(0, 0.0), (length, 0.0)], spring - 0.30, [(0, 0.30), (0.16, 0.30), (0.16, 0.20), (0.08, 0.08), (0.0, 0.0)], "roll", seed=seed + side, caps=bool(recess)))], *at)
        a.put([("Trim", run([(0, 0.0), (length, 0.0)], 0, [(0, 0.42), (0.07, 0.40), (0.10, 0.30), (0.10, 0.0), (0, 0)], "plain", seed=seed + side, caps=bool(recess)))], *at)
        n = max(1, round(length / 5.0))
        for i in range(n):
            x = (i + 0.5) * length / n
            a.put(pilaster(x, 0, spring, 0.85, 0.16, seed + 10 * i + side), *at)
    a.put(barrel(w if not recess else 2 * wide - 0.08, length, spring, rise + recess, seed + 5, 0.42, 0.0, 1.0, ribs=ribs), *base)


def descent(a, start, yaw, w, length, drop, tops, rise, seed, recess=0.14, ribs=3, rail=None, course=0.8):
    """Walls and vault over a stair that goes down along local -Z from the start, between the rings of two doorways.
    drop: how much the stair falls over the length. tops: height of the crown over the start at both ends."""
    base = (*start, yaw)
    wide = w / 2 + recess
    n = max(2, round(length))
    d = length / n
    fall = drop / length
    ring = max(0.45, abs(tops[1] - tops[0]) / (n - 1) + 0.14)          # thick enough to close the step to the next ring
    crown = lambda x: tops[0] + (tops[1] - tops[0]) * min(max((x - d / 2) / (length - d), 0), 1)
    for side in (-1, 1):
        at = on(base, side * wide, 0, 0.0 if side < 0 else -length, 90 if side < 0 else -90)
        far = (lambda x: x) if side < 0 else (lambda x: length - x)
        a.put(wall(0, length, -drop - 0.6, max(tops) - rise + 0.4, seed + side, course=course,
                   inside=lambda x, y: -far(x) * fall - 0.5 < y < crown(far(x)) - rise + 0.35), *at)
        if rail is not None:
            t = np.linspace(0.02, length - 0.02, max(2, int(length / 1.2)))
            path = np.stack([np.full(len(t), side * wide), rail - t * fall, -t], 1)
            if side > 0:
                path = path[::-1]
            a.put([("Trim", sweep(p_band(0.32, 0.07, 0.05), path, (-side, 0, 0), v=TRIM["knot"][:2], repeat=0.34 * TRIM["knot"][2]))], *base)
    for i in range(n):
        less = 0.10 if ribs and i % ribs == 0 else 0.0
        m = arch(2 * wide - 0.08 - 2 * less, crown((i + 0.5) * d) - rise, ring, d + 0.03, seed=seed + 5 + i, out=0.0, jambs=False, rise=rise - less, bevel=0.05, proud=0)
        a.put([("WallBlocks", m.move(0, 0, -i * d))], *base)


def tie(a, z, seed, x0=-9.0, x1=9.0, y=0.0):
    """Beam of stone across a hall that hides a pendulum blade; its middle lies at y + 0.22, brackets carry its ends."""
    r = rng(seed)
    n = max(3, round((x1 - x0) / 1.64))
    xs = np.linspace(x0, x1, n + 1)
    out = [("WallBlocks", hexas(np.array([corners_of(p + 0.006, q - 0.006, -0.28, 0.72 + r.uniform(-0.02, 0.02), z - 0.46, z + 0.46) for p, q in zip(xs[:-1], xs[1:])]), 0.06, seed))]
    for s in (1, -1):
        line = [(x0, z + 0.44), (x1, z + 0.44)] if s > 0 else [(x1, z - 0.44), (x0, z - 0.44)]
        out.append(("Trim", band(line, 0.0, 0.42, "chain", seed=seed + s, out=0.05)))
    for s, end in ((-1, x0), (1, x1)):
        for k, (d, y0, y1) in enumerate(((0.95, -0.72, -0.28), (0.55, -1.2, -0.72))):
            u, v = sorted((end + s * 0.05, end - s * d))
            out.append(("WallBlocks", stone(u, v, y0, y1, z - 0.42, z + 0.42, 0.07, 0.0, seed + 5 + k)))
    a.put(out, 0, y, 0)
    a.put(blade_slot(seed + 9), (x0 + x1) / 2, y, z)


MORTAR = (0.549, 0.09)         # the darkest place of the painted blocks


def crack(r, on, u, v, heading, length, wide, depth=2):
    """Strips of a crack that branches `depth` times, for `crack_mesh`. on(u, v) places a point of the flat drawing in the room."""
    n = max(3, int(length / 0.42))
    flat = [np.array([u, v], float)]
    for _ in range(n):
        h = heading + r.normal(0, 0.55)
        flat.append(flat[-1] + np.array([math.cos(h), math.sin(h)]) * length / n)
    flat = np.array(flat)
    way = np.gradient(flat, axis=0)
    side = np.stack([-way[:, 1], way[:, 0]], 1) / np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-6)
    w = wide * np.interp(np.linspace(0, 1, n + 1), [0, 0.22, 1], [0.05 if depth == 2 else 0.8, 1.1, 0.05]) * r.uniform(0.65, 1.3, n + 1) / 2
    a, b = flat + side * w[:, None], flat - side * w[:, None]
    out = [[on(*a[k]), on(*a[k + 1]), on(*b[k + 1]), on(*b[k])] for k in range(n)]
    if depth:
        for k in range(2, n - 1, 2 if depth == 2 else 3):
            out += crack(r, on, *flat[k], heading + r.choice([-1, 1]) * r.uniform(0.6, 1.2), length * r.uniform(0.25, 0.5), wide * 0.6, depth - 1)
    return out


def crack_mesh(strips, eye):
    """The strips as one dark mesh that looks at the eye."""
    m = soup([[np.array(q) for q in p] for p in strips])
    look = np.asarray(eye, float) - m.v[m.f].mean(1)
    t = m.v[m.f]
    flip = (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * look).sum(1) < 0
    m.f[flip] = m.f[flip][:, ::-1]
    wrong = (m.n[m.f[:, 0]] * look).sum(1) < 0
    m.n[np.unique(m.f[wrong])] *= -1
    m.uv[:] = MORTAR
    m.c[:] = 0
    return m


def blacken_cracks(a, state):
    """After the baking: nothing lights up the inside of the cracks."""
    for where, _, m, _ in a.parts:
        if where == state:
            m.c[(np.abs(m.uv - MORTAR) < 1e-4).all(1), 0] = 0.12


def after_bake(a, work):
    """Runs work(area) when everything is shaded, right before the area is written."""
    write = a.write

    def late(path):
        work(a)
        return write(path)

    a.write = late


def bend(parts, radius, center):
    """Lays a flat wall (local x along, +Z out of it) on the inside of a cylinder; x 0 is north, x runs to the east."""
    out = []
    for material, m in parts:
        if m is None:
            continue
        t = m.v[:, 0] / radius
        r = radius - m.v[:, 2]
        c, s = np.cos(t), np.sin(t)
        v = np.stack([center[0] + r * s, m.v[:, 1] + center[1], center[2] - r * c], 1)
        n = np.stack([m.n[:, 0] * c - m.n[:, 2] * s, m.n[:, 1], m.n[:, 0] * s + m.n[:, 2] * c], 1)
        out.append((material, Mesh(v, m.f.copy(), n, m.uv.copy(), m.c.copy())))
    return out


def disc(x, z, r, y, rings=20, n=72, scale=5.2, inner=0.0):
    """Round floor with the texture in world coordinates."""
    a = np.linspace(0, 2 * np.pi, n + 1)
    q = np.linspace(inner, r, rings + 1)
    v = np.stack([x + q[:, None] * np.cos(a), np.full((rings + 1, n + 1), y), z + q[:, None] * np.sin(a)], -1).reshape(-1, 3)
    i = (np.arange(rings)[:, None] * (n + 1) + np.arange(n)[None]).reshape(-1)
    f = np.concatenate([np.stack([i, i + 1, i + n + 2], 1), np.stack([i, i + n + 2, i + n + 1], 1)])
    m = Mesh(v, f, np.tile([0, 1, 0], (len(v), 1)), v[:, [0, 2]] / scale)
    t = m.v[m.f[n + 3]]
    if np.cross(t[1] - t[0], t[2] - t[0])[1] < 0:
        m.f = m.f[:, ::-1]
    return m


def ring_blocks(x, z, r0, r1, y0, y1, n, seed=0, bevel=0.06, jitter=0.012):
    """Curved stones in a ring: steps of a dais, a well head."""
    r = rng(seed)
    cs = []
    turn = r.uniform(0, 1)
    for i in range(n):
        a0, a1 = (i + turn) * 2 * math.pi / n + 0.004, (i + 1 + turn) * 2 * math.pi / n - 0.004
        c = []
        lift = r.uniform(-jitter, jitter)
        for k in range(8):
            a = a1 if k & 1 else a0
            q = r1 if k & 4 else r0
            c.append((x + q * math.sin(a), (y1 + lift) if k & 2 else y0, z + q * math.cos(a)))
        cs.append(c)
    return hexas(np.array(cs), bevel, seed)
