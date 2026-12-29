"""What the masons left behind: timber sets, stages, ropes, cranes, sledges, ladders, half cut blocks."""
from vault_rooms import *
from masons_layout import *

# Tunnels are so narrow that the usual occlusion would make them black: it reaches less far there and never gets as dark.
SHADE, LEAST = 3.2, 0.26
BLOCKS = {"WallBlocks": "MasonBlocks", "Stone": "MasonStone"}


def rough(parts):
    """The stones of the kit in the light and dust of the tunnels."""
    return [(BLOCKS.get(m, m), g) for m, g in parts]


def turned(parts, x, y, z, yaw=0.0, pitch=0.0, roll=0.0):
    return [(m, g.rot(yaw, pitch, roll).move(x, y, z)) for m, g in parts if g is not None]


def pole(a, b, r=0.11, seed=0, n=7):
    """Round timber between two points, a little crooked."""
    rn = rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    k = max(3, int(np.linalg.norm(b - a) / 2.2) + 2)
    p = a + (b - a) * np.linspace(0, 1, k)[:, None]
    p[1:-1] += rn.normal(0, r * 0.22, (k - 2, 3))
    m = tube(p, np.linspace(r, r * 0.86, k), n, scale=2.6, tone=rn.uniform(0.2, 0.8), wear=0.5)
    m.uv[:, 0] *= 0.35
    return m


def rope(a, b, sag=0.0, r=0.032, n=None, tone=0.5):
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = n or (2 if sag == 0 else 9)
    m = tube(catenary(a, b, sag, max(n, 2)), r, 6, scale=0.30, tone=tone, wear=0.3)
    m.uv[:, 0] = np.round(m.uv[:, 0] * 6) / 6
    return m


def wrap(center, axis, r, turns=4, bar=0.032, wide=None):
    """Rope wound around a timber."""
    f = frame(axis)
    wide = wide or turns * bar * 2.0
    t = np.linspace(0, turns, turns * 9 + 1)
    p = np.stack([(r + bar * 0.7) * np.cos(t * 2 * math.pi), (r + bar * 0.7) * np.sin(t * 2 * math.pi), (t / turns - 0.5) * wide], 1)
    m = tube(p, bar, 5, scale=0.30)
    return m.rotate(f).move(*center)


def boards(x0, x1, z0, z1, y, thick=0.09, seed=0, along="z", gap=0.015, ragged=0.10, sag=0.0, missing=0.0):
    """Deck of planks, its top at y."""
    r = rng(seed)
    out = []
    lo, hi = (x0, x1) if along == "z" else (z0, z1)
    u = lo
    while u < hi - 0.05:
        w = min(r.uniform(0.24, 0.38), hi - u)
        w = hi - u if hi - u - w < 0.12 else w
        if r.random() >= missing:
            e0, e1 = r.uniform(-ragged, ragged * 0.3), r.uniform(-ragged * 0.3, ragged)
            a, b = (z0, z1) if along == "z" else (x0, x1)
            c = (corners_of(u + gap / 2, u + w - gap / 2, -thick, 0, a + e0, b + e1) if along == "z" else corners_of(a + e0, b + e1, -thick, 0, u + gap / 2, u + w - gap / 2))
            m = hexas(c[None], 0.016, seed + len(out), tone=r.uniform(0.15, 0.85), wear=0.8)
            v = m.v
            long, wide = (v[:, 2], v[:, 0]) if along == "z" else (v[:, 0], v[:, 2])
            m.uv = np.stack([(wide - u + v[:, 1]) / 1.9 + r.random(), long / 3.2 + r.random()], 1).astype(np.float32)
            m.v[:, 1] += y + r.uniform(-0.010, 0.0)
            out.append(m)
        u += w
    return ("Wood", merge(out))


def spike(x, y, z, r=0.028):
    m = lathe([(0.0, r * 0.7), (r * 0.8, r * 0.4), (r, 0.0), (r, -r)], 6, repeat=0.4, vscale=0.4)
    return m.move(x, y, z)


def timber_set(x, y, z, yaw, w, h, seed=0, cover=0.0, lean=0.0, sill=False, torch_side=0, rise=0.0, broken=False):
    """Two posts and a cap across the way (local X), with wedges; boards run from the cap to the next set (cover m along local -Z, which rises)."""
    r = rng(seed)
    parts, a = [], w / 2 - 0.20
    top = h - 0.34
    posts = []
    for s in (-1, 1):
        foot = np.array([s * (a + r.uniform(-0.02, 0.05)), -0.25, r.uniform(-0.05, 0.05)])
        head = np.array([s * (a - 0.10), top, r.uniform(-0.04, 0.04) + lean])
        posts.append((foot, head))
        parts.append(("Wood", beam(foot, head, 0.30, 0.30, seed + s + 1)))
        parts.append(("Wood", beam(head + [-s * 0.10, -0.95, 0], [s * (a - 0.85), top + 0.06, lean], 0.17, 0.17, seed + s + 5)))
        parts.append(("Wood", stone(s * (a - 0.1) - 0.2, s * (a - 0.1) + 0.2, top + 0.30, top + 0.52, lean - 0.14, lean + 0.14, 0.03, 0.02, seed + s + 9, uv="plain", scale=1.6)))
    if broken:
        mid = [r.uniform(-0.5, 0.5), top - 0.62, lean + 0.1]
        parts += [("Wood", beam([-a - 0.12, top + 0.16, lean], mid, 0.32, 0.32, seed + 20)), ("Wood", beam([a + 0.12, top + 0.16, lean], np.add(mid, [0.12, 0.16, 0.05]), 0.32, 0.32, seed + 21))]
    else:
        parts.append(("Wood", beam([-w / 2 - 0.12, top + 0.16 + r.uniform(-0.04, 0.04), lean], [w / 2 + 0.12, top + 0.16 + r.uniform(-0.04, 0.04), lean], 0.32, 0.32, seed + 20)))
    for s in (-1, 1):
        parts.append(("Rope", wrap([s * (a - 0.1), top + 0.02, lean], [0, 1, 0], 0.205, 3)))
    if cover:
        for i in range(int(w / 0.62)):
            if r.random() < 0.28:
                continue
            u = -w / 2 + 0.45 + i * 0.62 + r.uniform(-0.1, 0.1)
            m = stone(u - 0.16, u + 0.16, 0, 0.07, -cover - 0.1, 0.25, 0.015, 0.01, seed + 30 + i, uv="plain", scale=2.0)
            m.uv = np.stack([m.v[:, 0] / 1.9 + r.random(), m.v[:, 2] / 3.2], 1).astype(np.float32)
            parts.append(("Wood", m.rot(0, math.degrees(math.atan2(rise, cover)), 0).move(0, top + 0.335, 0)))
    if torch_side:
        s = torch_side
        parts += [(m, g.rot(-90 * s).move(*torch_place(w, s))) for m, g in torch(0.42, seed)]
    return turned(parts, x, y, z, yaw)


def torch_place(w, s):
    """Where the flame of a torch on a timber set is, in the frame of the set."""
    return s * (w / 2 - 0.20 - 0.10 - 0.15 - 0.42), 3.0, 0.0


def sets_along(points, w, h, places, seed=0, cover=True, torches=(), broken=(), lean=()):
    """Timber sets at distances along a way; torches: {place index: side}. Returns the parts and where the flames are."""
    p = np.array(points, float)
    flat = np.linalg.norm(np.diff(p[:, [0, 2]], axis=0), axis=1)
    far = np.r_[0, np.cumsum(flat)]
    parts, flames = [], []
    torches = dict(torches)
    for i, s in enumerate(places):
        k = min(int(np.searchsorted(far, s, "right")) - 1, len(flat) - 1)
        t = (s - far[k]) / flat[k]
        at = p[k] + (p[k + 1] - p[k]) * t
        d = (p[k + 1] - p[k]) / flat[k]
        yaw = math.degrees(math.atan2(-d[0], -d[2]))
        ahead = min(places[i + 1] - s, 4.6) if cover and i + 1 < len(places) and s + 0.5 < far[k + 1] else 0.0
        if ahead and places[i + 1] > far[k + 1]:
            ahead = max(far[k + 1] - s, 0.0)
        side = torches.get(i, 0)
        parts += timber_set(*at, yaw, w, h, seed + 40 * i, ahead, 0.35 if i in lean else 0.0, torch_side=side, rise=d[1] * ahead, broken=i in broken)
        if side:
            q = basis(yaw) @ np.array(torch_place(w, side))
            flames.append(tuple(at + q))
    return parts, flames


def stage(x, y, z, hx, hz, seed=0, walls="", reach=1.4, hang=None, along="x", rail=""):
    """Timber stage, its top at y. walls: sides (NSWE) at which it is let into the rock and braced; reach: how far away the rock is there.
    hang: height at which its ropes end."""
    r = rng(seed)
    out = [boards(x - hx, x + hx, z - hz, z + hz, y, 0.10, seed, "z" if along == "x" else "x")]
    under = y - 0.10 - 0.14
    for s in (-0.72, 0.72):
        ext = {k: (reach if k in walls else 0.12) for k in "NSWE"}
        if along == "x":
            a, b = (x - hx - ext["W"], under, z + s * hz), (x + hx + ext["E"], under, z + s * hz)
        else:
            a, b = (x + s * hx, under, z - hz - ext["N"]), (x + s * hx, under, z + hz + ext["S"])
        out.append(("Wood", beam(a, b, 0.24, 0.28, seed + int(s * 10) + 20)))
        cross = "NS" if along == "x" else "WE"
        for k in walls:
            if k in cross:
                sign = 1 if k in "SE" else -1
                p = (x + s * hx, under - 0.24, z - sign * hz) if k in "NS" else (x - sign * hx, under - 0.24, z + s * hz)
                q = (x + s * hx, under - 0.24, z + sign * (hz + reach)) if k in "NS" else (x + sign * (hx + reach), under - 0.24, z + s * hz)
                out.append(("Wood", beam(p, q, 0.20, 0.22, seed + 31 + int(s * 10))))
    for k in walls:
        sign = 1 if k in "SE" else -1
        for s in (-0.72, 0.72):
            if k in "NS":
                p, q = (x + s * hx, under - 0.2, z - sign * hz * 0.45), (x + s * hx, under - 2.1, z + sign * (hz + reach))
            else:
                p, q = (x - sign * hx * 0.45, under - 0.2, z + s * hz), (x + sign * (hx + reach), under - 2.1, z + s * hz)
            out.append(("Wood", beam(p, q, 0.18, 0.20, seed + 41 + int(s * 10))))
    for sx in (-1, 1):
        for sz in (-1, 1):
            c = (x + sx * hx * 0.80, y, z + sz * hz * 0.80)
            if hang is not None:
                q = (x + sx * 0.22, hang, z + sz * 0.22)
                out.append(("Rope", rope((c[0], under - 0.1, c[2]), q, 0.0, 0.04)))
                out.append(("Rope", wrap((c[0], y - 0.2, c[2]), (0, 1, 0), 0.10, 3)))
            elif r.random() < 0.5:
                out.append(("Rope", wrap((x + sx * hx * 0.72, under, z + sz * hz * 0.72), (1, 0, 0) if along == "x" else (0, 0, 1), 0.19, 3)))
    return out


def ladder(a, b, w=0.55, seed=0):
    """A ladder of two poles from its foot to its head."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    side = np.cross(d, [0, 1.0, 0])
    side = side / np.linalg.norm(side) * w / 2
    out = [pole(a - side, b - side, 0.05, seed, 6), pole(a + side, b + side, 0.05, seed + 1, 6)]
    n = int(np.linalg.norm(d) / 0.36)
    for i in range(1, n):
        p = a + d * i / n
        out.append(tube([p - side * 1.15, p + side * 1.15], 0.026, 5, scale=1.2, tone=0.6))
    return ("Wood", merge(out))


def block(x, y, z, sx, sy, sz, yaw=0.0, seed=0, dressed=True):
    """One cut stone on the floor, a little proud of its edges when it is only roughly done."""
    if dressed:
        return ("MasonBlocks", stone(-sx / 2, sx / 2, 0, sy, -sz / 2, sz / 2, 0.06, 0.012, seed).rot(yaw).move(x, y, z))
    m = fragment(sx, sy, sz, seed, 3, 0.13, 3.0, 28)
    return ("Hewn", m.move(0, sy / 2, 0).rot(yaw).move(x, y - 0.03, z))


def half_cut(x, y, z, s=1.6, yaw=0.0, seed=0):
    """A raw boulder out of which one end of a square block has been cut already, with the wedges still in the next split."""
    parts = [("Hewn", boulder(s * 1.15, s * 1.0, s * 1.05, seed, 18, 28).move(-s * 0.36, s * 0.40, 0)),
             ("MasonBlocks", stone(-s * 0.05, s * 0.75, 0.0, s * 0.74, -s * 0.40, s * 0.40, 0.05, 0.01, seed + 1))]
    for i in range(5):
        parts.append(("Iron", stone(-s * 0.02 - 0.03, -s * 0.02 + 0.03, s * 0.70, s * 0.70 + 0.16, -s * 0.30 + i * s * 0.15 - 0.045, -s * 0.30 + i * s * 0.15 + 0.045, 0.012, 0.004, seed + 5 + i, uv="plain", scale=1.0)))
    return turned(parts, x, y, z, yaw)


def stack(x, y, z, yaw=0.0, seed=0, rows=2, wide=3, size=(1.1, 0.6, 0.8)):
    """Finished blocks on timbers, waiting to be fetched."""
    r = rng(seed)
    parts = []
    for u in (-0.32, 0.32):
        parts.append(("Wood", beam((u * wide * size[0], 0.07, -size[2]), (u * wide * size[0], 0.07, size[2]), 0.16, 0.14, seed + 3)))
    for k in range(rows):
        n = wide - (k % 2) - (1 if k == rows - 1 and r.random() < 0.5 else 0)
        for i in range(max(n, 1)):
            u = (i - (n - 1) / 2) * (size[0] + 0.03)
            c = corners_of(u - size[0] / 2, u + size[0] / 2, 0.14 + k * size[1] + 0.004, 0.14 + (k + 1) * size[1], -size[2] / 2, size[2] / 2, r, 0.012)
            c[:, 2] += r.uniform(-0.05, 0.05)
            parts.append(("MasonBlocks", hexas(c[None], 0.05, seed + 10 * k + i)))
    return turned(parts, x, y, z, yaw)


def sledge(x, y, z, yaw=0.0, pitch=0.0, seed=0, loaded=True):
    """Skids with cross timbers and a lashed block, 1.5 wide, 2.6 long; it is drawn along local -Z."""
    parts = []
    for s in (-1, 1):
        parts.append(("Wood", beam((s * 0.55, 0.13, 1.3), (s * 0.55, 0.13, -1.1), 0.17, 0.22, seed + s + 1)))
        parts.append(("Wood", beam((s * 0.55, 0.13, -1.1), (s * 0.55, 0.42, -1.55), 0.16, 0.18, seed + s + 4)))
    for k, u in enumerate((-1.0, -0.2, 0.6, 1.15)):
        parts.append(("Wood", beam((-0.78, 0.30, u), (0.78, 0.30, u), 0.16, 0.13, seed + 8 + k)))
    parts.append(("Iron", ring3((0, 0, 0), 0.10, 0.022, 14).move(0, 0.34, -1.12)))
    if loaded:
        parts.append(("MasonBlocks", stone(-0.62, 0.62, 0.37, 1.32, -0.75, 0.95, 0.06, 0.015, seed + 20)))
        for u in (-0.35, 0.55):
            loop = [(-0.72, 0.24, u), (-0.67, 1.36, u), (0.67, 1.36, u), (0.72, 0.24, u)]
            parts.append(("Rope", tube(loop, 0.034, 6, scale=0.3)))
    return turned(parts, x, y, z, yaw, pitch)


def ring3(center, r, bar, n=18):
    a = np.linspace(0, 2 * np.pi, n + 1)[:-1]
    return tube(np.stack([center[0] + r * np.cos(a), center[1] + r * np.sin(a), np.full(n, center[2])], 1), bar, 6, closed=True)


def windlass(x, y, z, yaw=0.0, seed=0):
    """Drum with hand bars between two frames, 2.4 wide."""
    parts = []
    for s in (-1, 1):
        for u in (-0.62, 0.62):
            parts.append(("Wood", beam((s * 1.0, 0.0, u), (s * 1.0, 1.25, u * 0.12), 0.18, 0.20, seed + s + 2)))
        parts.append(("Wood", beam((s * 1.0, 0.09, -0.85), (s * 1.0, 0.09, 0.85), 0.20, 0.18, seed + s + 6)))
        for k in range(4):
            g = k * math.pi / 2 + 0.35
            parts.append(("Wood", tube([(s * 1.22, 1.15, 0), (s * 1.22, 1.15 + 0.62 * math.sin(g), 0.62 * math.cos(g))], 0.034, 6, scale=1.0)))
    parts.append(("Wood", tube([(-1.32, 1.15, 0), (0, 1.15, 0), (1.32, 1.15, 0)], [0.10, 0.17, 0.10], 10, scale=2.0)))
    parts.append(("Rope", wrap((0, 1.15, 0), (1, 0, 0), 0.19, 13, 0.034)))
    return turned(parts, x, y, z, yaw)


def pulley(x, y, z, yaw=0.0, s=1.0):
    """A block with a wheel, hanging from the point; its rope runs in the local XY plane."""
    parts = [("Iron", ring3((0, -0.06, 0), 0.06, 0.018, 12)),
             ("Wood", merge([stone(-0.13, 0.13, -0.52, -0.12, k * 0.075 - 0.028, k * 0.075 + 0.028, 0.02, 0, 3, uv="plain", scale=1.0) for k in (-1, 1)])),
             ("Wood", lathe([(0.0, 0.04), (0.15, 0.04), (0.125, 0.0), (0.15, -0.04), (0.0, -0.04)], 14, repeat=0.6, vscale=0.6).rot(0, 90).move(0, -0.33, 0)),
             ("Iron", tube([(0, -0.33, -0.13), (0, -0.33, 0.13)], 0.022, 6))]
    return turned([(m, g.scale(s)) for m, g in parts], x, y, z, yaw)


def iron_hook(x, y, z, s=1.0):
    p = [(0, 0, 0), (0, -0.14, 0), (0.09, -0.24, 0), (0.08, -0.36, 0), (-0.03, -0.41, 0), (-0.11, -0.34, 0), (-0.11, -0.27, 0)]
    return ("Iron", tube(smooth_path(np.array(p) * s, 3), np.linspace(0.026, 0.010, 19) * s, 6).move(x, y, z))


def crane(x, y, z, yaw=0.0, high=5.6, reach=4.2, seed=0, load=True):
    """Mast with stays, a long boom along local +X, a wheel at its end and a block that hangs from it."""
    parts = [("Wood", beam((0, 0, 0), (0, high, 0), 0.40, 0.40, seed)),
             ("Wood", beam((-1.7, high - 1.55, 0), (reach, high + 0.25, 0), 0.28, 0.34, seed + 1)),
             ("Wood", beam((0.1, 1.7, 0), (reach * 0.55, high - 0.75, 0), 0.22, 0.24, seed + 2))]
    for k, (u, w) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        parts.append(("Wood", beam((-0.1 * u, 0.11, -0.1 * w), (1.35 * u, 0.11, 1.35 * w), 0.26, 0.22, seed + 3 + k)))
        parts.append(("Wood", beam((1.15 * u, 0.2, 1.15 * w), (0.12 * u, 1.45, 0.12 * w), 0.18, 0.18, seed + 8 + k)))
    parts += [("Iron", stone(-0.24, 0.24, q - 0.06, q + 0.06, -0.24, 0.24, 0.02, 0, seed + 12, uv="plain", scale=1.2)) for q in (1.55, high - 1.1, high - 0.15)]
    parts.append(("Rope", wrap((0.05, high - 0.75, 0), (0, 1, 0), 0.30, 5, 0.036)))
    tip = np.array([reach - 0.25, high + 0.02, 0])
    parts += pulley(*tip, 0, 1.2)
    parts.append(("Rope", rope(tip + [-0.17, -0.40, 0], (-0.45, 1.05, 0.0), 0.12, 0.034, 8)))
    parts.append(("Wood", tube([(-0.45, 1.05, -0.55), (-0.45, 1.05, 0.55)], 0.13, 9, scale=1.5)))
    parts.append(("Rope", wrap((-0.45, 1.05, 0), (0, 0, 1), 0.13, 8, 0.034)))
    if load:
        low = 2.7
        parts.append(("Rope", rope(tip + [0.17, -0.40, 0], (tip[0] + 0.17, low + 0.62, 0), 0.0, 0.034)))
        parts.append(iron_hook(tip[0] + 0.17, low + 0.66, 0, 1.2))
        at = np.array([tip[0] + 0.15, low - 0.05, 0])
        for sx in (-1, 1):
            for sz in (-1, 1):
                parts.append(("Rope", rope(at + [0, 0.24, 0], at + [sx * 0.50, -0.42, sz * 0.36], 0.0, 0.028)))
        parts.append(("MasonBlocks", stone(-0.56, 0.56, -0.55, 0.0, -0.40, 0.40, 0.05, 0.01, seed + 15).rot(14).move(at[0], at[1] - 0.40, at[2])))
    else:
        parts.append(("Rope", rope(tip + [0.17, -0.40, 0], (tip[0] + 0.17, 2.6, 0), 0.0, 0.034)))
        parts.append(iron_hook(tip[0] + 0.17, 2.62, 0, 1.3))
    return turned(parts, x, y, z, yaw)


def pick(seed=0):
    """A mason's pick, lying along X."""
    head = tube(smooth_path([(0.42, 0.045, -0.28), (0.45, 0.05, 0.0), (0.42, 0.045, 0.28)], 3), [0.006, 0.02, 0.028, 0.034, 0.028, 0.02, 0.006], 6, scale=0.8)
    return [("Wood", tube([(-0.45, 0.04, 0), (0.0, 0.045, 0), (0.50, 0.05, 0)], [0.024, 0.019, 0.022], 6, scale=0.8)), ("Iron", head)]


def mallet():
    return [("Wood", tube([(-0.30, 0.09, 0), (0.0, 0.09, 0)], 0.018, 6, scale=0.8)), ("Wood", tube([(0.06, 0.09, -0.12), (0.06, 0.09, 0.12)], 0.085, 9, scale=0.8))]


def chisel(long=0.26):
    return [("Iron", tube([(-long / 2, 0.015, 0), (long * 0.3, 0.015, 0), (long / 2, 0.015, 0)], [0.015, 0.015, 0.006], 6, scale=0.6))]


def bench(x, y, z, yaw=0.0, seed=0, long=2.4):
    """Trestle table with tools on it, 0.86 high."""
    r = rng(seed)
    parts = []
    for i in range(3):
        m = beam((-long / 2 + r.uniform(-0.06, 0.06), 0.81, -0.26 + 0.26 * i), (long / 2 + r.uniform(-0.06, 0.06), 0.81, -0.26 + 0.26 * i), 0.24, 0.09, seed + i)
        parts.append(("Wood", m))
    for s in (-1, 1):
        for k in (-1, 1):
            parts.append(("Wood", beam((s * long * 0.36, 0.0, k * 0.36), (s * long * 0.34, 0.77, k * 0.14), 0.10, 0.10, seed + 5 + s + 2 * k)))
        parts.append(("Wood", beam((s * long * 0.35, 0.70, -0.36), (s * long * 0.35, 0.70, 0.36), 0.12, 0.11, seed + 11 + s)))
    parts += turned(mallet(), -0.55, 0.86, 0.05, 30) + turned(chisel(), 0.0, 0.86, -0.12, 70) + turned(chisel(0.32), 0.16, 0.86, 0.05, 55) + turned(pick(), 0.62, 0.86, 0.0, 12)
    parts.append(("MasonBlocks", stone(0.86, 1.10, 0.86, 1.05, -0.22, 0.10, 0.025, 0, seed + 20)))
    return turned(parts, x, y, z, yaw)


def basket(x, y, z, seed=0, s=0.34):
    """A leather bucket full of chips."""
    parts = [("Bark", lathe([(s, s * 1.15), (s * 1.06, s * 1.1), (s * 0.80, 0.0), (0.0, 0.0)], 12, repeat=0.7, vscale=0.7)),
             ("Rope", ring3((0, 0, 0), s * 1.02, 0.026, 14).rot(0, 90).move(0, s * 1.12, 0)),
             ("Rope", tube(smooth_path([(-s, s * 1.1, 0), (-s * 0.6, s * 1.9, 0.02), (s * 0.6, s * 1.9, -0.02), (s, s * 1.1, 0)], 3), 0.02, 5, scale=0.3))]
    r = rng(seed)
    parts.append(("MasonStone", merge([boulder(0.17, 0.13, 0.15, seed + i, 8, 20).move(r.uniform(-0.6, 0.6) * s, s * 1.02 + r.uniform(-0.02, 0.06), r.uniform(-0.6, 0.6) * s) for i in range(9)])))
    return turned(parts, x, y, z, r.uniform(0, 360))


def chips(x0, x1, z0, z1, y, count, seed=0, size=(0.05, 0.20), free=None):
    r = rng(seed)
    pts = [(r.uniform(x0, x1), y, r.uniform(z0, z1)) for _ in range(count)]
    return ("MasonStone", merge(scatter([p for p in pts if free is None or not free(p[0], p[2])], seed + 1, size)))


def fire_basket(seed=0):
    """Iron brazier of the workmen, origin on the floor, the flame at 1.25."""
    return brazier(seed)


def corbel_timber(x, y, z, yaw, seed=0):
    """A stub of a beam in the rock with a strut under it, for a rope or a torch: it looks along local +Z."""
    return turned([("Wood", beam((0, 0, -0.7), (0, 0, 0.75), 0.22, 0.24, seed)), ("Wood", beam((0, -0.8, -0.35), (0, -0.1, 0.45), 0.15, 0.15, seed + 1))], x, y, z, yaw)


def wall_torch(x, y, z, yaw, seed=0):
    """A torch on a stub of timber in the rock; (x, y, z) is the flame, it looks along local +Z."""
    parts = torch(0.42, seed) + [("Wood", beam((0, -0.98, -1.5), (0, -0.98, -0.40), 0.20, 0.20, seed + 3)), ("Wood", beam((0, -0.34, -1.5), (0, -0.34, -0.40), 0.18, 0.18, seed + 4)), ("Wood", beam((0, -1.15, -0.52), (0, -0.16, -0.52), 0.20, 0.13, seed + 5))]
    return turned(parts, x, y, z, yaw)


def mouth():
    """Frame, sill, loading beam and tackle of the opening above the great doors."""
    y = LOFT[1]
    parts = []
    w, h = MOUTH_WIDTH / 2 - 0.16, MOUTH_HIGH - 0.16
    for s in (-1, 1):
        parts.append(("Wood", beam((s * (w + 0.02), y - 0.2, -1.1), (s * (w - 0.03), y + h - 0.15, -1.1), 0.36, 0.40, 2500 + s)))
        parts.append(("Wood", beam((s * (w - 0.10), y + h - 1.1, -1.1), (s * (w - 1.0), y + h - 0.12, -1.1), 0.20, 0.20, 2503 + s)))
        parts.append(("Iron", stone(s * w - 0.21, s * w + 0.21, y + h - 0.75, y + h - 0.60, -1.33, -0.87, 0.02, 0, 2505, uv="plain", scale=1.2)))
    parts.append(("Wood", beam((-w - 0.7, y + h, -1.1), (w + 0.7, y + h, -1.1), 0.40, 0.42, 2508)))
    # The loading beam lies beside the middle, so that the way out is free.
    x = 1.42
    parts += [("Wood", beam((x, y + 3.42, -9.4), (x, y + 3.42, 2.6), 0.30, 0.36, 2510)), ("Wood", beam((x, y - 0.2, -7.4), (x, y + 3.25, -7.4), 0.28, 0.28, 2511)), ("Wood", beam((x, y + 1.9, -7.3), (x, y + 3.25, -5.9), 0.18, 0.18, 2512))]
    parts.append(("Iron", stone(x - 0.2, x + 0.2, y + 3.20, y + 3.64, 2.2, 2.36, 0.02, 0, 2513, uv="plain", scale=1.2)))
    parts += pulley(x, y + 3.24, 2.2, 90, 1.25)
    parts += [("Rope", rope((x, y + 2.80, 2.0), (x, y + 0.95, -5.9), 0.35, 0.034, 8)), ("Rope", rope((x, y + 2.80, 2.4), (x, y - 1.3, 2.4), 0.0, 0.034)), iron_hook(x, y - 1.25, 2.4, 1.3)]
    half, z0, z1 = SILL
    r = rng(2540)
    cuts = [-half - 0.25, -0.75, 0.85, half + 0.25]
    for k in range(3):
        parts.append(("MasonBlocks", stone(cuts[k] + 0.01, cuts[k + 1] - 0.01, y - 0.46, y + 0.004, z0, z1 + r.uniform(-0.05, 0.05), 0.06, 0.01, 2541 + k)))
    for s in (-1.45, 0.0, 1.45):
        parts.append(("Wood", beam((s, y - 0.62, -1.6), (s, y - 0.62, z1 - 0.15), 0.30, 0.32, 2550 + int(s))))
        parts.append(("Wood", beam((s, y - 2.2, -0.9), (s, y - 0.7, z1 - 0.45), 0.24, 0.24, 2553 + int(s))))
    return parts
